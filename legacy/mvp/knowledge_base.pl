:- encoding(utf8).

% ==============================================================================
% 1. CO SO DU LIEU SU KIEN: laptop(ID, Ten, Gia, TrongLuong, RAM, GPU, MauSac, PhanKhuc, MucDich)
% ==============================================================================
laptop(l01, 'Acer Aspire 3',             11.5, 1.70, 8,  khong, tieu_chuan, pho_thong,     van_phong).
laptop(l02, 'Dell Inspiron 14',          16.5, 1.50, 16, khong, tieu_chuan, tam_trung,     van_phong).
laptop(l03, 'ASUS Zenbook 14 OLED',      22.5, 1.20, 16, khong, srgb_100,   tam_trung,     van_phong).
laptop(l04, 'Lenovo ThinkPad X1 Carbon', 36.0, 1.12, 16, khong, srgb_100,   hieu_nang_cao, van_phong).

laptop(l05, 'HP Pavilion 15',            15.5, 1.75, 16, khong, tieu_chuan, pho_thong,     lap_trinh_ai).
laptop(l06, 'Lenovo IdeaPad Pro 5',      24.5, 1.46, 16, co,    srgb_100,   hieu_nang_cao, lap_trinh_ai).
laptop(l07, 'MacBook Pro 14 M3 Pro',     46.0, 1.60, 18, co,    srgb_100,   chuyen_nghiep, lap_trinh_ai).

laptop(l08, 'ASUS Vivobook Pro 15 OLED', 23.0, 1.80, 16, co,    srgb_100,   tam_trung,     do_hoa).
laptop(l09, 'Dell XPS 15 9530',          42.0, 1.86, 32, co,    srgb_100,   chuyen_nghiep, do_hoa).

laptop(l10, 'Acer Nitro V 15',           19.5, 2.10, 16, co,    tieu_chuan, tam_trung,     gaming).
laptop(l11, 'Lenovo Legion 5 Pro',       33.0, 2.50, 16, co,    srgb_100,   hieu_nang_cao, gaming).
laptop(l12, 'ASUS ROG Zephyrus G14',     38.5, 1.50, 32, co,    srgb_100,   chuyen_nghiep, gaming).

% Bang quy doi thu bac phan khuc tu tang mo
tier_rank(pho_thong, 1).
tier_rank(tam_trung, 2).
tier_rank(hieu_nang_cao, 3).
tier_rank(chuyen_nghiep, 4).

% ==============================================================================
% 2. QUY TAC CUNG (HARD RULE ENFORCEMENT)
% ==============================================================================
check_hard_rules(Gia, TrongLuong, RAM, GPU, MauSac, MucDich, FuzzyTier, MaxBudget, MaxWeight, HardTrace) :-
    Gia =< MaxBudget,
    TrongLuong =< MaxWeight,
    check_hardware_rule(MucDich, FuzzyTier, RAM, GPU, MauSac, HardwareRule),
    HardTrace = ['HR1: Dat tran ngan sach', 'HR2: Dat gioi han trong luong', HardwareRule].

check_hardware_rule(do_hoa, _, RAM, co, srgb_100, 'HR3_DOHOA: Bat buoc GPU roi + RAM >= 16GB + Man 100% sRGB') :-
    RAM >= 16, !.
check_hardware_rule(gaming, _, RAM, co, _, 'HR3_GAMING: Bat buoc GPU roi + RAM >= 16GB') :-
    RAM >= 16, !.
check_hardware_rule(lap_trinh_ai, FuzzyTier, RAM, co, _, 'HR3_AI_NANG: Tac vu AI nang -> Bat buoc GPU roi + RAM >= 16GB') :-
    member(FuzzyTier, [hieu_nang_cao, chuyen_nghiep]),
    RAM >= 16, !.
check_hardware_rule(lap_trinh_ai, FuzzyTier, RAM, _, _, 'HR3_AI_COBAN: Lap trinh co ban -> Yeu cau RAM >= 16GB') :-
    member(FuzzyTier, [pho_thong, tam_trung]),
    RAM >= 16, !.
check_hardware_rule(van_phong, _, RAM, _, _, 'HR3_VP: Tac vu van phong -> Yeu cau RAM >= 8GB') :-
    RAM >= 8, !.

% ==============================================================================
% 3. LUAT SUY DIEN CHUYEN GIA (IF-THEN) & VET GIAI THICH (EXPLAINABILITY)
% ==============================================================================
recommend(MaxBudget, MaxWeight, MucDich, FuzzyTier, ID, Ten, Gia, TrongLuong, RAM, GPU, MauSac, FullTrace) :-
    laptop(ID, Ten, Gia, TrongLuong, RAM, GPU, MauSac, MachineTier, MachinePurpose),
    % Kiem tra muc dich phu hop (cho phep may Do hoa/Gaming phuc vu tot Lap trinh AI)
    match_purpose(MucDich, MachinePurpose, PurposeRule),
    % Thuc thi nhom quy tac cung
    check_hard_rules(Gia, TrongLuong, RAM, GPU, MauSac, MucDich, FuzzyTier, MaxBudget, MaxWeight, HardTrace),
    % Doi chieu phan khuc tu tang Logic Mo
    match_fuzzy_tier(FuzzyTier, MachineTier, TierRule),
    append(HardTrace, [PurposeRule, TierRule], FullTrace).

match_purpose(MucDich, MucDich, Rule) :- !,
    format(atom(Rule), 'R_PURPOSE: Khop nhom nhu cau chinh (~w)', [MucDich]).
match_purpose(lap_trinh_ai, MachinePurpose, Rule) :-
    member(MachinePurpose, [do_hoa, gaming]),
    format(atom(Rule), 'R_CROSS: May chuyen ~w co GPU roi dap ung tot Lap trinh/AI', [MachinePurpose]).

match_fuzzy_tier(FuzzyTier, MachineTier, Rule) :-
    FuzzyTier == MachineTier, !,
    format(atom(Rule), 'R_FUZZY_EXACT: Khop 100% phan khuc suy dien mo (~w)', [FuzzyTier]).
match_fuzzy_tier(FuzzyTier, MachineTier, Rule) :-
    tier_rank(FuzzyTier, R1),
    tier_rank(MachineTier, R2),
    Diff is abs(R1 - R2),
    Diff =:= 1,
    format(atom(Rule), 'R_FUZZY_ADJ: Phan khuc may (~w) tuong thich can ke voi ket qua mo (~w)', [MachineTier, FuzzyTier]).

% ==============================================================================
% 4. LY DO LOAI TRU DAU TIEN (NEGATIVE EXPLAINABILITY)
% ==============================================================================
reject_reason(MaxBudget, MaxWeight, MucDich, FuzzyTier,
              Gia, TrongLuong, RAM, GPU, MauSac,
              MachineTier, MachinePurpose, Reason) :-
    (   \+ match_purpose(MucDich, MachinePurpose, _)
    ->  format(atom(Reason),
               'Purpose: Nhóm mục đích của máy (~w) không phù hợp yêu cầu (~w)',
               [MachinePurpose, MucDich])
    ;   \+ (Gia =< MaxBudget)
    ->  format(atom(Reason),
               'HR1: Giá ~w triệu đồng vượt ngân sách ~w triệu đồng',
               [Gia, MaxBudget])
    ;   \+ (TrongLuong =< MaxWeight)
    ->  format(atom(Reason),
               'HR2: Trọng lượng ~w kg vượt giới hạn ~w kg',
               [TrongLuong, MaxWeight])
    ;   \+ check_hardware_rule(MucDich, FuzzyTier, RAM, GPU, MauSac, _)
    ->  % Cấu hình tham chiếu chỉ dùng để lấy mô tả luật HR3 đang áp dụng.
        once(check_hardware_rule(MucDich, FuzzyTier, 32, co, srgb_100, HardwareRule)),
        format(atom(Reason),
               'HR3: Cấu hình thực tế (RAM ~w GB, GPU rời=~w, màn hình=~w) không đáp ứng yêu cầu phần cứng. Yêu cầu: ~w',
               [RAM, GPU, MauSac, HardwareRule])
    ;   \+ match_fuzzy_tier(FuzzyTier, MachineTier, _)
    ->  once(tier_rank(FuzzyTier, RequiredRank)),
        once(tier_rank(MachineTier, ActualRank)),
        Gap is abs(RequiredRank - ActualRank),
        format(atom(Reason),
               'R_FUZZY: Phân khúc máy (~w) lệch ~w bậc so với phân khúc yêu cầu (~w); chỉ chấp nhận trùng hoặc lệch một bậc',
               [MachineTier, Gap, FuzzyTier])
    ;   fail
    ).

% ==============================================================================
% 5. CONG TRUY VAN CHO PYTHON (CLI INTERFACE)
% ==============================================================================
run_query(MaxBudget, MaxWeight, MucDich, FuzzyTier) :-
    forall(
        laptop(ID, Ten, Gia, TrongLuong, RAM, GPU, MauSac, MachineTier, MachinePurpose),
        (   recommend(MaxBudget, MaxWeight, MucDich, FuzzyTier,
                      ID, Ten, Gia, TrongLuong, RAM, GPU, MauSac, Trace)
        ->  atomic_list_concat(Trace, ' ; ', TraceStr),
            format('RESULT|~w|~w|~w|~w|~w|~w|~w|~w~n', [ID, Ten, Gia, TrongLuong, RAM, GPU, MauSac, TraceStr])
        ;   reject_reason(MaxBudget, MaxWeight, MucDich, FuzzyTier,
                          Gia, TrongLuong, RAM, GPU, MauSac,
                          MachineTier, MachinePurpose, Reason)
        ->  format('REJECT|~w|~w|~w|~w|~w~n', [ID, Ten, Gia, TrongLuong, Reason])
        ;   throw(error(classification_inconsistency(ID),
                        context(run_query/4, 'Không có nghiệm recommend và không xác định được lý do loại trừ')))
        )
    ).