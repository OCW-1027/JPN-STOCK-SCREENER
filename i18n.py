# -*- coding: utf-8 -*-
"""UI 문구 · 업종명 한국어/일본어 사전"""

UI = {
    "ko": dict(
        lang_name="한국어", other_lang="日本語",
        tab_short="단기 시그널", tab_long="중장기 시그널", tab_fund="가치·펀더", tab_all="전 종목",
        strip_label="업종별 당일 등락 중앙값 · <b class=\"srk top\">RS#순위</b> = 업종 상대강도(최근 3~12개월 업종 수익률 순위, #1이 가장 강함) · 탭하면 업종 필터",
        search_ph="코드 · 종목명 검색", hint="행 클릭 → 상세(포지션 계산기·테크니컬·숏 기관·사업) · ↗ 차트",
        preset_label="표시 항목", preset_tech="테크니컬", preset_fin="재무", preset_all="전체",
        preset_growth="성장", tab_growth="성장주",
        c_revq="매출YoY(분기)", c_revy="매출YoY(연간)", c_revt="매출YoY(TTM)",
        c_revqq="매출QoQ", c_cagr="매출5년CAGR", c_epsq="EPS YoY(분기)",
        c_opm="영업이익률%", c_roic="ROIC%", c_psr="PSR", c_de="부채비율",
        c_inflow="유입배", c_score="점수", c_vwap="VWAP괴리%", c_fturn="유동회전%", c_fpct="유동비율%",
        detail_open="상세열기", detail_close="닫기",
        c_rs="상대강도RS", rs_strong="주도주권", rs_weak="약세", sec_rs="업종 상대강도",
        rs_name="상대강도(RS)", srk_tip="업종 상대강도 순위 — 이 업종 종목들의 RS 평균이 전체 업종 중 몇 등인지. #1~5는 주도 업종",
        rs_l4="주도", rs_l3="강", rs_l2="보통", rs_l1="약", rs_expl="상위 {p}% — 최근 3~12개월 수익률이 시장 종목의 {r}%보다 높음",
        sec_lead="주도 업종", sec_mid="중위 업종", sec_lag="소외 업종",
        rg_on="RISK-ON · 상승 장세", rg_mid="중립 · 혼조", rg_off="RISK-OFF · 조정 장세", rg_10d="10일 전 대비", rg_nhnl="52주 신고가/신저가",
        rg_tip="시장 넓이(브레드스)로 판정. 200MA 위 종목 60%↑ & 50MA 위 55%↑ = Risk-on / 200MA 위 40%↓ 또는 50MA 위 35%↓ = Risk-off. 오닐: '시장이 조정 국면이면 아무리 좋은 종목도 사지 마라.' Risk-off에선 신규 매수 보류·포지션 축소가 기본.",
        c_tvol="목표변동성", f_vt="변동성 타게팅 =", f_vt_calc="ATR {a}%×√250 ≈ 연변동성 {v}% → 목표 {t}% ÷ {v}% = 비중 {w}%",
        f_vt_less="손절 기준보다 적게 — 변동성이 커서 줄여야", f_vt_more="손절 기준보다 많아도 됨", f_vt_same="손절 기준과 비슷",
        mtf_title="멀티 타임프레임", mtf_sum="강세 {b} · 약세 {s} / {n}", mtf_trend="추세",
        tf_60="60분", tf_240="4시간", tf_D="일봉", tf_W="주봉", tf_M="월봉",
        mtf_pullback="추세 내 눌림목 — 상위 TF 강세, 단기 조정 중. 손절 후보(20MA·기준선)와 궁합",
        mtf_aligned_up="전 TF 정렬 상승 — 추세 추종 유리, 다만 과열(RSI 70↑) 확인",
        mtf_counter="역추세 반등 — 상위 TF 약세에서 단기만 강세. 기대값 낮게, 목표 짧게",
        mtf_aligned_dn="전 TF 정렬 하락 — 매수 보류. 바닥매집·숏스퀴즈 시그널 있을 때만 검토",
        mtf_mixed="TF 간 엇갈림 — 방향성 약함. 포지션 축소 또는 관망",
        mtf_asof="60분·4시간은 페이지 생성 시각의 마지막 봉 기준 (장 마감 후엔 종가 시점 상태)",
        c_ladder="가격 사다리 (손절·진입·목표 vs 테크니컬 레벨)", c_scen="손익 시나리오 (운용자금 대비)",
        c_chart="차트 보기", c_chart_close="숨기기", c_chart_t="최근 종가 차트", c_minlot="↓ 최소 {lot}주로 살 경우", c_nochart="차트 데이터가 아직 없습니다", c_now="현재",
        c_chartnote="최근 {n}거래일 종가 (스크리너 일별 기록) · 점선: 손절·1R·2R",
        l_res="진입~2R 사이 저항 {n}개", l_sup="진입~손절 사이 지지 {n}개", f_label="수량 =",
        detail_hint="행을 누르면 포지션 계산기 · 테크니컬 레벨 · 공개 숏 기관 · 사업 소개가 펼쳐집니다. 차트는 오른쪽 끝 ↗",
        calc_title="📐 포지션 계산기", calc_sub="손절 거리로 수량 산출 · 운용자금·리스크는 시장별로 기억",
        c_acct="운용자금", c_acct_ex="예: 15000000", c_risk="리스크", c_gapsc="갭", c_entry="진입가", c_stop="손절", c_custom="직접",
        c_levels="테크니컬 레벨 (현재가 대비)", c_ind="보조 지표", c_need="운용자금·리스크·진입가를 입력하세요", c_badstop="손절가는 진입가보다 낮아야 합니다",
        o_dist="손절 거리", o_riskamt="리스크 금액", o_qty="수량", o_unit="주 내림", o_realrisk="실제 리스크", o_inv="투자금액",
        o_stoploss="손절 손실", o_gap="갭 -{g}% 시", o_target="목표", o_ev="기대값(+5일)", o_ev_txt="시그널 {k}개 실측 평균 {a}% ÷ 손절폭 · 승률 {w}%",
        w_tight="손절이 ATR의 {r}배 — 일상 변동에 걸릴 수 있음", w_far="손절 거리 {p}% — 너무 멀어 수량이 비현실적",
        w_nolot="계산 {q}주 < 최소 {lot}주. 1단원이면 리스크 {r}%", w_conc="한 종목에 계좌의 {p}% — 집중도 주의",
        lv_vcp="VCP 피벗", st_vcp="VCP 손절", lv_hi52="52주 고가", lv_lo52="52주 저가", lv_bbu="BB 상단", lv_bbl="BB 하단", lv_r1="피벗 R1", lv_s1="피벗 S1",
        lv_cloudt="구름 상단", lv_cloudb="구름 하단", lv_conv="전환선", lv_base="기준선",
        st_ma20="20MA 아래", st_ma50="50MA 아래", st_base="기준선 아래",
        i_trend="추세", i_range="횡보", i_os="과매도", i_ob="과매수", i_sbuy="강한매수", i_buy="매수", i_ssell="강한매도", i_sell="매도", i_neutral="중립",
        c_cleared="청산", c_gy="역일보(엔)", c_gypct="역일보연율%", fresh_premium="역일보",
        who_title="공개 숏 포지션 기관", who_sum="합계 {p}% · {n}곳", who_gy="역일보 {r}엔/일 (연율 {p}%)",
        who_tip="JPX 공시 기준(발행주식 0.5%↑)을 넘긴 포지션만. 바클레이즈·골드만·모건스탠리MUFG 등은 대부분 헤지펀드 고객의 프라임 브로커 명의이므로 '그 증권사의 견해'가 아니라 '그 창구를 통해 누군가 숏을 잡았다'로 읽으세요. Δ는 직전 공시 대비.",
        c_svpct="공매도비중%", c_svchg="비중Δ", c_si="숏잔고(백만)", c_dtc="숏커버일",
        c_frgn_d="외국인연속", c_frgn5="외국인5일", c_frgn_r="외국인지분%",
        c_inst_d="기관연속", c_inst5="기관5일", c_indi5="개인5일", c_mratio="대차배율", c_mdays="신용부담일", c_mbuychg="신용매수Δ", c_spct="공개숏포지션%", c_schg="숏포지션Δ",
        preset_supply="수급", c_peg="PEG", c_ytd="연초대비%", c_hi52="52주고가", c_lo52="52주저가",
        c_vcp="피벗까지%", c_pos52="52주위치%", c_perfy="1년%",
        s_growth="고성장", s_accel="이익가속", s_garp="저평가성장", s_inflow="지속유입",
        s_squeeze="숏스퀴즈", s_churn="손바뀜", s_accum="바닥매집", s_distrib="상투분산", s_tt="트렌드템플릿", s_vcp="VCP수축",
        stage_lbl="스테이지", stage_1="바닥 다지기", stage_2="상승 추세", stage_3="천장 형성", stage_4="하락 추세",
        earn_lbl="실적 발표 D-{d}", w_earn="실적 발표 D-{d} — 갭 시나리오 {g}%로는 부족할 수 있음. 발표 전 포지션 축소 또는 통과 후 진입 검토",
        fresh_title="데이터 기준", fresh_price="시세", fresh_margin="신용잔고(일별)", fresh_short="공개숏포지션",
        fresh_investor="투자자별매매", fresh_finra="공매도비중", fresh_si="숏잔고(격주)", tab_sup="수급",
        streak_new="NEW", dropped="이탈", dropped_tip="어제까지 켜져 있다가 오늘 꺼진 시그널 수",
        tab_mine="내 종목", c_star_p="등록가", c_star_r="등록후", star_exp="내보내기", star_imp="가져오기",
        star_imported="{n}종목을 가져왔습니다",
        link_copy="현재 화면 링크", link_copied="복사됨 ✓", nav_macro="📊 마켓 지표",
        # 모바일 상단 메뉴(6칸 × 2줄)용 짧은 이름 — 4글자 이내
        nav_macro_s="마켓지표", nav_study_s="연상사고", nav_dash_s="글로벌", ai_btn="🤖 AI 토론 분석 복사", ai_done="복사됨 — Claude에 붙여 넣으세요", ai_tip="이 종목의 데이터와 토론 지시문을 복사합니다. Claude나 ChatGPT 채팅에 붙여 넣으면 분석 담당 4명과 강세·약세·리스크 담당이 토론한 결과를 받습니다.",
        ai_fund="펀더멘털", ai_grow="성장", ai_tech="테크니컬", ai_ret="수익률", ai_lv="가격 레벨", ai_sup="수급", ai_earn="실적 발표", ai_mkt="시장 상태",
        ai_bt="+5일 실측 승률 {w}%, 평균 {a}%, n={n}", ai_data="[스크리너 데이터]",
        ai_head="{n} 종목을 투자위원회 방식으로 분석해 주세요. 데이터 기준 시각은 {d}입니다.",
        ai_rule=("[진행 방식] 각 단계는 앞 단계 내용을 근거로 이어 주세요.\n"
                 "1. 분석 4명: 펀더멘털, 테크니컬, 수급, 뉴스 담당이 각각 핵심 근거 2~3개와 결론(긍정/중립/부정)을 냅니다. 뉴스 담당은 웹 검색으로 최근 2주 뉴스·공시·실적을 확인하고 날짜와 출처를 적습니다.\n"
                 "2. 토론: 강세 담당이 매수 논리를, 약세 담당이 반대 논리를 제시하고 서로의 가장 강한 주장을 한 번씩 반박합니다.\n"
                 "3. 리스크 담당: 이 논리가 틀렸다고 볼 조건과 가격, 실적 발표·수급 위험을 짚습니다.\n"
                 "4. 위원장: 진입 검토 / 관망 / 제외 중 하나로 정리하고, 확신도(상·중·하), 판단이 바뀔 조건 3개, 다음에 확인할 일정을 적습니다.\n"
                 "[규칙] 숫자는 위 데이터를 그대로 인용하고 새로 추정하지 마세요. 웹에서 찾은 숫자는 출처를 붙이세요. 위 데이터와 웹 정보가 다르면 다르다고 적으세요. "
                 "시그널의 실측 성적이 나쁘면 그 시그널을 매수 근거로 쓰지 마세요. 확인하지 못한 것은 '확인 못 함'이라고 적으세요. 최종 판단은 제가 합니다."),
        nav_radar="🎯 셋업 레이더", nav_radar_s="레이더", nav_rank_s="순위추이", nav_bt_s="성과분석",
        nav_brief="📋 브리프", nav_brief_s="브리프",
        wl_sel="선택 {n}종목 담기", wl_dl="관심종목 내보내기", wl_all="필터 전체 담기",
        wl_clear="선택 해제", wl_hint="체크 → 내보내기 → 트레이딩뷰 관심목록에서 가져오기",
        foot_toggle="시그널 판정 기준 자세히 보기",
        and_off="OR", and_on="AND",
        and_tip="여러 시그널을 켰을 때: OR=하나라도 해당 / AND=전부 해당하는 종목만. 예) 신고가권+지속유입+저평가를 AND로 교차 검색",
        delay="15분 지연 스냅샷",
        delay_tip="장중에는 15분 지연 시세를 15분 간격으로 갱신합니다. 16:30 이후 표시되는 데이터가 당일 종가 기준입니다. 시그널·거래량은 갱신 시점의 값이므로 장중에는 하루치가 덜 반영됩니다.",
        tab_dis="공시", dis_none="표시할 공시가 없습니다 (오늘·전영업일 기준)",
        dis_hint="행 클릭 → 공시 PDF · 사업내용 클릭 → 회사 소개",
        dis_all="전체", nav_bt="📊 성과분석", nav_rank="📈 순위 추이", nav_dash="🌐 글로벌 대시보드", nav_study="🧠 연상 사고",
        biz_loading="회사 프로필 불러오는 중…",
        biz_none="서술형 소개 수집 대기 중 — 시총 상위부터 매일 자동 수집됩니다 (영문)",
        kw_labels=["상방수정","하방수정","증배·복배","감배·무배","자사주","주식분할",
                   "결산","실적예상","배당예상","제휴","TOB","월차"],
        meta_pre="데이터 기준", meta_up="▲빨강=상승", meta_dn="▼파랑=하락", meta_stocks="종목",
        prev="◀ 이전", next="다음 ▶", stat="필터 결과 {n}종목",
        c_code="코드", c_name="종목명", c_sector="업종", c_seg="구분", c_sig="시그널",
        c_price="주가", c_chg="등락%", c_gap="갭%", c_ext="이격200%", c_vol="거래량",
        c_rsi="RSI", c_w="1주%", c_m="1개월%", c_3m="3개월%", c_per="PER", c_pbr="PBR",
        c_eps="EPS", c_roe="ROE%", c_div="배당%", c_eq="자기자본%", c_macd="MACD-H", c_biz="사업내용",
        s_spike="급증", s_x5="5MA돌파", s_x20="20MA돌파", s_high="신고가권", s_gap="갭업",
        s_over="과매도반등", s_gc="GC직후", s_rec="200탈환", s_trend="정배열", s_macd="MACD골든",
        s_value="저평가", s_dividend="고배당", s_qual="우량",
        foot=("단기: <b>급증</b> 거래량 10일 평균 대비 2.5배↑ · <b>5MA/20MA돌파</b> 당일 상향 통과 · "
              "<b>신고가권</b> 52주 고가 98%↑ · <b>갭업</b> +3%↑ · <b>과매도반등</b> RSI≤32에서 반등<br>"
              "중장기: <b>GC직후</b> 20일선이 200일선을 갓 상향 · <b>200탈환</b> 200일선 회복 직후 · "
              "<b>정배열</b> 주가&gt;5&gt;20&gt;200 · <b>MACD골든</b> 시그널선 상향 직후<br>"
              "가치·펀더: <b>저평가</b> PER≤10 &amp; PBR≤1 · <b>고배당</b> 배당수익률 4%↑ · "
              "<b>우량</b> ROE≥15% &amp; 자기자본비율≥50%<br>"
              "성장: <b>고성장</b> 매출 YoY(분기)≥20% &amp; 5년CAGR≥10% · "
              "<b>이익가속</b> EPS YoY≥10% &amp; 매출 성장의 1.5배↑ · "
              "<b>저평가성장</b> PSR≤2 &amp; 매출 YoY≥10% &amp; 영업이익률≥5%<br>"
              "수급: 시장마다 공개되는 데이터가 달라 표시 항목이 다릅니다 — "
              "<b>일본</b> 대차배율·신용부담일·신용매수Δ·기관공매도(JPX) · "
              "<b>한국</b> 외국인·기관·개인 순매수와 연속일수(네이버) · "
              "<b>미국</b> 공매도비중·숏잔고·숏커버일(FINRA)<br>"
              "자금: <b>지속유입</b> 5일 매매대금이 60일 평균의 1.3배↑ 3일 연속 · "
              "<b>유입배</b>=5일/60일 매매대금 비율 · <b>점수</b>=발생 시그널 가중합<br>"
              "지표는 스냅샷 기반 근사치이며 매매 판단의 보조 자료입니다. 데이터: TradingView{credit}"),
    ),
    "ja": dict(
        lang_name="日本語", other_lang="한국어",
        tab_short="短期シグナル", tab_long="中長期シグナル", tab_fund="バリュー・財務", tab_all="全銘柄",
        strip_label="業種別 当日騰落率の中央値 · <b class=\"srk top\">RS#順位</b> = 業種の相対強度(直近3〜12ヶ月の業種リターン順位、#1が最強) · タップで業種フィルタ",
        search_ph="コード・銘柄名で検索", hint="行クリック → 詳細(ポジション計算機・テクニカル・ショート機関・事業) · ↗ チャート",
        preset_label="表示項目", preset_tech="テクニカル", preset_fin="財務", preset_all="すべて",
        preset_growth="成長", tab_growth="成長株",
        c_revq="売上YoY(四半期)", c_revy="売上YoY(通期)", c_revt="売上YoY(TTM)",
        c_revqq="売上QoQ", c_cagr="売上5年CAGR", c_epsq="EPS YoY(四半期)",
        c_opm="営業利益率%", c_roic="ROIC%", c_psr="PSR", c_de="負債比率",
        c_inflow="流入倍", c_score="スコア", c_vwap="VWAP乖離%", c_fturn="浮動株回転%", c_fpct="浮動株比率%",
        detail_open="詳細", detail_close="閉じる",
        c_rs="相対強度RS", rs_strong="主導株圏", rs_weak="弱い", sec_rs="業種の相対強度",
        rs_name="相対強度(RS)", srk_tip="業種の相対強度順位 — この業種の銘柄RS平均が全業種中何位か。#1〜5は主導業種",
        rs_l4="主導", rs_l3="強", rs_l2="普通", rs_l1="弱", rs_expl="上位{p}% — 直近3〜12ヶ月のリターンが市場銘柄の{r}%より高い",
        sec_lead="主導業種", sec_mid="中位業種", sec_lag="出遅れ業種",
        rg_on="RISK-ON · 上昇相場", rg_mid="中立 · まちまち", rg_off="RISK-OFF · 調整相場", rg_10d="10日前比", rg_nhnl="52週高値/安値更新",
        rg_tip="市場の広がり(ブレッドス)で判定。200MA上60%↑かつ50MA上55%↑=Risk-on / 200MA上40%↓または50MA上35%↓=Risk-off。オニール『相場が調整局面なら、どんな良い銘柄も買うな』。Risk-offでは新規買い見送り・ポジション縮小が基本。",
        c_tvol="目標ボラ", f_vt="ボラティリティ・ターゲティング =", f_vt_calc="ATR {a}%×√250 ≈ 年率ボラ {v}% → 目標 {t}% ÷ {v}% = 比率 {w}%",
        f_vt_less="損切り基準より少なく — ボラが大きいので縮小", f_vt_more="損切り基準より多くてよい", f_vt_same="損切り基準とほぼ同じ",
        mtf_title="マルチタイムフレーム", mtf_sum="強気 {b} · 弱気 {s} / {n}", mtf_trend="トレンド",
        tf_60="60分", tf_240="4時間", tf_D="日足", tf_W="週足", tf_M="月足",
        mtf_pullback="トレンド内の押し目 — 上位TF強気、短期は調整中。損切り候補(20MA・基準線)と相性良",
        mtf_aligned_up="全TF上昇で一致 — 順張り有利、ただし過熱(RSI70↑)を確認",
        mtf_counter="逆張り反発 — 上位TF弱気で短期のみ強気。期待値は低め、目標は短く",
        mtf_aligned_dn="全TF下落で一致 — 買い見送り。底値集積・踏み上げシグナル時のみ検討",
        mtf_mixed="TF間で不一致 — 方向感弱い。ポジション縮小か様子見",
        mtf_asof="60分・4時間はページ生成時刻の最終足基準 (大引け後は終値時点の状態)",
        c_ladder="価格ラダー (損切り・エントリー・目標 vs テクニカル水準)", c_scen="損益シナリオ (運用資金比)",
        c_chart="チャート", c_chart_close="隠す", c_chart_t="直近終値チャート", c_minlot="↓ 最小{lot}株で買う場合", c_nochart="チャートデータがまだありません", c_now="現在",
        c_chartnote="直近{n}営業日の終値 (スクリーナー日次記録) · 点線: 損切り・1R・2R",
        l_res="エントリー〜2R間の抵抗 {n}本", l_sup="エントリー〜損切り間の支持 {n}本", f_label="数量 =",
        detail_hint="行をクリックするとポジション計算機・テクニカル水準・公開ショート機関・事業紹介が開きます。チャートは右端の ↗",
        calc_title="📐 ポジション計算機", calc_sub="損切り幅から数量を算出 · 運用資金・リスクは市場別に記憶",
        c_acct="運用資金", c_acct_ex="例: 15000000", c_risk="リスク", c_gapsc="ギャップ", c_entry="エントリー", c_stop="損切り", c_custom="手入力",
        c_levels="テクニカル水準 (現在値比)", c_ind="補助指標", c_need="運用資金・リスク・エントリーを入力してください", c_badstop="損切りはエントリーより低い必要があります",
        o_dist="損切り幅", o_riskamt="リスク金額", o_qty="数量", o_unit="株切捨", o_realrisk="実リスク", o_inv="投資額",
        o_stoploss="損切り損失", o_gap="ギャップ-{g}%時", o_target="目標", o_ev="期待値(+5日)", o_ev_txt="シグナル{k}件の実測平均 {a}% ÷ 損切り幅 · 勝率{w}%",
        w_tight="損切りがATRの{r}倍 — 日常変動で刈られる恐れ", w_far="損切り幅{p}% — 遠すぎて数量が非現実的",
        w_nolot="計算{q}株 < 最小{lot}株。1単元でリスク{r}%", w_conc="1銘柄に口座の{p}% — 集中リスク",
        lv_vcp="VCPピボット", st_vcp="VCP損切り", lv_hi52="52週高値", lv_lo52="52週安値", lv_bbu="BB上限", lv_bbl="BB下限", lv_r1="ピボットR1", lv_s1="ピボットS1",
        lv_cloudt="雲上限", lv_cloudb="雲下限", lv_conv="転換線", lv_base="基準線",
        st_ma20="20MA下", st_ma50="50MA下", st_base="基準線下",
        i_trend="トレンド", i_range="レンジ", i_os="売られすぎ", i_ob="買われすぎ", i_sbuy="強い買い", i_buy="買い", i_ssell="強い売り", i_sell="売り", i_neutral="中立",
        c_cleared="清算", c_gy="逆日歩(円)", c_gypct="逆日歩年率%", fresh_premium="逆日歩",
        who_title="公開ショートポジション機関", who_sum="合計 {p}% · {n}社", who_gy="逆日歩 {r}円/日 (年率 {p}%)",
        who_tip="JPX開示基準(発行株式0.5%↑)を超えたポジションのみ。バークレイズ・ゴールドマン・モルガンMUFG等は多くがヘッジファンド顧客のプライムブローカー名義のため、'その証券会社の見解'ではなく'その窓口で誰かがショートを建てた'と読んでください。Δは前回開示比。",
        c_svpct="空売り比率%", c_svchg="比率Δ", c_si="ショート残(百万)", c_dtc="カバー日数",
        c_frgn_d="外国人連続", c_frgn5="外国人5日", c_frgn_r="外国人保有%",
        c_inst_d="機関連続", c_inst5="機関5日", c_indi5="個人5日", c_mratio="貸借倍率", c_mdays="信用負担日", c_mbuychg="信用買Δ", c_spct="公開ショート%", c_schg="ショートΔ",
        preset_supply="需給", c_peg="PEG", c_ytd="年初来%", c_hi52="52週高値", c_lo52="52週安値",
        c_vcp="ピボットまで%", c_pos52="52週位置%", c_perfy="1年%",
        s_growth="高成長", s_accel="利益加速", s_garp="割安成長", s_inflow="継続流入",
        s_squeeze="踏み上げ", s_churn="手替わり", s_accum="底値買い集め", s_distrib="天井分散", s_tt="トレンドテンプレート", s_vcp="VCP収縮",
        stage_lbl="ステージ", stage_1="底固め", stage_2="上昇トレンド", stage_3="天井形成", stage_4="下降トレンド",
        earn_lbl="決算発表 D-{d}", w_earn="決算発表 D-{d} — ギャップ想定{g}%では不足の恐れ。発表前にポジション縮小か通過後の参入を検討",
        fresh_title="データ基準", fresh_price="株価", fresh_margin="信用残(日次)", fresh_short="公開ショート",
        fresh_investor="投資家別売買", fresh_finra="空売り比率", fresh_si="ショート残(隔週)", tab_sup="需給",
        streak_new="NEW", dropped="離脱", dropped_tip="昨日まで点灯し今日消えたシグナル数",
        tab_mine="マイ銘柄", c_star_p="登録価格", c_star_r="登録後", star_exp="書き出し", star_imp="読み込み",
        star_imported="{n}銘柄を読み込みました",
        link_copy="現在の画面リンク", link_copied="コピー済 ✓", nav_macro="📊 マーケット指標",
        nav_macro_s="市場指標", nav_study_s="連想思考", nav_dash_s="世界指標", ai_btn="🤖 AI討論分析をコピー", ai_done="コピー完了 — Claudeに貼り付けてください", ai_tip="この銘柄のデータと討論の指示文をコピーします。ClaudeやChatGPTのチャットに貼り付けると、分析担当4名と強気・弱気・リスク担当が討論した結果を受け取れます。",
        ai_fund="ファンダメンタル", ai_grow="成長", ai_tech="テクニカル", ai_ret="リターン", ai_lv="価格レベル", ai_sup="需給", ai_earn="決算発表", ai_mkt="市場の状態",
        ai_bt="+5日実測 勝率{w}%、平均{a}%、n={n}", ai_data="[スクリーナーデータ]",
        ai_head="{n} を投資委員会の形式で分析してください。データの基準時刻は{d}です。",
        ai_rule=("[進め方] 各段階は前の段階の内容を根拠にしてください。\n"
                 "1. 分析4名: ファンダメンタル、テクニカル、需給、ニュースの各担当が主な根拠2〜3個と結論（肯定/中立/否定）を出します。ニュース担当はウェブ検索で直近2週間のニュース・開示・決算を確認し、日付と出典を記載します。\n"
                 "2. 討論: 強気担当が買いの論理を、弱気担当が反対の論理を示し、相手の最も強い主張に1回ずつ反論します。\n"
                 "3. リスク担当: この論理が誤りだと判断する条件と価格、決算発表・需給のリスクを挙げます。\n"
                 "4. 委員長: エントリー検討 / 様子見 / 除外のいずれかにまとめ、確信度（高・中・低）、判断が変わる条件3つ、次に確認する日程を記載します。\n"
                 "[ルール] 数字は上のデータをそのまま引用し、新たに推定しないでください。ウェブで見つけた数字には出典を付けてください。上のデータとウェブ情報が異なる場合は異なると記載してください。"
                 "シグナルの実測成績が悪い場合、そのシグナルを買いの根拠にしないでください。確認できなかったことは「確認できず」と記載してください。最終判断は私が行います。"),
        nav_radar="🎯 セットアップレーダー", nav_radar_s="レーダー", nav_rank_s="順位推移", nav_bt_s="成績分析",
        nav_brief="📋 ブリーフ", nav_brief_s="ブリーフ",
        wl_sel="選択 {n}銘柄", wl_dl="ウォッチリスト書き出し", wl_all="絞込み全件を選択",
        wl_clear="選択解除", wl_hint="チェック → 書き出し → TradingViewのウォッチリストへインポート",
        foot_toggle="シグナル判定基準を詳しく見る",
        and_off="OR", and_on="AND",
        and_tip="複数シグナル選択時: OR=いずれか該当 / AND=すべて該当する銘柄のみ。例) 高値圏+継続流入+割安をANDで絞り込み",
        delay="15分遅延スナップショット",
        delay_tip="場中は15分遅延の株価を15分間隔で更新します。16:30以降の表示が当日終値基準です。シグナル・出来高は更新時点の値のため、場中は1日分が未反映です。",
        tab_dis="開示", dis_none="表示する開示はありません（当日・前営業日）",
        dis_hint="行クリック → 開示PDF · 事業内容クリック → 会社概要",
        dis_all="すべて", nav_bt="📊 パフォーマンス", nav_rank="📈 ランキング推移", nav_dash="🌐 グローバル指標", nav_study="🧠 連想思考",
        biz_loading="会社プロフィール読み込み中…",
        biz_none="会社概要は時価総額上位から毎日自動収集中です（英文）",
        kw_labels=["上方修正","下方修正","増配・復配","減配・無配","自社株","株式分割",
                   "決算","業績予想","配当予想","提携","TOB","月次"],
        meta_pre="データ基準", meta_up="▲赤=上昇", meta_dn="▼青=下落", meta_stocks="銘柄",
        prev="◀ 前へ", next="次へ ▶", stat="該当 {n}銘柄",
        c_code="コード", c_name="銘柄名", c_sector="業種", c_seg="区分", c_sig="シグナル",
        c_price="株価", c_chg="騰落%", c_gap="ギャップ%", c_ext="200MA乖離%", c_vol="出来高",
        c_rsi="RSI", c_w="1週%", c_m="1ヶ月%", c_3m="3ヶ月%", c_per="PER", c_pbr="PBR",
        c_eps="EPS", c_roe="ROE%", c_div="配当%", c_eq="自己資本%", c_macd="MACD-H", c_biz="事業内容",
        s_spike="出来高急増", s_x5="5MA突破", s_x20="20MA突破", s_high="高値圏", s_gap="ギャップアップ",
        s_over="売られすぎ反発", s_gc="GC直後", s_rec="200MA回復", s_trend="パーフェクトオーダー",
        s_macd="MACDゴールデン", s_value="割安", s_dividend="高配当", s_qual="優良",
        foot=("短期: <b>出来高急増</b> 10日平均比2.5倍↑ · <b>5MA/20MA突破</b> 当日上抜け · "
              "<b>高値圏</b> 52週高値の98%↑ · <b>ギャップアップ</b> +3%↑ · <b>売られすぎ反発</b> RSI≤32で反発<br>"
              "中長期: <b>GC直後</b> 20MAが200MAを上抜けた直後 · <b>200MA回復</b> 回復直後 · "
              "<b>パーフェクトオーダー</b> 株価&gt;5&gt;20&gt;200 · <b>MACDゴールデン</b> シグナル線上抜け直後<br>"
              "バリュー・財務: <b>割安</b> PER≤10 かつ PBR≤1 · <b>高配当</b> 配当利回り4%↑ · "
              "<b>優良</b> ROE≥15% かつ 自己資本比率≥50%<br>"
              "成長: <b>高成長</b> 売上YoY(四半期)≥20% かつ 5年CAGR≥10% · "
              "<b>利益加速</b> EPS YoY≥10% かつ 売上成長の1.5倍↑ · "
              "<b>割安成長</b> PSR≤2 かつ 売上YoY≥10% かつ 営業利益率≥5%<br>"
              "需給: 市場ごとに公開データが異なるため表示項目が変わります — "
              "<b>日本</b> 貸借倍率・信用負担日・信用買Δ・機関空売り(JPX) ・ "
              "<b>韓国</b> 外国人・機関・個人の純買いと連続日数(NAVER) ・ "
              "<b>米国</b> 空売り比率・ショート残・カバー日数(FINRA)<br>"
              "資金: <b>継続流入</b> 5日売買代金が60日平均の1.3倍↑ 3日連続 · "
              "<b>流入倍</b>=5日/60日の売買代金比 · <b>スコア</b>=点灯シグナルの加重合計<br>"
              "指標はスナップショットに基づく概算値であり、投資判断の補助資料です。データ: TradingView{credit}"),
    ),
}

MARKET_I18N = {
    "jp": dict(ko=dict(title="JP<span>스크리너</span>", nav="🇯🇵 일본", label="도쿄증권거래소",
                       segs=["프라임", "스탠다드", "그로스"], turn="대금(억엔)", mcap="시총(억엔)", ebitda="EBITDA(억)"),
               ja=dict(title="JP<span>スクリーナー</span>", nav="🇯🇵 日本", label="東証",
                       segs=["プライム", "スタンダード", "グロース"], turn="売買代金(億円)", mcap="時価総額(億円)", ebitda="EBITDA(億)")),
    "kr": dict(ko=dict(title="KR<span>스크리너</span>", nav="🇰🇷 한국", label="코스피·코스닥",
                       segs=["코스피", "코스닥", "코넥스"], turn="대금(억원)", mcap="시총(억원)", ebitda="EBITDA(억)"),
               ja=dict(title="KR<span>スクリーナー</span>", nav="🇰🇷 韓国", label="KOSPI・KOSDAQ",
                       segs=["KOSPI", "KOSDAQ", "KONEX"], turn="売買代金(億W)", mcap="時価総額(億W)", ebitda="EBITDA(億)")),
    "us": dict(ko=dict(title="US<span>스크리너</span>", nav="🇺🇸 미국", label="NYSE·나스닥·AMEX",
                       segs=["NYSE", "NASDAQ", "AMEX"], turn="대금($M)", mcap="시총($B)", ebitda="EBITDA($M)"),
               ja=dict(title="US<span>スクリーナー</span>", nav="🇺🇸 米国", label="NYSE・NASDAQ・AMEX",
                       segs=["NYSE", "NASDAQ", "AMEX"], turn="売買代金($M)", mcap="時価総額($B)", ebitda="EBITDA($M)")),
}

# 거래대금 필터: 시장별 임계값 + 언어별 단위
MIN_FILTER = {
    "jp": dict(values=[0, 0.1, 0.5, 1, 5, 10, 50], unit=dict(ko="억엔", ja="億円")),
    "kr": dict(values=[0, 0.5, 1, 5, 10, 50, 100], unit=dict(ko="억원", ja="億W")),
    "us": dict(values=[0, 0.1, 0.5, 1, 5, 10, 50], unit=dict(ko="$M", ja="$M")),
}
TURNOVER_LABEL = dict(ko="거래대금", ja="売買代金")
ALL_LABEL = dict(ko="전체", ja="すべて")


def min_options(mkey, lang):
    """[[값, 표시라벨], ...] — 0은 '전체'."""
    m = MIN_FILTER[mkey]
    unit = m["unit"][lang]
    out = [[0, f'{TURNOVER_LABEL[lang]}: {ALL_LABEL[lang]}']]
    for v in m["values"][1:]:
        n = f"{v:g}"
        out.append([v, f"≥ {n}{unit}" if unit != "$M" else f"≥ ${n}M"])
    return out


SEG_JA = {"프라임": "プライム", "스탠다드": "スタンダード", "그로스": "グロース",
          "코스피": "KOSPI", "코스닥": "KOSDAQ", "코넥스": "KONEX", "기타": "その他"}

SECTOR = {  # TradingView sector → (ko, ja)
    "Commercial Services": ("상업서비스", "商業サービス"), "Communications": ("통신", "通信"),
    "Consumer Durables": ("내구소비재", "耐久消費財"), "Consumer Non-Durables": ("필수소비재", "生活必需品"),
    "Consumer Services": ("소비자서비스", "消費者サービス"), "Distribution Services": ("유통", "流通"),
    "Electronic Technology": ("전자·반도체", "電子・半導体"), "Energy Minerals": ("에너지", "エネルギー"),
    "Finance": ("금융", "金融"), "Government": ("공공", "公共"), "Health Services": ("의료서비스", "医療サービス"),
    "Health Technology": ("제약·바이오", "製薬・バイオ"), "Industrial Services": ("산업서비스", "産業サービス"),
    "Miscellaneous": ("기타", "その他"), "Non-Energy Minerals": ("소재·금속", "素材・金属"),
    "Process Industries": ("화학·공정", "化学・素材加工"), "Producer Manufacturing": ("기계·제조", "機械・製造"),
    "Retail Trade": ("소매", "小売"), "Technology Services": ("IT서비스·SW", "ITサービス・SW"),
    "Transportation": ("운송", "運輸"), "Utilities": ("유틸리티", "公益"),
}

INDUSTRY = {  # TradingView industry → (ko, ja)
    "Advertising/Marketing Services": ("광고·마케팅 서비스", "広告・マーケティング"),
    "Aerospace & Defense": ("항공우주·방산", "航空宇宙・防衛"),
    "Agricultural Commodities/Milling": ("농산물·제분", "農産物・製粉"),
    "Air Freight/Couriers": ("항공화물·특송", "航空貨物・宅配"),
    "Airlines": ("항공사", "航空"),
    "Alternative Power Generation": ("신재생 발전", "再生可能エネルギー発電"),
    "Aluminum": ("알루미늄", "アルミ"),
    "Apparel/Footwear": ("의류·신발 제조", "アパレル・靴"),
    "Apparel/Footwear Retail": ("의류·신발 소매", "アパレル・靴 小売"),
    "Auto Parts: OEM": ("자동차 부품(OEM)", "自動車部品(OEM)"),
    "Automotive Aftermarket": ("자동차 애프터마켓", "自動車アフターマーケット"),
    "Beverages: Alcoholic": ("주류", "酒類"),
    "Beverages: Non-Alcoholic": ("음료(비주류)", "清涼飲料"),
    "Biotechnology": ("바이오테크", "バイオテクノロジー"),
    "Broadcasting": ("방송", "放送"),
    "Building Products": ("건축자재", "建築資材"),
    "Cable/Satellite TV": ("케이블·위성방송", "ケーブル・衛星放送"),
    "Casinos/Gaming": ("카지노·게이밍", "カジノ・ゲーミング"),
    "Catalog/Specialty Distribution": ("카탈로그·전문 유통", "通販・専門流通"),
    "Chemicals: Agricultural": ("농업용 화학(비료·농약)", "農業化学(肥料・農薬)"),
    "Chemicals: Major Diversified": ("종합화학", "総合化学"),
    "Chemicals: Specialty": ("정밀·특수화학", "精密・特殊化学"),
    "Coal": ("석탄", "石炭"),
    "Commercial Printing/Forms": ("상업인쇄", "商業印刷"),
    "Computer Communications": ("네트워크 장비", "ネットワーク機器"),
    "Computer Peripherals": ("컴퓨터 주변기기", "コンピュータ周辺機器"),
    "Computer Processing Hardware": ("컴퓨터·서버 하드웨어", "コンピュータ・サーバー"),
    "Construction Materials": ("건설소재(시멘트 등)", "建設資材(セメント等)"),
    "Consumer Sundries": ("생활용품", "生活雑貨"),
    "Containers/Packaging": ("포장·용기", "包装・容器"),
    "Contract Drilling": ("시추 서비스", "掘削サービス"),
    "Data Processing Services": ("데이터 처리 서비스", "データ処理サービス"),
    "Department Stores": ("백화점", "百貨店"),
    "Discount Stores": ("할인점·대형마트", "ディスカウントストア"),
    "Drugstore Chains": ("드럭스토어", "ドラッグストア"),
    "Electric Utilities": ("전력", "電力"),
    "Electrical Products": ("전기제품·전기설비", "電気機器・電設"),
    "Electronic Components": ("전자부품", "電子部品"),
    "Electronic Equipment/Instruments": ("전자장비·계측기", "電子機器・計測器"),
    "Electronic Production Equipment": ("반도체·전자 생산장비", "半導体・電子製造装置"),
    "Electronics Distributors": ("전자부품 유통", "電子部品商社"),
    "Electronics/Appliance Stores": ("가전 유통", "家電量販"),
    "Electronics/Appliances": ("가전제품", "家電"),
    "Engineering & Construction": ("엔지니어링·건설", "エンジニアリング・建設"),
    "Environmental Services": ("환경·폐기물 처리", "環境・廃棄物処理"),
    "Finance/Rental/Leasing": ("여신·렌탈·리스", "ファイナンス・リース"),
    "Financial Conglomerates": ("종합금융지주", "金融コングロマリット"),
    "Financial Publishing/Services": ("금융정보 서비스", "金融情報サービス"),
    "Food Distributors": ("식품 유통", "食品卸"),
    "Food Retail": ("식품 소매·슈퍼", "食品小売・スーパー"),
    "Food: Major Diversified": ("종합식품", "総合食品"),
    "Food: Meat/Fish/Dairy": ("육류·수산·유제품", "食肉・水産・乳製品"),
    "Food: Specialty/Candy": ("제과·특수식품", "菓子・特殊食品"),
    "Forest Products": ("임산물·목재", "林産・木材"),
    "Gas Distributors": ("가스 공급", "ガス供給"),
    "General Government": ("공공기관", "政府機関"),
    "Home Furnishings": ("가구·홈퍼니싱", "家具・インテリア"),
    "Home Improvement Chains": ("홈센터", "ホームセンター"),
    "Homebuilding": ("주택건설", "住宅建設"),
    "Hospital/Nursing Management": ("병원·요양 운영", "病院・介護運営"),
    "Hotels/Resorts/Cruise lines": ("호텔·리조트·크루즈", "ホテル・リゾート・クルーズ"),
    "Household/Personal Care": ("생활용품·퍼스널케어", "日用品・パーソナルケア"),
    "Industrial Conglomerates": ("산업 복합기업", "産業コングロマリット"),
    "Industrial Machinery": ("산업기계", "産業機械"),
    "Industrial Specialties": ("산업용 특수제품", "産業用特殊製品"),
    "Information Technology Services": ("IT 서비스·SI", "ITサービス・SI"),
    "Insurance Brokers/Services": ("보험중개·서비스", "保険仲介・サービス"),
    "Integrated Oil": ("종합 석유", "総合石油"),
    "Internet Retail": ("인터넷 소매(EC)", "ネット通販(EC)"),
    "Internet Software/Services": ("인터넷 소프트웨어·서비스", "インターネットサービス"),
    "Investment Banks/Brokers": ("증권·투자은행", "証券・投資銀行"),
    "Investment Managers": ("자산운용", "資産運用"),
    "Investment Trusts/Mutual Funds": ("투자신탁·펀드", "投資信託"),
    "Life/Health Insurance": ("생명·건강보험", "生命・医療保険"),
    "Major Banks": ("대형은행", "大手銀行"),
    "Major Telecommunications": ("종합 통신", "総合通信"),
    "Managed Health Care": ("건강보험 관리", "マネージドケア"),
    "Marine Shipping": ("해운", "海運"),
    "Media Conglomerates": ("미디어 복합기업", "メディアコングロマリット"),
    "Medical Distributors": ("의료기기·의약품 유통", "医療品卸"),
    "Medical Specialties": ("의료기기·전문의료", "医療機器・専門医療"),
    "Medical/Nursing Services": ("의료·간병 서비스", "医療・介護サービス"),
    "Metal Fabrication": ("금속가공", "金属加工"),
    "Miscellaneous": ("기타", "その他"),
    "Miscellaneous Commercial Services": ("기타 상업서비스", "その他商業サービス"),
    "Miscellaneous Manufacturing": ("기타 제조", "その他製造"),
    "Motor Vehicles": ("완성차", "自動車(完成車)"),
    "Movies/Entertainment": ("영화·엔터테인먼트", "映画・エンタメ"),
    "Multi-Line Insurance": ("종합보험", "総合保険"),
    "Office Equipment/Supplies": ("사무기기·용품", "事務機器・用品"),
    "Oil & Gas Pipelines": ("석유·가스 파이프라인", "石油・ガスパイプライン"),
    "Oil & Gas Production": ("석유·가스 생산", "石油・ガス生産"),
    "Oil Refining/Marketing": ("정유·석유판매", "石油精製・販売"),
    "Oilfield Services/Equipment": ("유전 서비스·장비", "油田サービス・機器"),
    "Other Consumer Services": ("기타 소비자서비스", "その他消費者サービス"),
    "Other Consumer Specialties": ("기타 소비재", "その他消費財"),
    "Other Metals/Minerals": ("기타 금속·광물", "その他金属・鉱物"),
    "Other Transportation": ("기타 운송", "その他運輸"),
    "Packaged Software": ("패키지 소프트웨어", "パッケージソフト"),
    "Personnel Services": ("인재·인력 서비스", "人材サービス"),
    "Pharmaceuticals: Generic": ("제네릭 의약품", "ジェネリック医薬品"),
    "Pharmaceuticals: Major": ("대형 제약", "大手製薬"),
    "Pharmaceuticals: Other": ("기타 제약", "その他製薬"),
    "Precious Metals": ("귀금속", "貴金属"),
    "Property/Casualty Insurance": ("손해보험", "損害保険"),
    "Publishing: Books/Magazines": ("출판(도서·잡지)", "出版(書籍・雑誌)"),
    "Publishing: Newspapers": ("신문", "新聞"),
    "Pulp & Paper": ("펄프·제지", "パルプ・紙"),
    "Railroads": ("철도", "鉄道"),
    "Real Estate Development": ("부동산 개발", "不動産開発"),
    "Real Estate Investment Trusts": ("리츠(REIT)", "REIT"),
    "Recreational Products": ("레저용품", "レジャー用品"),
    "Regional Banks": ("지방은행", "地方銀行"),
    "Restaurants": ("외식·레스토랑", "外食"),
    "Savings Banks": ("저축은행", "貯蓄銀行"),
    "Semiconductors": ("반도체", "半導体"),
    "Services to the Health Industry": ("의료산업 지원서비스", "医療産業向けサービス"),
    "Specialty Insurance": ("특종보험", "特殊保険"),
    "Specialty Stores": ("전문점", "専門店"),
    "Specialty Telecommunications": ("특화 통신", "特化型通信"),
    "Steel": ("철강", "鉄鋼"),
    "Telecommunications Equipment": ("통신장비", "通信機器"),
    "Textiles": ("섬유", "繊維"),
    "Tobacco": ("담배", "たばこ"),
    "Tools & Hardware": ("공구·하드웨어", "工具・金物"),
    "Trucking": ("육상운송·트럭", "陸運・トラック"),
    "Trucks/Construction/Farm Machinery": ("트럭·건설·농기계", "トラック・建機・農機"),
    "Water Utilities": ("수도", "水道"),
    "Wholesale Distributors": ("종합 도매·상사", "総合卸・商社"),
    "Wireless Telecommunications": ("무선통신", "無線通信"),
}


# ─────────── 성과분석(백테스트) 페이지 문구 ───────────
BT_UI = {
    "ko": dict(
        title='시그널 <span>성과 분석</span>', page_title="시그널 성과 분석",
        back="← 스크리너로", gen="생성",
        lead="시그널에 걸린 종목이 이후 실제로 어떻게 움직였는지 (거래대금 하한 적용, 시장평균 대비)",
        days="일", obs="회 관측",
        h1="+1일", h5="+5일", h20="+20일",
        col_sig="시그널", col_n="표본", col_win="승률", col_avg="평균수익",
        col_med="중앙값", col_exc="시장대비", col_minmax="최고/최저",
        acc_title="데이터 축적 중입니다 (현재 {n}일)",
        acc_body=("매 영업일 종가판 실행마다 스냅샷이 자동으로 쌓입니다.<br>"
                  "· 스냅샷 2일차 → <b>+1일 수익률</b> 첫 집계 · 6일차 → +5일 · 21일차 → +20일<br>"
                  "한두 달 뒤에는 \"어떤 시그널이 실제로 먹혔는가\"를 표본 수백~수천 건으로 평가할 수 있습니다."),
        none="이 구간(+{h}일)은 아직 관측치가 없습니다 — 스냅샷 {need}일 이상 필요.",
        howto=("읽는 법: <b>시장대비</b>가 +면 그 시그널이 시장평균보다 잘 갔다는 뜻입니다. "
               "표본이 적을 때(수십 건 이하)는 우연일 수 있으니 표본 수를 함께 보세요."),
        foot=("승률 = 수익률 &gt; 0 비율 · 시장대비 = 같은 기간 유니버스 평균수익 차감(초과수익) · "
              "표본 = (시그널 발생 종목 × 관측일) 누적 · 스냅샷은 매 영업일 종가판에서 자동 축적 · "
              "과거 성과는 미래 수익을 보장하지 않으며 참고 자료입니다."),
        markets=dict(jp="🇯🇵 일본", kr="🇰🇷 한국", us="🇺🇸 미국"),
        other_lang="日本語",
    ),
    "ja": dict(
        title='シグナル <span>パフォーマンス分析</span>', page_title="シグナル・パフォーマンス分析",
        back="← スクリーナーへ", gen="生成",
        lead="シグナルが点灯した銘柄がその後どう動いたか（売買代金の下限を適用・市場平均との比較）",
        days="日", obs="回 観測",
        h1="+1日", h5="+5日", h20="+20日",
        col_sig="シグナル", col_n="サンプル", col_win="勝率", col_avg="平均リターン",
        col_med="中央値", col_exc="市場比", col_minmax="最高/最低",
        acc_title="データ蓄積中です（現在 {n}日）",
        acc_body=("営業日ごとの引け後実行でスナップショットが自動的に蓄積されます。<br>"
                  "・2日目 → <b>+1日リターン</b>の初集計 ・6日目 → +5日 ・21日目 → +20日<br>"
                  "1〜2ヶ月後には「どのシグナルが実際に機能したか」を数百〜数千件のサンプルで評価できます。"),
        none="この期間（+{h}日）はまだ観測値がありません — スナップショットが{need}日分必要です。",
        howto=("見方: <b>市場比</b>がプラスなら、そのシグナルが市場平均を上回ったという意味です。"
               "サンプルが少ない場合（数十件以下）は偶然の可能性があるため、サンプル数も併せて確認してください。"),
        foot=("勝率 = リターン &gt; 0 の比率 ・ 市場比 = 同期間のユニバース平均リターンを差し引いた超過リターン ・ "
              "サンプル =（シグナル点灯銘柄 × 観測日）の累計 ・ スナップショットは各営業日の引け後に自動蓄積 ・ "
              "過去の成績は将来の収益を保証するものではなく、参考資料です。"),
        markets=dict(jp="🇯🇵 日本", kr="🇰🇷 韓国", us="🇺🇸 米国"),
        other_lang="한국어",
    ),
}

SIGNAL_I18N = {
    "sig_spike": ("급증", "出来高急増"), "sig_x5": ("5MA돌파", "5MA突破"),
    "sig_x20": ("20MA돌파", "20MA突破"), "sig_high": ("신고가권", "高値圏"),
    "sig_gap": ("갭업", "ギャップアップ"), "sig_oversold": ("과매도반등", "売られすぎ反発"),
    "sig_gc": ("GC직후", "GC直後"), "sig_reclaim": ("200탈환", "200MA回復"),
    "sig_trend": ("정배열", "パーフェクトオーダー"), "sig_macd": ("MACD골든", "MACDゴールデン"),
    "sig_value": ("저평가", "割安"), "sig_div": ("고배당", "高配当"), "sig_qual": ("우량", "優良"),
    "sig_growth": ("고성장", "高成長"), "sig_accel": ("이익가속", "利益加速"),
    "sig_garp": ("저평가성장", "割安成長"), "sig_inflow": ("지속유입", "継続流入"), "grp_growth": ("성장(아무거나)", "成長(いずれか)"),
    "sig_squeeze": ("숏스퀴즈", "踏み上げ"), "sig_churn": ("손바뀜", "手替わり"),
    "sig_accum": ("바닥매집", "底値買い集め"), "sig_distrib": ("상투분산", "天井分散"), "sig_tt": ("트렌드템플릿", "トレンドテンプレート"), "sig_vcp": ("VCP수축", "VCP収縮"), "grp_supply": ("수급(아무거나)", "需給(いずれか)"),
    "grp_short": ("단기(아무거나)", "短期(いずれか)"), "grp_long": ("중장기(아무거나)", "中長期(いずれか)"),
    "grp_fund": ("펀더(아무거나)", "財務(いずれか)"), "grp_multi": ("시그널 2개 이상", "シグナル2つ以上"),
}


# ─────────── 거래대금 순위 추이 페이지 ───────────
RANK_UI = {
    "ko": dict(
        title='시장 <span>순위 추이</span>', page_title="시장 순위 추이",
        back="← 스크리너로", gen="생성", other_lang="日本語",
        lead="매 영업일 상위 100위의 순위 변화 (위쪽이 상위) · 거래대금=자금 쏠림 / 시가총액=덩치 판도",
        days="일", rank_unit="위", scroll_hint="← 그래프를 좌우로 밀어 보세요",
        col_rank="순위", col_code="코드", col_name="종목명",
        col_delta="전일대비", col_value="거래대금", col_mcap="시가총액",
        col_chg="증감%", col_best="최고순위",
        m_value="💰 거래대금", m_mcap="🏛 시가총액",
        new_in="신규",
        markets=dict(jp="🇯🇵 일본", kr="🇰🇷 한국", us="🇺🇸 미국"),
        acc_title="데이터 축적 중입니다 (현재 {n}일)",
        acc_body=("매 영업일 종가판 실행마다 순위 스냅샷이 자동으로 쌓입니다.<br>"
                  "2일차부터 선이 그려지고, 2~4주가 지나면 자금이 어느 종목·업종으로 "
                  "옮겨다니는지 흐름이 보입니다."),
        howto=("선이나 표의 행을 클릭하면 그 종목만 강조됩니다. "
               "선이 <b>위로 올라가면 순위 상승</b>(자금 유입), 아래로 내려가면 관심 이탈입니다. "
               "새로 100위 안에 진입한 종목은 선이 중간부터 시작합니다."),
        foot=("거래대금 상위 100위를 매 영업일 종가 기준으로 집계 · 순위는 1위가 위쪽 · "
              "최근 60영업일까지 표시 · 최신일 상위 20종목만 색선으로 강조 · "
              "휴장일 스냅샷은 자동 제외됩니다."),
    ),
    "ja": dict(
        title='市場 <span>ランキング推移</span>', page_title="市場ランキング推移",
        back="← スクリーナーへ", gen="生成", other_lang="한국어",
        lead="各営業日の上位100位の順位変化（上が上位）・売買代金=資金の集中 / 時価総額=規模の勢力図",
        days="日", rank_unit="位", scroll_hint="← グラフを左右にスワイプできます",
        col_rank="順位", col_code="コード", col_name="銘柄名",
        col_delta="前日比", col_value="売買代金", col_mcap="時価総額",
        col_chg="増減%", col_best="最高順位",
        m_value="💰 売買代金", m_mcap="🏛 時価総額",
        new_in="新規",
        markets=dict(jp="🇯🇵 日本", kr="🇰🇷 韓国", us="🇺🇸 米国"),
        acc_title="データ蓄積中です（現在 {n}日）",
        acc_body=("営業日ごとの引け後実行で順位スナップショットが自動的に蓄積されます。<br>"
                  "2日目から線が描かれ、2〜4週間経つと資金がどの銘柄・業種へ移動しているかが見えてきます。"),
        howto=("線または表の行をクリックすると、その銘柄だけが強調されます。"
               "線が<b>上に向かえば順位上昇</b>（資金流入）、下に向かえば関心の離脱です。"
               "新たに100位内に入った銘柄は途中から線が始まります。"),
        foot=("売買代金上位100位を各営業日の引け値基準で集計 ・ 順位は1位が上 ・ "
              "直近60営業日まで表示 ・ 最新日の上位20銘柄のみ色線で強調 ・ "
              "休場日のスナップショットは自動的に除外されます。"),
    ),
}


# ─────────── 셋업 레이더 (radar.py) ───────────
RADAR_UI = {
    "ko": dict(
        title='셋업 <span>레이더</span>', page_title="셋업 레이더", back="← 스크리너로", gen="생성", other_lang="日本語",
        lead="시장 → 업종 → 종목 순서로 좁혀 보는 화면 · 종가 기준",
        markets=dict(jp="🇯🇵 일본", kr="🇰🇷 한국", us="🇺🇸 미국"),
        acc="데이터 축적 중입니다 (현재 {n}일, 42일부터 표시).",
        h_title="1. 시장 체력", h_sub="큰손이 파는 날(분산일)이 쌓이는지, 지수가 50일선 위인지, 많은 종목이 함께 오르는지 봅니다. 신규 매수 비중을 정하는 용도입니다.",
        levels=["정상", "주의", "경계", "위험"],
        why=dict(dd="분산일 5일 이상", below="지수가 50일선 아래", breadth="200일선 위 종목이 적음"), why_none=["분산일이 적고 지수는 50일선 위", "분산일이 쌓이기 시작"], f_a200="200일선 위 종목",
        dd="분산일", f_dd="최근 25일 분산일", f_gap="지수와 50일선 차이", f_a50="50일선 위 종목", avg="평소", ago="10일 전",
        h_chart="합성지수와 분산일", h_legend="흰 선 = 전 종목 시총가중 합성지수(시작일 100), 점선 = 50일선, 노란 점 = 유효한 분산일, 빈 점 = 소멸한 분산일",
        r_title="2. 업종 로테이션", r_sub="오른쪽일수록 시장보다 강하고, 위쪽일수록 강해지는 중입니다. 점이나 표의 업종을 누르면 최근 4주의 이동 경로가 나오고, 아래 종목도 그 업종만 남습니다.",
        quads=["주도", "약화", "부진", "개선"], ax_x="시장 대비 강함(%)", ax_y="5일간 변화(%p)",
        c_sec="업종", c_quad="국면", c_w="1주", c_m="1개월", c_top="RS 상위 종목",
        r_verdict="이 시장의 기록에서 이후 20일 성과가 가장 좋았던 국면은 {q}입니다(업종 평균 대비 {x}, 평균을 이긴 비율 {w}%). 기록이 넉 달뿐이라 참고만 하세요.",
        p_sec="국면별 이후 성과", d5="5일 뒤", d10="10일 뒤", d20="20일 뒤",
        v_title="3. 변동성 수축(VCP) 종목", v_sub="상승 추세(RS 70 이상) 종목 중 눌림 폭이 차례로 줄어든 종목입니다. 피벗은 마지막 눌림의 고점(돌파 기준가), 손절은 그 눌림의 저점입니다. 차트의 노란 점선이 피벗, 파란 점선이 손절입니다.",
        v_none="⚠ <b>이 시장의 기록에서는 우위가 확인되지 않았습니다.</b> 피벗 돌파 뒤 20일 성과가 시장 대비 {x}, 시장을 이긴 비율 {w}%({n}건)로, 상승 추세 종목 전체({r})보다 낫지 않습니다. 매수 신호가 아니라 진입가와 손절가를 정하는 참고선으로 쓰세요.",
        v_good="이 시장의 기록에서는 피벗 돌파 뒤 20일 성과가 시장 대비 {x}, 시장을 이긴 비율 {w}%({n}건)입니다. 기록 기간이 짧아 <b>아직 확정된 우위는 아닙니다.</b>",
        v_few="피벗 돌파 기록이 {n}건뿐이라 <b>성과를 판단할 수 없습니다</b>(시장 대비 {x}, 시장을 이긴 비율 {w}%). 진입가와 손절가를 정하는 참고선으로만 쓰세요.",
        p_vcp="규칙별 이후 성과(시장 대비)", g_break="피벗 돌파", g_breakv="피벗 돌파 + 거래량 1.4배", g_setup="돌파 대기 상태", g_trend="비교: 상승 추세 전체",
        t_all="전체", t_wait="대기", t_brk="돌파", today="오늘", dago="{n}일 전", vol="거래량 ", days="일", cases="건",
        c_st="상태", c_code="코드", c_name="종목명", c_rs="RS", c_px="종가", c_pv="피벗", c_gap="피벗까지", c_sl="손절", c_risk="손실폭",
        c_seq="수축", c_base="기간", c_dry="거래량", c_chart="40일 차트", v_empty="조건에 맞는 종목이 없습니다.",
        foot=("성과표는 같은 규칙을 과거 날짜마다 그날까지의 데이터로만 적용한 실측입니다. 각 칸은 초과수익, 이긴 비율, 표본 수 순서입니다. "
              "기록이 2026년 8월 이후 넉 달 정도이고 관측 기간이 서로 겹쳐, 표본 수만큼 믿을 수 있는 숫자는 아닙니다. "
              "수수료와 슬리피지는 빼지 않았습니다. 거래량 = 최근 7일 평균 ÷ 50일 평균(낮을수록 매물이 마름), 손실폭 = 피벗(돌파했으면 종가)에서 손절까지. "
              "대상은 20일 평균 거래대금 1억엔·10억원·500만 달러 이상입니다. 미국은 일본 시각 저장일로 표시해 현지 거래일의 다음 날로 나옵니다. 투자 판단의 참고 자료입니다."),
    ),
    "ja": dict(
        title='セットアップ<span>レーダー</span>', page_title="セットアップレーダー", back="← スクリーナーへ", gen="生成", other_lang="한국어",
        lead="市場 → 業種 → 銘柄の順に絞り込む画面 ・ 終値基準",
        markets=dict(jp="🇯🇵 日本", kr="🇰🇷 韓国", us="🇺🇸 米国"),
        acc="データ蓄積中です（現在{n}日、42日から表示）。",
        h_title="1. 市場の体力", h_sub="大口が売る日（分散日）が積み上がっているか、指数が50日線の上か、多くの銘柄が一緒に上がっているかを見ます。新規買いの比率を決めるための情報です。",
        levels=["正常", "注意", "警戒", "危険"],
        why=dict(dd="分散日5日以上", below="指数が50日線の下", breadth="200日線上の銘柄が少ない"), why_none=["分散日が少なく指数は50日線の上", "分散日が積み上がり始めた"], f_a200="200日線上の銘柄",
        dd="分散日", f_dd="直近25日の分散日", f_gap="指数と50日線の差", f_a50="50日線上の銘柄", avg="平常", ago="10日前",
        h_chart="合成指数と分散日", h_legend="白線 = 全銘柄の時価総額加重合成指数（開始日100）、点線 = 50日線、黄点 = 有効な分散日、白抜き = 消滅した分散日",
        r_title="2. 業種ローテーション", r_sub="右ほど市場より強く、上ほど強まっています。点か表の業種を押すと直近4週間の軌跡が表示され、下の銘柄もその業種だけになります。",
        quads=["主導", "弱化", "低迷", "改善"], ax_x="市場比の強さ(%)", ax_y="5日間の変化(%p)",
        c_sec="業種", c_quad="局面", c_w="1週", c_m="1ヶ月", c_top="RS上位銘柄",
        r_verdict="この市場の記録で、その後20日の成績が最も良かった局面は{q}です（業種平均比 {x}、平均に勝った割合 {w}%）。記録が約4ヶ月のため参考程度にしてください。",
        p_sec="局面別のその後", d5="5日後", d10="10日後", d20="20日後",
        v_title="3. ボラティリティ収縮（VCP）銘柄", v_sub="上昇トレンド（RS70以上）の銘柄のうち、押し幅が順に小さくなった銘柄です。ピボットは最後の押しの高値（ブレイク基準）、損切りはその押しの安値です。チャートの黄点線がピボット、青点線が損切りです。",
        v_none="⚠ <b>この市場の記録では優位性を確認できませんでした。</b>ピボット突破後20日の成績は市場比 {x}、市場に勝った割合 {w}%（{n}件）で、上昇トレンド銘柄全体（{r}）を上回っていません。買いシグナルではなく、エントリーと損切りの目安として使ってください。",
        v_good="この市場の記録では、ピボット突破後20日の成績は市場比 {x}、市場に勝った割合 {w}%（{n}件）です。記録期間が短く、<b>まだ確定した優位性ではありません。</b>",
        v_few="ピボット突破の記録が{n}件しかなく、<b>成績を判断できません</b>（市場比 {x}、市場に勝った割合 {w}%）。エントリーと損切りの目安としてのみ使ってください。",
        p_vcp="ルール別のその後（市場比）", g_break="ピボット突破", g_breakv="ピボット突破 + 出来高1.4倍", g_setup="突破待ちの状態", g_trend="比較: 上昇トレンド全体",
        t_all="すべて", t_wait="待機", t_brk="突破", today="本日", dago="{n}日前", vol="出来高", days="日", cases="件",
        c_st="状態", c_code="コード", c_name="銘柄名", c_rs="RS", c_px="終値", c_pv="ピボット", c_gap="ピボットまで", c_sl="損切り", c_risk="損失幅",
        c_seq="収縮", c_base="期間", c_dry="出来高", c_chart="40日チャート", v_empty="条件に合う銘柄がありません。",
        foot=("成績表は、同じルールを過去の各日にその日までのデータだけで適用した実測値です。各欄は超過リターン、勝った割合、サンプル数の順です。"
              "記録は2026年8月以降の約4ヶ月で観測期間が互いに重なるため、サンプル数どおりに信頼できる数字ではありません。"
              "手数料とスリッページは差し引いていません。出来高 = 直近7日平均 ÷ 50日平均（低いほど売り物が枯れた状態）、損失幅 = ピボット（突破済みなら終値）から損切りまで。"
              "対象は20日平均売買代金1億円・10億ウォン・500万ドル以上です。米国は日本時間の保存日で表示するため、現地取引日の翌日になります。投資判断の参考資料です。"),
    ),
}


# ─────────── 컬럼·시그널 도움말 (물음표 아이콘) ───────────
# key: 컬럼/시그널 식별자 → (한국어, 일본어)
HELP = {
    # 컬럼
    "c_vcp": ("VCP 피벗(마지막 눌림의 고점)까지 남은 폭. +2.0이면 2% 더 오르면 돌파, 마이너스면 이미 돌파한 상태. 피벗과 손절 가격은 칸에 커서를 올리거나 상세에서 볼 수 있습니다.",
              "VCPピボット(最後の押しの高値)までの距離。+2.0ならあと2%上昇で突破、マイナスは突破済み。ピボットと損切り価格はセルにカーソルを合わせるか詳細で確認できます。"),
    "c_chg": ("전일 종가 대비 등락률.", "前日終値比の騰落率。"),
    "c_gap": ("오늘 시가가 어제 종가에서 벌어진 폭. 밤사이 재료를 반영합니다. +3% 이상이면 갭업 시그널.",
              "本日始値と前日終値の差。夜間の材料を反映します。+3%以上でギャップアップ。"),
    "c_ext": ("현재가가 200일선에서 떨어진 정도. 0% 근처는 추세 전환 지점, +100%는 과열 신호.",
              "現在値と200日線の乖離。0%付近は転換点、+100%は過熱シグナル。"),
    "rvol": ("오늘 거래량 ÷ 10일 평균. 2.5배 이상이면 급증. 장중에는 하루치가 덜 차서 낮게 나옵니다.",
             "本日出来高÷10日平均。2.5倍以上で急増。場中は1日分が未完のため低めに出ます。"),
    "c_rs": ("RS 등급 = 수익률 '반 등수'. 99가 1등, 1이 꼴찌. RS 84면 최근 3~12개월 주가 상승률이 시장 종목의 84%보다 높다(상위 16%)는 뜻. "
             "80↑ 주도 · 60↑ 강 · 40↑ 보통 · 그 아래 약. 오닐은 80↑만 매수, 미너비니 트렌드 템플릿은 70↑ 요구. 30↓는 시장이 올라도 처지는 종목 — 돌파 매매에 부적합. "
             "계산: 3개월(2배 가중)·6개월·12개월 수익률 가중 평균의 시장 내 백분위(IBD 방식).",
             "RS = リターンの'クラス順位'。99が1位、1が最下位。RS84なら直近3〜12ヶ月の上昇率が市場銘柄の84%より高い(上位16%)という意味。"
             "80↑主導 · 60↑強 · 40↑普通 · 以下は弱。オニールは80↑のみ買い、ミネルヴィニのテンプレートは70↑を要求。30↓は相場が上げても出遅れる銘柄 — ブレイクアウト売買に不向き。"
             "計算: 3ヶ月(2倍加重)・6ヶ月・12ヶ月リターン加重平均の市場内百分位(IBD方式)。"),
    "c_rsi": ("0~100. 30 이하는 과매도, 70 이상은 과매수로 봅니다.",
              "0〜100。30以下は売られすぎ、70以上は買われすぎ。"),
    "c_pos52": ("52주 최저가를 0%, 최고가를 100%로 놓았을 때 현재 위치. 30%면 밴드 하단에 가깝습니다.",
                "52週安値を0%、高値を100%とした現在位置。30%なら下限寄り。"),
    "c_macd": ("MACD선 − 시그널선. 양수로 바뀌는 순간이 상승 전환 신호로 쓰입니다.",
               "MACD線−シグナル線。プラス転換が上昇シグナルとされます。"),
    "c_per": ("주가 ÷ 주당순이익. 낮을수록 이익 대비 저평가. 적자면 표시되지 않습니다.",
              "株価÷1株利益。低いほど利益比で割安。赤字企業は表示されません。"),
    "c_peg": ("PER ÷ 이익성장률. 1 이하면 성장 대비 싸다고 봅니다. 성장이 없으면 값이 없습니다.",
              "PER÷利益成長率。1以下なら成長比で割安。成長がないと値が出ません。"),
    "c_pbr": ("주가 ÷ 주당순자산. 1 미만은 장부가보다 싸게 거래된다는 뜻.",
              "株価÷1株純資産。1未満は簿価割れ。"),
    "c_roe": ("자기자본 대비 이익률. 15% 이상이면 우량으로 분류합니다.",
              "自己資本利益率。15%以上を優良と分類。"),
    "c_roic": ("투입자본 대비 이익률. ROE보다 부채 착시가 적어 실질 수익성을 봅니다.",
               "投下資本利益率。ROEより負債の影響が少なく実質収益性を示します。"),
    "c_psr": ("시가총액 ÷ 매출. 적자로 PER을 못 쓸 때 성장주 평가에 씁니다.",
              "時価総額÷売上。赤字でPERが使えない成長株の評価に。"),
    "c_eq": ("(총자산−총부채) ÷ 총자산. 높을수록 재무가 안정적입니다. 은행·보험은 낮게 나옵니다.",
             "(総資産−総負債)÷総資産。高いほど財務安定。銀行・保険は低く出ます。"),
    "c_de": ("부채 ÷ 자기자본. 낮을수록 빚 부담이 적습니다.",
             "負債÷自己資本。低いほど借入負担が小さい。"),
    "c_cagr": ("최근 5년간 매출이 연평균 몇 % 성장했는지. 장기 추세를 봅니다.",
               "直近5年の売上の年平均成長率。長期トレンドを見ます。"),
    "c_revq": ("최근 분기 매출을 작년 같은 분기와 비교한 증감률.",
               "直近四半期の売上を前年同期と比較した増減率。"),
    "c_inflow": ("최근 5일 매매대금 ÷ 60일 평균. 1.3 이상이면 평소보다 자금이 몰리는 중. "
                 "데이터가 20일 이상 쌓여야 표시됩니다.",
                 "直近5日の売買代金÷60日平均。1.3以上で資金流入。データ20日以上で表示。"),
    "c_vwap": ("종가 − 당일 거래대금가중평균가(VWAP). 양수면 평균 매수단가보다 높게 마감 → 적극 매수 우위. "
               "장중에는 갱신 시점 기준.",
               "終値−当日VWAP。プラスなら平均約定価格より高く引け→積極的な買い優勢。場中は更新時点基準。"),
    "c_fturn": ("당일 거래량 ÷ 유동주식수. 상호보유가 많은 일본에서는 전체 주식 대비보다 실제 손바뀜을 정확히 보여줍니다. "
                "50%↑면 세력 손바뀜 급등 의심.",
                "当日出来高÷浮動株数。持ち合いが多い日本では実際の手替わりをより正確に示します。50%↑は大口の手替わり急増。"),
    "c_fpct": ("발행주식 중 실제 시장 유통 비율. 낮을수록(20~30% 미만) 품절주 성격 — 작은 수급에도 크게 움직입니다.",
               "発行株式のうち実際に流通する比率。低いほど(20〜30%未満)品薄株の性格で、小さな需給でも大きく動きます。"),
    "c_gy": ("품대료·역일보(逆日歩): 대차거래에서 빌릴 주식이 부족할 때 숏 보유자가 매일 내는 비용(엔/주). "
             "발생 자체가 '숏이 몰려 주식이 귀한 상태' = 숏스퀴즈 압력의 실측치. 다만 우대·배당 권리일 직전엔 크로스 거래로 흔히 발생.",
             "品貸料・逆日歩: 貸借取引で株不足の際にショート保有者が毎日払うコスト(円/株)。発生自体が'ショートが集中し株が品薄'=踏み上げ圧力の実測値。ただし優待・配当権利日直前はクロス取引で頻発。"),
    "c_gypct": ("역일보를 연율로 환산한 숏 보유 비용(% of 주가). 20%↑면 숏을 오래 들고 있기 어려운 수준 — 커버링 압력.",
                "逆日歩を年率換算したショート保有コスト(%対株価)。20%↑はショートを長く持ちにくい水準 — カバー圧力。"),
    "c_svpct": ("당일 거래량 중 공매도가 차지한 비중 (FINRA 일별 공시). 40~60%도 흔하며 "
                "시장조성자 헤지가 상당수 포함되므로, 절대 수준보다 '평소 대비 급변'을 봐야 합니다.",
                "当日出来高に占める空売りの比率(FINRA日次)。40〜60%も一般的で、マーケットメイカーの"
                "ヘッジを多く含むため、水準より'平時比の急変'を見るべきです。"),
    "c_svchg": ("공매도 비중의 전일 대비 증감(%p). +10%p 이상 급증은 특정 세력의 숏 진입 가능성.",
                "空売り比率の前日比増減(%p)。+10%p以上の急増は特定筋のショート参入の可能性。"),
    "c_si": ("Short Interest 잔고(백만주). FINRA가 한 달에 두 번 공시하고 결제일에서 약 2주 뒤에 나와, 최대 한 달 전 상태일 수 있습니다. 전 종목 수집.",
             "ショート残高(百万株)。FINRAが月2回開示し、決済日から約2週間後に公表されるため、最大で約1ヶ月前の状態。全銘柄を収集。"),
    "c_dtc": ("Days to Cover = 숏 잔고 ÷ 일평균 거래량. 숏 전량 청산에 며칠 걸리는지. "
              "5일 이상이면 숏스퀴즈 시 상승 폭이 커질 수 있습니다.",
              "Days to Cover=ショート残高÷平均出来高。全量buy backに何日かかるか。"
              "5日以上なら踏み上げ時の上昇幅が大きくなり得ます。"),
    "c_frgn_d": ("외국인 연속 순매수 일수. 양수면 연속 매수, 음수면 연속 매도. "
                 "한국 시장에서 외국인의 연속 매수는 추세 지속력이 강한 편입니다.",
                 "外国人の連続純買い日数。プラスは連続買い、マイナスは連続売り。"),
    "c_frgn5": ("최근 5영업일 외국인 순매수 합계(천주). 하루 반짝이 아닌 누적 방향을 봅니다.",
                "直近5営業日の外国人純買い合計(千株)。"),
    "c_frgn_r": ("외국인 보유 지분율. 상승 추세면 지속 매집, 외국인 한도 근처 종목은 수급이 타이트합니다.",
                 "外国人保有比率。上昇基調なら継続的な買い集め。"),
    "c_inst_d": ("기관 연속 순매수 일수. 외국인과 방향이 같으면 신뢰도가 높아집니다.",
                 "機関の連続純買い日数。外国人と同方向なら信頼度が上がります。"),
    "c_inst5": ("최근 5영업일 기관 순매수 합계(천주).", "直近5営業日の機関純買い合計(千株)。"),
    "c_indi5": ("최근 5영업일 개인 순매수 합계(천주). 개인만 사고 외국인·기관이 파는 구간은 주의.",
                "直近5営業日の個人純買い合計(千株)。個人だけが買う局面は注意。"),
    "c_mratio": ("신용매수잔고 ÷ 신용매도잔고 (JPX 일별, 전 영업일 신청분 기준). 1 미만이면 공매도가 더 많아 숏스퀴즈 가능성. "
                 "단, 주주우대 크로스 종목(외식·소매)은 우대 목적 매도잔고라 약세 신호가 아님.",
                 "信用買残÷信用売残(JPX日次、前営業日申込分基準)。1未満は売り残が多く踏み上げの可能性。"
                 "ただし優待クロス銘柄(外食・小売)は優待目的の売残なので弱気ではない。"),
    "c_mdays": ("신용매수잔고 ÷ 10일 평균 거래량. 물린 물량을 소화하는 데 며칠 걸리는지. 10일↑면 반등마다 매물(戻り売り) 부담.",
                "信用買残÷10日平均出来高。含み損玉の消化に何日かかるか。10日↑は戻り売り圧力が重い。"),
    "c_mbuychg": ("신용매수잔고 전일 대비 증감(주). 급증하면 개인 추격매수 과열, 급감하면 손절·투매.",
                  "信用買残の前日比増減(株)。急増は個人の追随買い過熱、急減は損切り・投げ。"),
    "c_spct": ("JPX 공개 기준(발행주식 0.5%↑)을 넘긴 포지션만 합산한 값. 시장 전체 공매도 잔고가 아니며 "
               "0.5% 미만은 포함되지 않습니다. 비어 있으면 공개 대상 기관이 없다는 뜻.",
               "JPX公開基準(0.5%↑)を超えたポジションのみの合計。市場全体の空売り残高ではなく、0.5%未満は含みません。"),
    "c_schg": ("기관 공매도 잔고 비율의 직전 대비 증감(%p). 마이너스면 숏커버링 진행 중.",
               "機関空売り残高比率の直前比増減(%p)。マイナスはショートカバー進行中。"),
    "c_score": ("이 종목에 켜진 시그널 개수의 합. 여러 신호가 겹친 종목을 찾는 용도이며, "
                "점수가 높다고 좋은 종목이라는 뜻은 아닙니다.",
                "点灯したシグナル数の合計。複数シグナルが重なる銘柄を探す用途で、高得点=優良ではありません。"),
    "turn": ("당일 거래된 금액. 이 값이 작으면 사고팔기 어려우니 하한 필터를 쓰세요.",
             "当日の売買代金。小さいと売買しにくいため下限フィルタを推奨。"),
    "mcap": ("발행주식 × 주가. 회사의 시장 평가 규모입니다.",
             "発行済株式×株価。会社の市場規模。"),
    "biz": ("클릭하면 회사 소개 전문이 아래로 펼쳐집니다.",
            "クリックすると会社概要の全文が下に開きます。"),
}

HELP_SIG = {
    "s_spike": ("거래량이 10일 평균의 2.5배 이상. 뭔가 일어나고 있다는 신호.",
                "出来高が10日平均の2.5倍以上。何かが起きている合図。"),
    "s_x5": ("당일 5일선을 아래에서 위로 통과. 단기 반등 시작점.",
             "本日5日線を下から上抜け。短期反発の起点。"),
    "s_x20": ("당일 20일선 상향 통과. 5일선보다 무게 있는 전환 신호.",
              "本日20日線を上抜け。5日線より重みのある転換。"),
    "s_high": ("52주 최고가의 98% 이상. 신고가 경신 직전 구간.",
               "52週高値の98%以上。高値更新の直前圏。"),
    "s_gap": ("시가가 전일 종가보다 3% 이상 높게 시작. 밤사이 재료 발생.",
              "始値が前日終値より3%以上高い。夜間に材料発生。"),
    "s_oversold": ("RSI 32 이하에서 반등 시작. 과매도 구간의 되돌림.",
                   "RSI32以下から反発。売られすぎからの戻り。"),
    "s_gc": ("20일선이 200일선을 갓 넘어섬(골든크로스). 장기 추세 전환 신호.",
             "20日線が200日線を上抜けた直後(ゴールデンクロス)。"),
    "s_reclaim": ("200일선을 회복한 직후. 장기 하락 추세에서 벗어나는 지점.",
                  "200日線を回復した直後。長期下降からの脱出点。"),
    "s_trend": ("주가 > 5일선 > 20일선 > 200일선. 상승 추세가 정렬된 상태(과열 제외).",
                "株価>5日>20日>200日。上昇トレンドが揃った状態。"),
    "s_macd": ("MACD가 시그널선을 갓 상향 돌파. 모멘텀 전환.",
               "MACDがシグナル線を上抜けた直後。モメンタム転換。"),
    "s_value": ("PER 10 이하이면서 PBR 1 이하. 이익·자산 양쪽에서 싼 상태.",
                "PER10以下かつPBR1以下。利益・資産の両面で割安。"),
    "s_dividend": ("배당수익률 4% 이상. 배당성향도 함께 확인하세요.",
                   "配当利回り4%以上。配当性向も併せて確認を。"),
    "s_qual": ("ROE 15% 이상 & 자기자본비율 50% 이상. 잘 벌면서 빚이 적은 회사.",
               "ROE15%以上かつ自己資本比率50%以上。稼ぐ力があり借金が少ない。"),
    "s_growth": ("분기 매출 20%↑ & 5년 연평균 10%↑. 단기·장기 모두 성장 중.",
                 "四半期売上20%↑かつ5年平均10%↑。短期・長期とも成長。"),
    "s_accel": ("EPS 성장이 매출 성장의 1.5배 이상. 이익률이 개선되는 국면.",
                "EPS成長が売上成長の1.5倍以上。利益率が改善する局面。"),
    "s_garp": ("PSR 2 이하 & 매출 10%↑ & 영업이익률 5%↑. 성장하면서도 비싸지 않은 상태.",
               "PSR2以下かつ売上10%↑かつ営業利益率5%↑。成長かつ割高でない。"),
    "s_squeeze": ("대차배율 0.8 이하 & 종가>20일선 & (신용매도잔고가 10일 거래량의 3배↑ 또는 역일보 발생). 공매도가 몰린 상태에서 "
                  "주가가 오르면 숏커버 급등이 나올 수 있습니다. ⚠ 외식·소매 종목은 주주우대 크로스일 가능성이 높으니 제외하고 보세요.",
                  "貸借倍率0.8以下かつ信用売残が10日出来高の3倍↑かつ終値>20日線。⚠ 外食・小売は優待つなぎ売りの可能性大。"),
    "s_churn": ("유동주식 회전율 30%↑이면서 상승 마감. 실제 유통 물량의 3분의 1이 하루에 손바뀜한 것 — 세력 진입 신호.",
                "浮動株回転率30%↑かつ上昇引け。流通株の1/3が1日で手替わり、大口参入のサイン。"),
    "s_accum": ("52주 위치 25% 이하(바닥권)인데 큰손이 사는 중. 한국: 외인 3일↑ 연속 순매수 & 기관도 5일 순매수 / 일본: 공개 숏포지션 감소+상승 / 미국: 공매도비중 10%p↑ 급감+상승.",
                "52週位置25%以下(底値圏)で大口が買い集め中。韓国:外国人3日↑連続買いかつ機関も5日純買い/日本:公開ショート減少+上昇/米国:空売り比率10%p↑急減+上昇。"),
    "s_distrib": ("52주 위치 90%↑(천장권)인데 개인만 사고 외인·기관은 2일↑ 연속 순매도. 큰손이 개인에게 넘기는 분산 국면. (한국 데이터)",
                  "52週位置90%↑で個人だけ買い、外国人・機関は2日↑連続売り。大口が個人に渡す分散局面。(韓国データ)"),
    "s_tt": ("미너비니 트렌드 템플릿 8조건: 종가>150MA>200MA · 50MA>150MA · 종가>50MA · 200MA 1개월 상승 중 · 52주 저가 대비 +30%↑ · 52주 고가의 -25% 이내 · RS 70↑. "
             "미국 투자 챔피언 마크 미너비니가 매수 후보의 1차 필터로 쓰는 '2단계 상승 추세' 판정. 통과 종목만 돌파·눌림목 진입 대상.",
             "ミネルヴィニのトレンドテンプレート8条件: 終値>150MA>200MA · 50MA>150MA · 終値>50MA · 200MAが1ヶ月上昇中 · 52週安値比+30%↑ · 52週高値の-25%以内 · RS70↑。"
             "全米投資チャンピオンが買い候補の一次フィルターに使う'ステージ2上昇トレンド'判定。通過銘柄のみブレイクアウト・押し目の対象。"),
    "s_vcp": ("상승 추세(RS 70↑)에서 눌림 폭이 차례로 줄어든 종목(변동성 수축). 현재가가 손절선 위이고 피벗 +5% 이내일 때 켜집니다. "
              "⚠ 최근 넉 달 실측에서는 시장보다 낫다는 근거가 없어 점수에 넣지 않습니다. 진입가(피벗)와 손절가를 정하는 참고선으로 쓰세요. 성적은 셋업 레이더에 있습니다.",
              "上昇トレンド(RS70↑)で押し幅が順に小さくなった銘柄(ボラティリティ収縮)。現在値が損切り線の上、かつピボット+5%以内で点灯。"
              "⚠ 直近4ヶ月の実測では市場を上回る根拠がなく、スコアには含めていません。エントリー(ピボット)と損切りの目安として使ってください。成績はセットアップレーダーに掲載。"),
    "s_inflow": ("유입배 1.3 이상이 3일 연속. 하루 반짝이 아니라 자금이 계속 들어오는 중.",
                 "流入倍1.3以上が3日連続。一時的でなく資金が継続流入。"),
}


# ─────────── BTC 실시간 배너 (BTC-DESK 연동) ───────────
# 같은 오리진(ocw-1027.github.io)이라 CORS 불필요.
# 초기값은 btc.json, 이후 OKX WebSocket으로 초 단위 갱신.
BTC_URL = "https://ocw-1027.github.io/BTC-DESK/"
BTC_LABEL = {"ko": "₿ BTC 데스크", "ja": "₿ BTCデスク"}


def btc_link(lang, cls="btc"):
    """상단바에 넣을 앵커 태그."""
    # 메인 화면 모바일 메뉴에서는 .bl(글자)을 숨기고 "₿ $가격"만 보인다. 서브페이지는 .bl 규칙이 없어 그대로.
    sym, txt = BTC_LABEL[lang].split(" ", 1)
    return (f'<a href="{BTC_URL}" target="_blank" rel="noopener" class="{cls}">'
            f'{sym} <span class="bl">{txt} </span><b id="btcNav">—</b></a>')


BTC_CSS = """
a.btc{color:var(--amber);border-color:rgba(255,178,36,.45);background:var(--surface2)}
a.langbtn.btc{margin-left:0}   /* 서브페이지: langbtn의 margin-left:auto 를 끄고 다른 버튼 옆에 붙인다 (언어 버튼만 오른쪽 끝) */
a.btc:hover{background:var(--amber);color:#2a1f05}
a.btc b{font-variant-numeric:tabular-nums;font-weight:800;margin-left:2px}
a.btc b.up{color:var(--up)} a.btc b.down{color:var(--down)}
"""

BTC_JS = """
<script>
(function () {
  var el = document.getElementById('btcNav');
  if (!el) return;
  var prev = null, ws = null, poll = null, tries = 0;

  function show(px) {
    if (!isFinite(px) || px <= 0) return;
    el.textContent = '$' + Math.round(px).toLocaleString('en-US');
    if (prev != null && px !== prev) el.className = px > prev ? 'up' : 'down';
    prev = px;
  }
  function startPoll() {
    if (poll) return;
    poll = setInterval(function () {
      fetch('https://www.okx.com/api/v5/market/ticker?instId=BTC-USDT-SWAP')
        .then(function (r) { return r.json(); })
        .then(function (j) { var d = j.data && j.data[0]; if (d) show(parseFloat(d.last)); })
        .catch(function () {});
    }, 10000);
  }
  function connect() {
    try { ws = new WebSocket('wss://ws.okx.com:8443/ws/v5/public'); }
    catch (e) { startPoll(); return; }
    ws.onopen = function () {
      tries = 0;
      ws.send(JSON.stringify({ op: 'subscribe', args: [{ channel: 'tickers', instId: 'BTC-USDT-SWAP' }] }));
    };
    ws.onmessage = function (e) {
      try {
        var m = JSON.parse(e.data);
        if (m.data && m.data[0] && m.data[0].last) show(parseFloat(m.data[0].last));
      } catch (_) {}
    };
    ws.onerror = function () { try { ws.close(); } catch (_) {} };
    ws.onclose = function () {
      ws = null;
      if (poll) return;
      tries++;
      if (tries <= 3) setTimeout(connect, 2000 * tries); else startPoll();
    };
  }
  fetch('https://ocw-1027.github.io/BTC-DESK/btc.json', { cache: 'no-store' })
    .then(function (r) { return r.json(); })
    .then(function (j) { show(j.price); })
    .catch(function () {});
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) {
      if (ws) { try { ws.close(); } catch (_) {} ws = null; }
      if (poll) { clearInterval(poll); poll = null; }
    } else if (!ws && !poll) { tries = 0; connect(); }
  });
  connect();
})();
</script>
"""
