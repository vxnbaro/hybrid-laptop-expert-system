:- module(knowledge_base, [
    load_facts/1, load_facts/2, laptop_fact/3, laptop_frame/3,
    slot_group/2, production_rule/6, knowledge_item/4,
    fuzzy_variable/6, input_contract/5, purpose_map/3, input_binding/3,
    workload_map/3
]).
:- use_module(library(process)).
:- use_module(library(readutil)).
:- use_module(library(http/json)).
:- use_module(library(lists)).

% One immutable snapshot per load. Paths follow this module, not the caller.
module_path(Relative, Path) :-
    source_file(knowledge_base:load_facts(_), Source),
    file_directory_name(Source, Dir),
    directory_file_path(Dir, Relative, Path).

load_facts(Facts) :- module_path('../data/laptops.csv', Csv), load_facts(Csv, Facts).

load_facts(Path, Facts) :-
    module_path('read_facts.py', Helper),
    process_create(path(python), ['-B', Helper, Path],
                   [stdout(pipe(Stream)), process(Pid)]),
    setup_call_cleanup(true, read_string(Stream, _, Text),
                       (close(Stream), process_wait(Pid, Status))),
    atom_json_dict(Text, Data, [default_tag(laptop)]),
    ( Status == exit(0), is_list(Data) -> Facts = Data
    ; throw(error(dataset_error(Path, Data.error), load_facts/2))
    ).

laptop_fact(Facts, Id, Fact) :-
    member(Fact, Facts),
    Id = Fact.laptop_id.

slot_group(identity, [laptop_id,model,data_origin]).
slot_group(hardware, [cpu,gpu,gpu_type,ram_gb,ssd_gb]).
slot_group(display, [srgb_pct]).
slot_group(portability, [weight_kg,battery_hours]).
slot_group(performance, [performance]).
slot_group(financial, [price_vnd]).

laptop_frame(Facts, Id, frame(laptop, Id, Groups)) :-
    laptop_fact(Facts, Id, Fact),
    findall(group(Name, Slots),
            (slot_group(Name, Keys), maplist(slot_value(Fact), Keys, Slots)),
            Groups).

slot_value(Fact, Key, slot(Key, Value)) :- get_dict(Key, Fact, Value).

% D16 and D18: input_contract(Key, Unit, Domain, Default, Step).
input_contract(purpose, atom, choices([van_phong,lap_trinh_ai,do_hoa,gaming]), lap_trinh_ai, none).
input_contract(budget, million_vnd, range(10,50), 26, 0.5).
input_contract(max_weight, kg, range(1.0,2.8), 1.6, 0.05).
input_contract(workload, level, choices([light,medium,heavy]), heavy, none).

purpose_map(van_phong, "Văn phòng / Học tập", office).
purpose_map(lap_trinh_ai, "Lập trình / Trí tuệ nhân tạo (AI)", programming).
purpose_map(do_hoa, "Thiết kế đồ họa / Dựng phim", design).
purpose_map(gaming, "Chơi game (Gaming)", gaming).

% D18: representative numeric values for the existing MVP fuzzy engine.
workload_map(light, "Nhẹ", 3.0).
workload_map(medium, "Vừa", 5.5).
workload_map(heavy, "Nặng", 8.0).

input_binding(purpose, purpose, purpose_map).
input_binding(budget, budget, integer_vnd(1000000)).
input_binding(max_weight, max_weight_kg, kg).
input_binding(workload, performance, context).

% Rule data only. Keys on the right of comparisons name requirements.
production_rule(r01, [purpose(office)], [min_ram_gb(8),min_ssd_gb(256)],
    [k005], [a1], "Học tập và văn phòng").
production_rule(r02, [purpose(programming)], [min_ram_gb(16),min_ssd_gb(512)],
    [k006,k007], [a2], "Lập trình với IDE").
production_rule(r03, [purpose(gaming)],
    [min_ram_gb(16),min_ssd_gb(512),required_gpu_type("dedicated")],
    [k007,k008,k009], [a3], "Chơi game với GPU rời").
production_rule(r04, [purpose(design)],
    [min_ram_gb(16),min_ssd_gb(512),min_srgb_pct(95)],
    [k007,k010,k011], [a4], "Thiết kế ảnh cho web").
production_rule(r05, [le(price_vnd,budget)], [budget_ok],
    [k002], [br1], "Giá trong ngân sách, kể cả bằng trần").
production_rule(r06, [profile_selected,budget_ok,weight_ok,ge(ram_gb,min_ram_gb),
    ge(ssd_gb,min_ssd_gb),when_required(eq(gpu_type,required_gpu_type)),
    when_required(ge(srgb_pct,min_srgb_pct))], [eligible],
    [k001,k002,k005,k006,k007,k008,k009,k010,k011],
    [br1,a1,a2,a3,a4,d16], "Thỏa tất cả điều kiện áp dụng cho cùng một máy").
production_rule(r07, [le(weight_kg,max_weight_kg)], [weight_ok],
    [], [d16], "Trọng lượng máy nhỏ hơn hoặc bằng giới hạn người dùng chọn").

% Knowledge ID, kind, representation, provenance.
knowledge_item(k001, crisp, single_purpose, [br1]).
knowledge_item(k002, crisp, rule(r05), [br1]).
knowledge_item(k003, factual, fact("SYN-013"), [br2,a5]).
knowledge_item(k004, factual, fact("SYN-014"), [br2,a5]).
knowledge_item(k005, crisp, rule(r01), [a1,sw1]).
knowledge_item(k006, crisp, rule(r02), [a2,sw2]).
knowledge_item(k007, crisp, rules([r02,r03,r04]), [a2,a3,a4]).
knowledge_item(k008, crisp, rule(r03), [a3,sw3]).
knowledge_item(k009, crisp, rule(r03), [a3]).
knowledge_item(k010, crisp, rule(r04), [a4,sw4]).
knowledge_item(k011, crisp, rule(r04), [a4]).
knowledge_item(k012, heuristic_fuzzy, variable(weight), [a6,vk4]).
knowledge_item(k013, heuristic_fuzzy, variable(battery), [a6,vk4]).
knowledge_item(k014, heuristic_fuzzy, variable(performance), [a6,vk4]).
knowledge_item(k015, crisp, output_limit(3,eligible_with_valid_score), [br1,vk4]).

fuzzy_variable(performance,input,performance,range(0,100),points,[weak,medium,strong]).
fuzzy_variable(weight,input,weight_kg,range(0.9,3),kg,[light,medium,heavy]).
fuzzy_variable(battery,input,battery_hours,range(2,16),hours,[poor,average,good]).
fuzzy_variable(suitability,output,none,range(0,100),points,[low,medium,high]).
