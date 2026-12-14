:- module(inference_engine, [infer/5, infer_json/0]).
:- use_module(knowledge_base).
:- use_module(library(http/json)).
:- use_module(library(readutil)).
:- use_module(library(error)).
:- use_module(library(pairs)).

% Each call owns its context, snapshot, derived facts and activation history.
infer(Purpose, Millions, Kg, Level, Result) :-
    context_for(Purpose, Millions, Kg, Level, Context),
    load_facts(Facts),
    infer_snapshot(Context, Facts, Result).

choice(Key, Value) :-
    input_contract(Key, _, choices(Options), _, _),
    ( atom(Value), memberchk(Value, Options) -> true
    ; domain_error(Key, Value)
    ).

% Snap slider noise only. Represent both grid endpoints and step as integers.
grid(Key, X, Scale, Units) :-
    input_contract(Key, _, range(Low,High), _, Step),
    ( number(X), (float(X) -> float_class(X, Class),
          memberchk(Class,[zero,subnormal,normal]) ; true),
      X >= Low-1.0e-12, X =< High+1.0e-12,
      Units is round(X*Scale),
      abs(X-Units/Scale) =< 4*2.220446049250313e-16*max(1,abs(X)),
      0 is (Units-round(Low*Scale)) mod round(Step*Scale)
    -> true
    ; domain_error(Key, X)
    ).

context_for(P, M, W, L, Context) :-
    choice(purpose,P), choice(workload,L),
    purpose_map(P,_,Profile), workload_map(L,_,_),
    input_binding(budget,budget,integer_vnd(Scale)),
    grid(budget,M,Scale,Vnd), grid(max_weight,W,100,Hundredths),
    Max is Hundredths / 100,
    Context = context{purpose:P,profile:Profile,budget:Vnd,max_weight_kg:Max,workload:L}.

infer_snapshot(Context, Facts, Result) :-
    findall(rule(Id,If,Then,K,S), production_rule(Id,If,Then,K,S,_), Rules),
    partition(profile_rule, Rules, Profiles, Local),
    Session = wm{scope:session,values:Context,derived:state{}},
    chain(Profiles,Session,[],Done,Trace),
    ( get_dict(profile_selected,Done.derived,true) -> true
    ; domain_error(profile,Context.profile)
    ),
    del_dict(profile_selected,Done.derived,_,Requirements),
    sort(laptop_id,@=<,Facts,Sorted),
    maplist(classify(Local,Done),Sorted,Rows),
    partition(accepted,Rows,Eligible,Rejected),
    Result = result{context:Context,requirements:Requirements,trace:Trace,
                    eligible:Eligible,rejected:Rejected,stop:fixed_point}.

profile_rule(rule(_, [purpose(_)], _, _, _)).
accepted(Row) :- Row.status == eligible.

classify(Rules,Session,Fact,Row) :-
    WM = wm{scope:Fact.laptop_id,values:Session.values,derived:Session.derived,laptop:Fact},
    chain(Rules,WM,[],Final,Steps),
    ( get_dict(eligible,Final.derived,true) ->
        Status=eligible, Reasons=[]
    ; Status=rejected,
      findall(Reason, failed_comparison(Rules,Final,Reason), Reasons),
      ( Reasons == [] -> domain_error(unresolved_activation,Fact.laptop_id) ; true )
    ),
    Row = row{fact:Fact,status:Status,trace:Steps,reasons:Reasons}.

% Rebuild the conflict set after every firing. Seen is local to one scope.
chain(Rules,WM,Seen,Final,Steps) :-
    findall(Id-activation(Then,K,S,Evidence),
            ( member(rule(Id,Conditions,Then,K,S),Rules),
              \+ memberchk(Id,Seen),
              maplist(check(WM),Conditions,Evidence),
              maplist(satisfied,Evidence) ), Matches),
    keysort(Matches,Ordered),
    ( Ordered = [] -> Final=WM, Steps=[]
    ; Ordered = [Chosen-activation(Outputs,Keys,Sources,Proof)|_],
      pairs_keys(Ordered,Conflict),
      fire(WM,Outputs,Next,Added),
      Step = step{scope:WM.scope,rule:Chosen,conflict:Conflict,
                  evidence:Proof,added:Added,knowledge:Keys,sources:Sources},
      Steps = [Step|Rest],
      chain(Rules,Next,[Chosen|Seen],Final,Rest)
    ).

satisfied(E) :- memberchk(E.status,[pass,skipped]).

fire(WM,Outputs,Next,Added) :-
    maplist(conclusion,Outputs,Pairs),
    dict_create(Delta,state,Pairs),
    ( WM.scope == session ->
        ( get_dict(min_ram_gb,Delta,_), get_dict(min_ssd_gb,Delta,_) ->
            Added = Delta.put(profile_selected,true)
        ; domain_error(incomplete_profile,Outputs) )
    ; Added = Delta
    ),
    dict_pairs(Added,_,New),
    ( member(Key-_,New), get_dict(Key,WM.derived,_) ->
        domain_error(duplicate_conclusion,Key)
    ; Next = WM.put(derived,WM.derived.put(Added))
    ).

conclusion(Atom,Atom-true) :- atom(Atom), !.
conclusion(Term,Key-Value) :- Term =.. [Key,Value].

check(WM,purpose(Expected),E) :- !,
    outcome(eq,WM.values.profile,Expected,Status),
    E = proof{field:purpose,op:eq,actual:WM.values.profile,expected:Expected,status:Status}.
check(WM,when_required(Test),E) :- !,
    ( compound(Test), Test =.. [Op,Field,Key] -> true
    ; domain_error(optional_condition,Test) ),
    supported(Op),
    ( get_dict(profile_selected,WM.derived,true) ->
        ( get_dict(Key,WM.derived,_) -> check(WM,Test,E)
        ; E = proof{field:Field,requirement:Key,status:skipped} )
    ; E = proof{field:profile_selected,status:waiting}
    ).
check(WM,Flag,E) :- atom(Flag), !,
    ( memberchk(Flag,[profile_selected,budget_ok,weight_ok]) -> true
    ; domain_error(condition,Flag) ),
    ( get_dict(Flag,WM.derived,true) -> Status=pass ; Status=waiting ),
    E = proof{field:Flag,status:Status}.
check(WM,Term,E) :-
    ( compound(Term), Term =.. [Op,Field,Key] -> supported(Op)
    ; domain_error(condition,Term) ),
    ( get_dict(Key,WM.values,Expected) ; get_dict(Key,WM.derived,Expected) ), !,
    ( get_dict(Field,WM.laptop,Actual) ->
        outcome(Op,Actual,Expected,Status),
        E = proof{field:Field,op:Op,actual:Actual,expected:Expected,status:Status}
    ; existence_error(laptop_field,Field)
    ).
check(_,Term,_) :- existence_error(requirement,Term).

supported(Op) :- ( memberchk(Op,[le,ge,eq]) -> true ; domain_error(operator,Op) ).
outcome(Op,X,Y,Status) :- ( compare_values(Op,X,Y) -> Status=pass ; Status=failed ).
compare_values(eq,X,Y) :- X == Y.
compare_values(le,X,Y) :- X =< Y.
compare_values(ge,X,Y) :- X >= Y.

% A failed comparison is an explanation, never a firing.
failed_comparison(Rules,WM,Reason) :-
    member(rule(Id,Conditions,_,_,Sources),Rules),
    member(C,Conditions), check(WM,C,E),
    E.status == failed,
    Reason = E.put(_{rule:Id,sources:Sources}).

% One JSON object on stdin. Only enumerated strings become atoms.
json_choice(Key,Text,Choice) :-
    input_contract(Key,_,choices(Choices),_,_),
    ( string(Text), member(Choice,Choices), atom_string(Choice,Text) -> true
    ; domain_error(Key,Text) ).

request(Result) :-
    json_read_dict(user_input,D,[default_tag(input)]),
    read_string(user_input,_,Tail),
    ( normalize_space(string(""),Tail) -> true ; domain_error(trailing_json,Tail) ),
    ( is_dict(D), dict_keys(D,[budget,max_weight,purpose,workload]) -> true
    ; domain_error(request_fields,D) ),
    json_choice(purpose,D.purpose,P), json_choice(workload,D.workload,L),
    infer(P,D.budget,D.max_weight,L,Result).

infer_json :-
    set_stream(user_output,encoding(utf8)),
    catch((request(Result) -> true ; throw(error(inference_failed,_))),Error,
          (message_to_string(Error,Message),
           json_write_dict(current_output,_{error:Message}),nl,halt(1))),
    json_write_dict(current_output,Result,[width(0)]),nl.
