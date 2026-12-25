# JPN-STOCK-SCREENER — Claude Code 작업 지침

일본·한국·미국 전 종목 데일리 스크리너. GitHub Actions가 15분마다 페이지를 생성해
GitHub Pages와 Cloudflare Pages(gh-pages 브랜치)에 동시 배포한다.

- 라이브: https://stock-screener-ev3.pages.dev (한국어 `/jp/ /kr/ /us/`, 일본어 `/ja/jp/` …)
- 연결 사이트: 마켓 지표 https://daiji-data.streamlit.app · 연상 사고 · 글로벌 대시보드 · BTC 데스크

## 파일 역할

| 파일 | 역할 | 주의 |
|---|---|---|
| `screener.py` | 데이터 수집 → 시그널 계산 → `template.html` 치환 → 6페이지 생성 | 행 배열 인덱스(0~67)가 `template.html`과 결합. 컬럼 추가 시 양쪽 동시 수정 |
| `template.html` | 프론트엔드 전체 (JS 포함). `__PLACEHOLDER__`를 `screener.py`가 치환 | f-string 아님. `replace()` 치환 |
| `i18n.py` | 한/일 문구 사전 `UI`, 컬럼·시그널 도움말 `HELP` `HELP_SIG`, BTC 배너 코드 | 새 문구는 ko/ja 둘 다 추가 |
| `tradingview_screener.py` | TradingView 스캐너 최소 클라이언트. 원 패키지가 2026-12-02 PyPI·GitHub에서 삭제돼 직접 구현 | requirements.txt에 `tradingview-screener`를 다시 넣지 말 것 |
| `supply.py` | 일본 수급: JPX 신용잔고(**일별** `YYYYMMDD_mtall.pdf`, `margin/01.html`) + 공개 숏포지션(일별 xls, 기관명 상위5 `s_who`) + 역일보(`margin/02.html` Premium_Charges.xlsx) → `supply/jp.json` | pdfplumber·openpyxl 필요 |
| `supply_kr.py` | 한국 수급: 네이버 투자자별 매매 → `supply/kr.json` | 종목당 1회 호출, 21분 소요 |
| `supply_us.py` | 미국 수급: FINRA 일별 공매도 + FINRA Short Interest(월 2회, `shrtYYYYMMDD.csv`) → `supply/us.json` | 둘 다 파일 1개로 전 종목. 나스닥 API는 Actions에서 막혀 폐기 |
| `profiles.py` | 회사 소개문 수집 (야후) → `profiles/` | 250건/일, 40분 소요 |
| `histfmt.py` | 종가 스냅샷 저장 형식 — 안 읽는 열 제외(`DROP`) + 자릿수 반올림(`RULES`). `screener.py`가 저장할 때 호출 | history에서 **새 열을 읽게 되면 `DROP`에 없는지 확인**. 종가·고가·저가는 반올림하지 않는다 |
| `backtest.py` | history/ 스냅샷으로 시그널별 +1/+5/+20일 성과 → `/backtest/` | |
| `ranking.py` | 거래대금·시총 상위 100위 순위 추이 → `/ranking/` | |
| `brief.py` | 운용 데스크 브리프 → `/brief/`. 상세에 **포지션 계산기**(계좌·리스크%·손절→수량, 단원주·갭·기대값)와 테크니컬 레벨 14종 | 계산기 데이터는 스냅샷의 ATR·SMA50·BB·Ichimoku·Pivot·ADX·Stoch (2026-09-30 이후 스냅샷) |
| `radar.py` | 셋업 레이더 → `/radar/` (시장 체력·업종 로테이션·VCP). history만 사용. `radar/vcp.json`(피벗·손절)을 `screener.py`의 `load_vcp()`가 읽어 `sig_vcp`를 만든다 | **`screener.py`보다 먼저** 돌아야 한다. 화면의 규칙마다 실측 성적을 같이 계산 — 우위가 없으면 없다고 표시 |
| `volcurve.py` | 장중 거래량 곡선 기록 (RVOL 보정용 재료 수집 중) | 아직 보정 미적용 |

## 워크플로 — 반드시 분리 유지

| 워크플로 | 주기 | 하는 일 |
|---|---|---|
| `daily.yml` | 15분 (cron-job.org dispatch) | 스크리너·순위·백테스트·브리프 페이지 생성, 종가판 history 저장, gh-pages 푸시 |
| `profiles.yml` | 04:00 JST | 프로필 수집 |
| `kr-supply.yml` | 16:20 JST | 한국 수급 |
| `us-supply.yml` | 07:30 JST | 미국 수급 |
| `brief.yml` | 종가판 직후 dispatch | 브리프 데이터 |

**절대 하지 말 것**: 오래 걸리는 작업(프로필·한국 수급 등)을 `daily.yml`에 넣지 않는다.
15분 주기를 넘기면 다음 실행과 겹쳐 연쇄 취소되고 화면 갱신이 멈춘다. 실제로 겪었다.

**커밋 단계**: 여러 워크플로가 같은 리포에 커밋하므로 push 실패 시 `git fetch → rebase → push`
재시도 루프(5회)를 쓴다. `git pull --rebase || true`는 실패를 삼키므로 금지.

## JPX 사이트는 예고 없이 재편된다 (2026-09, 2026-10 실사례)
- 2026-10: 종목별 신용잔고가 주간 `syumatsu*.pdf` → 일별 `YYYYMMDD_mtall.pdf`(申込分, 16:00 게시)로 변경. Δ는 전일비.
- 종목별 신용잔고 PDF가 `margin/05.html → 01.html`로 이동, 종목일람이 `data_j.xls → .xlsx`로 변경.
  둘 다 조용히 실패하며 폴백(TV 업종 대체)으로 가려져 있었다.
- **수집 스크립트는 고정 URL 대신 페이지에서 링크를 찾도록** 작성한다. 실패 시 로그에 반드시 남긴다.
- 라이브 확인: `supply/jp.json`의 `meta.margin_asof`가 전 영업일인지, 스크리너 로그에 "JPX 종목일람 N종목"이 찍히는지.

## 데이터 흐름의 함정

- **휴장일 스냅샷 판정은 `histfmt.is_repeat()` 하나만 쓴다** (백테스트·순위·레이더·유입배·신호 지속성 공통). 휴장일에도 종가판이 저장되는데,
  한국은 시간외 시세가 섞여 종가가 24%만 같다. 예전 기준(97% 동일)은 9/19·9/24·12/25를 거래일로 잘못 셌다.
- **'N거래일 전' 스냅샷은 `histfmt.trading_files(폴더, n)`** 으로 고른다. 파일 목록을 뒤에서 세면 휴장일이 섞인다(200MA 기울기·시장 체제 비교가 어긋났다).
- **파일 목록에서 '최신'을 고를 때는 경로가 아니라 날짜로 정렬한다.** JPX 공매도 파일의 폴더 이름이 12/14에 `t13vrt…`→`e89ag…`로 바뀌자
  경로 정렬이 옛 파일을 계속 최신으로 골라 2주간 멈췄다.
- **수집 건수 0은 로그를 봐야 안다.** 미국 Short Interest가 `si_count: 0`인 채로 12월 내내 지나갔다. 점검할 때 `supply/*.json`의 `meta`부터 볼 것.

- **history 스냅샷은 한 번 커밋하면 git에 영구히 남는다** (지워도 리포 크기는 안 줄어든다). 2026-12-05부터 `histfmt.py`로
  줄여서 저장(하루 9MB → 약 3MB, 111열 안팎). 그 전 파일 263개도 같은 날 전부 새 형식으로 변환했고(631MB → 231MB),
  원본 형식이 담긴 옛 커밋 이력은 정리했다(main을 커밋 1개로 다시 시작). 이력 정리 전 PC 클론은 쓰지 말고 다시 받을 것.
  화면용 열을 늘릴 때 스냅샷 크기도 같이 늘어나는지 로그의 "스냅샷 저장: … (N MB · N열)"로 확인할 것.
- **종가판 판정**: 16:30~17:59 JST(일·한), 06:30~07:59(미). `history/{m}/{date}.csv.gz`가 이미
  있으면 건너뜀. 수급 수집은 `HM`(종가판 플래그)과 분리돼 있음 — 파일에 오늘 날짜가 있는지로 판정.
- **네이버·KRX는 개발 컨테이너에서 403**이지만 GitHub Actions에서는 열린다. 로컬 실패 ≠ 실제 실패.
- **screener.py의 `_num(v)`(네이버 파서)와 `_rnum(d, col)`(행 배열)은 다른 함수**. 같은 이름으로 정의하면 뒤엣것이 덮어써 한국 실시간 시세가 조용히 꺼진다.
- **TradingView RVOL은 시간 보정 없음**. 장중엔 눌려 나옴. 선형 보정(경과분/300)은 오탐 폭증
  (검증: 44종목 → 735종목) — 실측 곡선(`volcurve/`)이 쌓인 뒤 적용할 것.
- **대차배율 1배 미만 ≠ 숏스퀴즈**. 외식·소매는 주주우대 크로스(優待つなぎ売り). 3·9월에 대량 발생.
- **공개숏포지션%**는 JPX 0.5% 공개 기준 이상만 합산. 시장 전체 공매도 잔고가 아님.
  기관명(`s_who`)은 바클레이즈·골드만·모건MUFG가 대부분 — 헤지펀드 고객의 프라임 브로커 명의이므로
  "그 증권사의 견해"로 해석하지 말 것. 증권사별 **신용잔고**는 공시 대상이 아니라 어디에도 없다.
- **역일보(gy_rate)**는 우대·배당 권리일 직전(3·9월 말)에 크로스 거래로 대량 발생 — 이때는 숏스퀴즈 신호로 보지 말 것.
- **FINRA 공매도비중%**는 잔고가 아닌 당일 거래 중 숏 비중. 40~60%도 흔함. 절대치보다 Δ를 볼 것.

## 화면 규칙

- 행 배열은 현재 96열(0~95). 85~89=멀티TF, 90=RS, 91=스테이지, 92=실적 D-day, 93~95=VCP 피벗까지%·피벗·손절. 68=숏 기관 배열, 69=역일보(엔), 70=역일보 연율%,
  71~84=ATR·50MA·BB상하·ADX·StochK/D·일목(기준·전환·선행A/B)·피벗S1/R1·TV종합 (포지션 계산기용).
- `🤖 AI 토론 분석 복사`(`debatePrompt()`, `UI.ai_*`): 행 배열을 읽어 채팅용 요청문을 만든다. 열을 바꾸면 여기도 확인.
- 기대값은 켜진 시그널들의 +5일 **평균수익** ÷ 손절폭(`sigStat5`). 승률로 계산하지 말 것 — 부풀려진다.
- 포지션 계산기는 상세 영역(사업내용 클릭)에 3개 시장 공통. 기대값은 `CFG.win5`(backtest results.json의 +5일 승률)에서 —
  그래서 `daily.yml`에서 **backtest.py → radar.py → screener.py** 순서로 돈다. 순서를 바꾸면 기대값·VCP가 빈다.
- 시그널 23종(비트 0~22)은 비트마스크(`r[18]`). `sig_vcp`(22)는 점수 가중치 0 — 실측 우위가 확인되기 전에는 올리지 말 것. 추가 시 `SIG_KEYS`·`SIG_WEIGHT`(screener.py),
  `SIGS`·마스크(template.html), `UI.s_*`·`HELP_SIG`·`SIGNAL_I18N`(i18n.py), `SIGNALS`(backtest.py) 전부 수정.
- 컬럼은 `COLS`에 `g:`(프리셋 그룹)·`m:`(시장 한정) 속성. 수급 컬럼은 `m:'jp'|'kr'|'us'`로 해당 시장에만 표시.
- 모든 컬럼·시그널에 물음표 도움말(`HELPMAP` → `CFG.help`). 새 지표엔 반드시 붙일 것.
- URL 필터: `?tab=&sector=&min=&sig=&and=&sort=&dir=` — `readURL()/writeURL()`.
- 상세(사업내용 클릭) 행은 `.dtext{position:sticky;left:0}`로 가로 스크롤 시 왼쪽 고정.
- 모바일 390px에서 `document.documentElement.scrollWidth === window.innerWidth`여야 한다. 넘치면 브라우저가 축소함.

## 검증 방법

```bash
pip install -r requirements.txt playwright && playwright install chromium
python screener.py          # site/ 생성 (한국 시세는 로컬에서 403 — 정상)
python backtest.py; python ranking.py
# Playwright로 site/jp/index.html 열어 JS 오류·컬럼·모바일 폭 확인
```
페이지 생성 후 **반드시 브라우저로 렌더링 확인**. 정적 검사만으로 넘기지 말 것 (여러 번 당했다).

## 커밋 규칙

- 바꾼 파일만 커밋. 메시지는 한국어로 무엇을 왜 바꿨는지 한 줄.
- `README.md` 하단에 버전 기록(v11~v27 형식)을 이어서 추가.
- 워크플로 파일 수정 시 `yaml.safe_load`로 유효성 확인 후 커밋.
