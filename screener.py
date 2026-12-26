# -*- coding: utf-8 -*-
"""
Multi-Market Screener v2 — 일본/한국/미국 + 재무지표/MACD/사업내용/확장 시그널
================================================================================
python screener.py  →  site/{jp,kr,us}/index.html + 허브 생성
환경변수: OUTPUT_DIR(기본 site), HISTORY_MARKETS("jp,kr"/"us"/빈값)
"""
import gzip, io, json, os, re, sys, time, webbrowser
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests
from tradingview_screener import Query, col

import histfmt
import i18n

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CONFIG = {
    "OUTPUT_DIR": os.environ.get("OUTPUT_DIR", "site"),
    "HISTORY_MARKETS": [m for m in os.environ.get("HISTORY_MARKETS", "").split(",") if m.strip()],
    "OPEN_BROWSER": os.environ.get("GITHUB_ACTIONS") != "true",
    # ── 단기 ──
    "RVOL_SPIKE": 2.5, "GAP_UP_PCT": 3.0, "NEAR_HIGH_RATIO": 0.98, "RSI_REBOUND": 32,
    # ── 중장기 ──
    "GC_MAX_SPREAD": 0.02, "RECLAIM_MAX": 0.03, "TREND_MAX_EXT": 0.20, "MACD_GC_MAX": 0.005,
    # ── 가치·펀더 ──
    "VAL_PER_MAX": 10, "VAL_PBR_MAX": 1.0, "DIV_MIN": 4.0, "QUAL_ROE": 15, "QUAL_EQR": 50,
    # ── 성장 ──
    "GROW_YOY": 20.0,      # 고성장: 최근 분기 매출 YoY
    "GROW_CAGR": 10.0,     # 고성장: 매출 5년 CAGR 동시 충족
    "ACCEL_YOY": 10.0,     # 이익가속: EPS YoY 하한
    "ACCEL_GAP": 1.5,      # 이익가속: EPS 성장이 매출 성장의 N배 이상
    "GARP_PSR": 2.0,       # 저평가성장: PSR 상한
    "GARP_YOY": 10.0,      # 저평가성장: 매출 YoY 하한
    "GARP_OPM": 5.0,       # 저평가성장: 영업이익률 하한
    # ── 수급 ──
    "SQZ_RATIO": 0.8,      # 숏스퀴즈: 대차배율 상한 (일본)
    "SQZ_DTC": 3.0,        # 숏스퀴즈: 신용매도잔고 ÷ 10일평균거래량 ≥ N일
    "CHURN_TURN": 30.0,    # 손바뀜: 유동주식 회전율 ≥ N% & 상승
    "ACC_POS52": 25.0,     # 바닥매집: 52주 위치 ≤ N%
    "ACC_DAYS": 3,         # 바닥매집: 외인·기관 연속 순매수 ≥ N일 (한국)
    "DIST_POS52": 90.0,    # 상투분산: 52주 위치 ≥ N%
}

JST = ZoneInfo("Asia/Tokyo")
BASE = Path(__file__).resolve().parent

SCAN_COLUMNS = [
    "name", "description", "close", "change", "gap", "low", "high",
    "volume", "Value.Traded", "relative_volume_10d_calc",
    "SMA5", "SMA20", "SMA50", "SMA200", "price_52_week_high", "RSI",
    "Perf.W", "Perf.1M", "Perf.3M", "sector", "industry", "type", "subtype", "exchange",
    "market_cap_basic", "price_earnings_ttm", "price_book_fq",
    "earnings_per_share_basic_ttm", "return_on_equity", "dividends_yield_current",
    "total_assets", "total_liabilities_fy", "ebitda", "MACD.macd", "MACD.signal",
    # 성장 (요청: 분기·연간·TTM·5년)
    "total_revenue_yoy_growth_fq", "total_revenue_yoy_growth_fy",
    "total_revenue_yoy_growth_ttm", "total_revenue_qoq_growth_fq",
    "total_revenue_cagr_5y", "earnings_per_share_diluted_yoy_growth_fq",
    # 수익성·밸류
    "operating_margin_ttm", "return_on_invested_capital", "price_sales_ratio",
    "debt_to_equity",
    # 밸류·위치
    "price_earnings_growth_ttm", "Perf.YTD", "price_52_week_low", "Perf.Y",
    # 수급
    "VWAP", "float_shares_outstanding", "float_shares_percent_current",
    "average_volume_10d_calc",
    # 포지션 계산기·테크니컬 레벨용 (브리프 상세에서 사용)
    "ATR", "BB.upper", "BB.lower", "ADX", "Stoch.K", "Stoch.D",
    "Ichimoku.BLine", "Ichimoku.CLine", "Ichimoku.Lead1", "Ichimoku.Lead2",
    "Pivot.M.Classic.S1", "Pivot.M.Classic.R1", "Recommend.All",
    # 멀티 타임프레임 매트릭스 (60분·4시간·일·주·월) — 추세(EMA20/50)·RSI·MACD 히스토그램·TV 판정
    "EMA20", "EMA50", "MACD.hist",
    "close|60", "EMA20|60", "EMA50|60", "RSI|60", "MACD.hist|60", "Recommend.All|60",
    "close|240", "EMA20|240", "EMA50|240", "RSI|240", "MACD.hist|240", "Recommend.All|240",
    "close|1W", "EMA20|1W", "EMA50|1W", "RSI|1W", "MACD.hist|1W", "Recommend.All|1W",
    "close|1M", "EMA20|1M", "EMA50|1M", "RSI|1M", "MACD.hist|1M", "Recommend.All|1M",
    # 상대강도(RS) 등급 — IBD 방식 가중 성과의 시장 내 백분위
    "Perf.6M", "SMA150", "earnings_release_next_date",
]

SECTOR_KO = {
    "Commercial Services": "상업서비스", "Communications": "통신",
    "Consumer Durables": "내구소비재", "Consumer Non-Durables": "필수소비재",
    "Consumer Services": "소비자서비스", "Distribution Services": "유통",
    "Electronic Technology": "전자·반도체", "Energy Minerals": "에너지",
    "Finance": "금융", "Government": "공공", "Health Services": "의료서비스",
    "Health Technology": "제약·바이오", "Industrial Services": "산업서비스",
    "Miscellaneous": "기타", "Non-Energy Minerals": "소재·금속",
    "Process Industries": "화학·공정", "Producer Manufacturing": "기계·제조",
    "Retail Trade": "소매", "Technology Services": "IT서비스·SW",
    "Transportation": "운송", "Utilities": "유틸리티",
}

MARKETS = {
    "jp": dict(tv_market="japan", exchanges=["TSE"],
               title_html="JP<span>スクリーナー</span>", page_title="JP Screener",
               market_label="도쿄증권거래소", nav_label="🇯🇵 일본",
               turn_div=1e8, turn_label="대금(억엔)", mcap_div=1e8, mcap_label="시총(억)",
               ebitda_div=1e8, ebitda_label="EBITDA(억)",
               min_options=[[0, "거래대금: 전체"], [0.1, "≥ 0.1억엔"], [0.5, "≥ 0.5억엔"], [1, "≥ 1억엔"],
                            [5, "≥ 5억엔"], [10, "≥ 10억엔"], [50, "≥ 50억엔"]],
               default_min=1, seg_label="시장구분", segments=["프라임", "스탠다드", "그로스"],
               us_price=False, data_credit=" / JPX"),
    "kr": dict(tv_market="korea", exchanges=["KRX"],
               title_html="KR<span>스크리너</span>", page_title="KR Screener",
               market_label="코스피·코스닥", nav_label="🇰🇷 한국",
               turn_div=1e8, turn_label="대금(억원)", mcap_div=1e8, mcap_label="시총(억)",
               ebitda_div=1e8, ebitda_label="EBITDA(억)",
               min_options=[[0, "거래대금: 전체"], [0.5, "≥ 0.5억원"], [1, "≥ 1억원"], [5, "≥ 5억원"],
                            [10, "≥ 10억원"], [50, "≥ 50억원"], [100, "≥ 100억원"]],
               default_min=1, seg_label="시장구분", segments=["코스피", "코스닥", "코넥스"],
               us_price=False, data_credit=" / KRX"),
    "us": dict(tv_market="america", exchanges=["NYSE", "NASDAQ", "AMEX"],
               title_html="US<span>스크리너</span>", page_title="US Screener",
               market_label="NYSE·나스닥·AMEX", nav_label="🇺🇸 미국",
               turn_div=1e6, turn_label="대금($M)", mcap_div=1e9, mcap_label="시총($B)",
               ebitda_div=1e6, ebitda_label="EBITDA($M)",
               min_options=[[0, "거래대금: 전체"], [0.1, "≥ $0.1M"], [0.5, "≥ $0.5M"], [1, "≥ $1M"],
                            [5, "≥ $5M"], [10, "≥ $10M"], [50, "≥ $50M"]],
               default_min=1, seg_label="거래소", segments=["NYSE", "NASDAQ", "AMEX"],
               us_price=True, data_credit=""),
}


def fetch_tv(mkey, retries=3):
    mc = MARKETS[mkey]
    last = None
    for i in range(retries):
        try:
            n, df = (Query().set_markets(mc["tv_market"]).select(*SCAN_COLUMNS)
                     .where(col("type") == "stock", col("exchange").isin(mc["exchanges"]))
                     .limit(12000).get_scanner_data())
            if mkey == "us":
                df = df[~df["subtype"].isin(["preferred", "unit"])].copy()
            print(f"  [{mkey}] TradingView {len(df)}종목 (matched {n})")
            return df
        except Exception as e:  # noqa: BLE001
            last = e
            print(f"  [{mkey}] 재시도 {i+1}/{retries} ... ({e})")
            time.sleep(3)
    raise RuntimeError(f"[{mkey}] TradingView 수집 실패: {last}")


def master_jp():
    # JPX가 2026-09 xls → xlsx 로 변경. 페이지에서 링크를 찾고, 실패하면 알려진 경로 순으로 시도
    url = None
    try:
        pg = requests.get("https://www.jpx.co.jp/markets/statistics-equities/misc/01.html",
                          timeout=20, headers={"User-Agent": "Mozilla/5.0"}).text
        m = re.search(r'href="([^"]*data_j\.xlsx?)"', pg)
        if m:
            url = "https://www.jpx.co.jp" + m.group(1)
    except Exception:
        pass
    if not url:
        url = "https://www.jpx.co.jp/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_j.xlsx"
    seg = {"プライム（内国株式）": "프라임", "スタンダード（内国株式）": "스탠다드",
           "グロース（内国株式）": "그로스", "プライム（外国株式）": "프라임",
           "スタンダード（外国株式）": "스탠다드", "グロース（外国株式）": "그로스"}
    try:
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        j = pd.read_excel(io.BytesIO(r.content), dtype={"コード": str}).rename(
            columns={"コード": "code", "銘柄名": "m_name", "市場・商品区分": "seg_raw", "33業種区分": "m_sector"})
        j["m_segment"] = j["seg_raw"].map(seg)
        j = j[j["m_segment"].notna()]
        j["m_biz"] = None
        print(f"  [jp] JPX 종목일람 {len(j)}종목")
        return j[["code", "m_name", "m_segment", "m_sector", "m_biz"]]
    except Exception as e:  # noqa: BLE001
        print(f"  [jp] JPX 일람 실패 → TV 정보 대체 ({e})")
        return None


def master_kr():
    try:
        import FinanceDataReader as fdr
        krx = fdr.StockListing("KRX")[["Code", "Name", "Market"]].rename(
            columns={"Code": "code", "Name": "m_name", "Market": "mkt"})
        krx["m_segment"] = krx["mkt"].map(
            lambda v: "코스피" if str(v).startswith("KOSPI")
            else "코스닥" if str(v).startswith("KOSDAQ")
            else "코넥스" if str(v).startswith("KONEX") else "기타")
        krx["m_sector"] = None
        try:
            desc = fdr.StockListing("KRX-DESC")[["Code", "Products", "Industry"]].rename(columns={"Code": "code"})
            krx = krx.merge(desc, on="code", how="left")
            krx["m_biz"] = krx["Products"].fillna(krx["Industry"])
        except Exception:
            krx["m_biz"] = None
        print(f"  [kr] KRX 종목일람 {len(krx)}종목")
        return krx[["code", "m_name", "m_segment", "m_sector", "m_biz"]]
    except Exception as e:  # noqa: BLE001
        print(f"  [kr] KRX 일람 실패 → TV 정보 대체 ({e})")
        return None



# ─────────────────── 한국 실시간 시세 (네이버) ───────────────────
NAVER_HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"),
    "Referer": "https://m.stock.naver.com/",
    "Accept": "application/json",
}

# 네이버는 엔드포인트 경로를 종종 바꾸므로 후보를 순서대로 시도한다.
NAVER_LIST_ENDPOINTS = [
    "https://m.stock.naver.com/api/stocks/marketValue/{market}?page={page}&pageSize={size}",
    "https://api.stock.naver.com/stock/exchange/{market}/marketValue?page={page}&pageSize={size}",
    "https://m.stock.naver.com/api/stocks/exchange/{market}/marketValue?page={page}&pageSize={size}",
]
NAVER_POLLING = "https://polling.finance.naver.com/api/realtime/domestic/stock/{codes}"


def _num(v):
    try:
        return float(str(v).replace(",", "").replace("%", "").strip())
    except (TypeError, ValueError):
        return None


def _parse_items(payload):
    """응답 구조가 달라도 종목 리스트를 찾아 표준화."""
    if isinstance(payload, dict):
        for key in ("stocks", "datas", "result", "items", "list"):
            v = payload.get(key)
            if isinstance(v, list):
                payload = v
                break
            if isinstance(v, dict):
                for k2 in ("stocks", "datas", "areas", "list"):
                    if isinstance(v.get(k2), list):
                        payload = v[k2]
                        break
    if not isinstance(payload, list):
        return []
    out = []
    for it in payload:
        if not isinstance(it, dict):
            continue
        code = it.get("itemCode") or it.get("cd") or it.get("code")
        close = _num(it.get("closePrice") or it.get("nv") or it.get("now"))
        if not code or close is None:
            continue
        out.append({
            "code": str(code).zfill(6),
            "nv_close": close,
            "nv_change": _num(it.get("fluctuationsRatio") or it.get("cr")) or 0.0,
            "nv_volume": _num(it.get("accumulatedTradingVolume") or it.get("aq") or it.get("volume")) or 0.0,
        })
    return out


def _try_list_endpoint(tpl, timeout):
    rows, size = [], 100
    for market in ("KOSPI", "KOSDAQ"):
        for page in range(1, 40):
            r = requests.get(tpl.format(market=market, page=page, size=size),
                             headers=NAVER_HEADERS, timeout=timeout)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            items = _parse_items(r.json())
            if not items:
                break
            rows += items
            if len(items) < size:
                break
    return rows


def _try_polling(codes, timeout, batch=80):
    rows = []
    for i in range(0, len(codes), batch):
        chunk = ",".join(codes[i:i + batch])
        r = requests.get(NAVER_POLLING.format(codes=chunk), headers=NAVER_HEADERS, timeout=timeout)
        if r.status_code != 200:
            raise RuntimeError(f"HTTP {r.status_code}")
        rows += _parse_items(r.json())
        time.sleep(0.05)
    return rows


def fetch_naver_kr(codes=None, timeout=12):
    """여러 엔드포인트를 순차 시도. 전부 실패하면 None(→ TradingView 값 사용)."""
    for tpl in NAVER_LIST_ENDPOINTS:
        try:
            rows = _try_list_endpoint(tpl, timeout)
            df = pd.DataFrame(rows).drop_duplicates(subset="code") if rows else pd.DataFrame()
            if len(df) >= 1000:
                print(f"  [kr] 네이버 취득: 고유 {len(df)}종목 "
                      f"(원본 {len(rows)}행 — 중복·ETF 포함)")
                return df
            print(f"  [kr] 후보 응답 부족(고유 {len(df)}종목) — 다음 엔드포인트 시도")
        except Exception as e:  # noqa: BLE001
            print(f"  [kr] 후보 실패({type(e).__name__}: {str(e)[:50]}) — 다음 엔드포인트 시도")
    if codes:
        try:
            rows = _try_polling(list(codes), timeout)
            df = pd.DataFrame(rows).drop_duplicates(subset="code") if rows else pd.DataFrame()
            if len(df) >= 1000:
                print(f"  [kr] 네이버 취득: 고유 {len(df)}종목 (polling)")
                return df
            print(f"  [kr] polling 응답 부족(고유 {len(df)}종목)")
        except Exception as e:  # noqa: BLE001
            print(f"  [kr] polling 실패({type(e).__name__}: {str(e)[:60]})")
    print("  [kr] 네이버 취득 실패 → TradingView 값 사용")
    return None


def apply_realtime_kr(df):
    """네이버 실시간 시세를 TradingView 데이터프레임에 덮어쓴다.
    이동평균·재무지표는 TradingView 값을 유지(하루 단위라 지연 영향 없음)."""
    nv = fetch_naver_kr(codes=df['code'].astype(str).tolist())
    if nv is None:
        return df, "TradingView"
    d = df.merge(nv, on="code", how="left")
    hit = d["nv_close"].notna()
    if hit.sum() < len(d) * 0.5:
        print(f"  [kr] 매칭률 낮음({hit.sum()}/{len(d)}) → TradingView 값 사용")
        return df, "TradingView"
    prev = d["close"] / (1 + d["change"] / 100)          # 전일 종가 역산
    d.loc[hit, "close"] = d.loc[hit, "nv_close"]
    d.loc[hit, "change"] = d.loc[hit, "nv_change"]
    d.loc[hit, "volume"] = d.loc[hit, "nv_volume"]
    d.loc[hit, "Value.Traded"] = d.loc[hit, "nv_close"] * d.loc[hit, "nv_volume"]
    # 갱신된 가격 기준으로 당일 고저 근사치 보정 (돌파 판정용)
    d.loc[hit, "high"] = d.loc[hit, ["high", "close"]].max(axis=1)
    d.loc[hit, "low"] = d.loc[hit, ["low", "close"]].min(axis=1)
    d = d.drop(columns=["nv_close", "nv_change", "nv_volume"])
    print(f"  [kr] 실시간 반영 {int(hit.sum())}/{len(d)}종목 "
          f"({hit.sum() / len(d) * 100:.1f}%) — 미매칭은 TradingView 값 유지")
    return d, "Naver"




# ─────────────────── 대표지수 시세 ───────────────────
# 소스: 일본=야후재팬(15분지연/실시간) · 한국=네이버(실시간) · 미국·환율=야후USA(15분지연)
YJ_URL = "https://finance.yahoo.co.jp/quote/{code}"
YF_CHART = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d"
NAVER_IDX = [
    "https://m.stock.naver.com/api/index/{code}/basic",
    "https://api.stock.naver.com/index/{code}/basic",
    "https://polling.finance.naver.com/api/realtime/domestic/index/{code}",
]
UA = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")}

# (그룹, 소스, 코드, 한국어, 일본어, TradingView심볼)
INDEX_LIST = [
    ("jp", "yj", "998407.O", "닛케이225",   "日経225",      "TVC:NI225"),
    ("jp", "yj", "998405.T", "TOPIX",       "TOPIX",        "TVC:TOPIX"),
    ("jp", "yj", "2516.T",   "그로스250*",  "グロース250*", "TSE:2516"),
    ("jp", "yj", "1591.T",   "JPX400*",     "JPX400*",      "TSE:1591"),
    ("kr", "nv", "KOSPI",    "코스피",      "KOSPI",        "KRX:KOSPI"),
    ("kr", "nv", "KOSDAQ",   "코스닥",      "KOSDAQ",       "KRX:KOSDAQ"),
    ("kr", "nv", "KPI200",   "코스피200",   "KOSPI200",     "KRX:KOSPI200"),
    ("us", "yf", "^DJI",     "다우",        "NYダウ",       "TVC:DJI"),
    ("us", "yf", "^IXIC",    "나스닥",      "NASDAQ",       "TVC:IXIC"),
    ("us", "yf", "^GSPC",    "S&P500",      "S&P500",       "TVC:SPX"),
    ("us", "yf", "^SOX",     "SOX반도체",   "SOX半導体",    "TVC:SOX"),
    ("us", "yf", "^RUT",     "러셀2000",    "ラッセル2000", "TVC:RUT"),
    ("us", "yf", "^VIX",     "VIX",         "VIX",          "TVC:VIX"),
    ("fx", "yf", "DX-Y.NYB", "달러인덱스",  "ドル指数",     "TVC:DXY"),
    ("fx", "yf", "JPY=X",    "USD/JPY",     "ドル円",       "FX:USDJPY"),
    ("fx", "yf", "KRW=X",    "USD/KRW",     "ドルウォン",   "FX:USDKRW"),
]


def _f(v):
    try:
        return float(str(v).replace(",", "").replace("−", "-").replace("+", "").strip())
    except (TypeError, ValueError):
        return None


def _idx_yahoo_jp(code, timeout=10):
    """야후재팬 지수·ETF 페이지에서 현재가와 전일비%를 추출."""
    r = requests.get(YJ_URL.format(code=code), headers=UA, timeout=timeout)
    if r.status_code != 200:
        return None
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text))
    m = re.search(r"([\d,]+(?:\.\d+)?) 前日比 ([+\-−][\d,.]+) \( ?([+\-−][\d.]+) ?%", t)
    if not m:
        return None
    price, chg = _f(m.group(1)), _f(m.group(3))
    if price is None or chg is None:
        return None
    return price, chg


def _idx_naver(code, timeout=10):
    """네이버 지수 API (실시간). 후보 엔드포인트 순차 시도."""
    for tpl in NAVER_IDX:
        try:
            r = requests.get(tpl.format(code=code),
                             headers={**UA, "Referer": "https://m.stock.naver.com/",
                                      "Accept": "application/json"}, timeout=timeout)
            if r.status_code != 200:
                continue
            j = r.json()
            if isinstance(j, dict) and "datas" in j and j["datas"]:
                j = j["datas"][0]
            if isinstance(j, list) and j:
                j = j[0]
            if not isinstance(j, dict):
                continue
            price = _f(j.get("closePrice") or j.get("nv") or j.get("now"))
            chg = _f(j.get("fluctuationsRatio") or j.get("cr"))
            if price is not None and chg is not None:
                return price, chg
        except Exception:
            continue
    return None


def _idx_yahoo_us(sym, timeout=10):
    """야후USA 차트 API. 전일종가는 일봉 배열에서 직접 계산(meta 값은 부정확)."""
    r = requests.get(YF_CHART.format(sym=sym), headers=UA, timeout=timeout)
    res = (r.json().get("chart") or {}).get("result")
    if not res:
        return None
    m = res[0]["meta"]
    closes = [c for c in (res[0]["indicators"]["quote"][0].get("close") or []) if c]
    if len(closes) < 2:
        return None
    price = m.get("regularMarketPrice") or closes[-1]
    prev = closes[-2] if abs(closes[-1] - price) < 1e-9 else closes[-2]
    if not prev:
        return None
    return float(price), round((float(price) / float(prev) - 1) * 100, 2)


def fetch_indices():
    """지수 스트립 데이터. 항목별로 실패해도 나머지는 그대로 표시."""
    out, fails = [], []
    for grp, src, code, ko, ja, tv in INDEX_LIST:
        got = None
        try:
            if src == "yj":
                got = _idx_yahoo_jp(code)
            elif src == "nv":
                got = _idx_naver(code) or (_idx_yahoo_us({"KOSPI": "^KS11", "KOSDAQ": "^KQ11",
                                                          "KPI200": "^KS200"}.get(code, code)))
            else:
                got = _idx_yahoo_us(code)
        except Exception:
            got = None
        if not got:
            fails.append(ko)
            continue
        price, chg = got
        out.append([ko, ja, round(price, 2), round(chg, 2), tv, grp])
    print(f"  [지수] {len(out)}/{len(INDEX_LIST)}개 취득" + (f" (실패: {', '.join(fails)})" if fails else ""))
    return out



# ─────────────── 유입배: 5일 매매대금 ÷ 60일 매매대금 ───────────────
INFLOW_SHORT, INFLOW_LONG = 5, 60
INFLOW_MIN = 20          # 이 일수 이상이면 근사치라도 계산
INFLOW_TH = 1.3          # '지속유입' 임계
INFLOW_STREAK = 3        # 연속 충족 일수


def compute_inflow(mkey):
    """(유입배 dict, 지속유입 dict, 사용일수). 데이터 부족 시 빈 dict."""
    import glob
    files = sorted(glob.glob(str(BASE / "history" / mkey / "*.csv.gz")))[-(INFLOW_LONG + INFLOW_STREAK):]
    if len(files) < INFLOW_MIN:
        print(f"  [{mkey}] 유입배: 스냅샷 {len(files)}일 (최소 {INFLOW_MIN}일 필요) → 축적 대기")
        return {}, {}, len(files)

    series, kept, prev_close = {}, 0, None
    for f in files:
        try:
            d = pd.read_csv(f, compression="gzip", dtype={"code": str})
        except Exception:
            continue
        if not {"code", "Value.Traded"} <= set(d.columns):
            continue
        d = d.dropna(subset=["code"]).drop_duplicates(subset="code")
        if prev_close is not None and "close" in d.columns:          # 휴장일 제거
            cur = d.set_index("code")["close"]
            if histfmt.is_repeat(cur, prev_close):
                continue
        if "close" in d.columns:
            prev_close = d.set_index("code")["close"]
        for c, v in zip(d["code"].astype(str), d["Value.Traded"].fillna(0).astype(float)):
            series.setdefault(c, {})[kept] = v
        kept += 1

    if kept < INFLOW_MIN:
        return {}, {}, kept

    def ratio_at(vals, end):
        lo = max(0, end - INFLOW_LONG + 1)
        long_v = [vals[i] for i in range(lo, end + 1) if i in vals]
        short_v = [vals[i] for i in range(max(0, end - INFLOW_SHORT + 1), end + 1) if i in vals]
        if len(long_v) < INFLOW_MIN or not short_v:
            return None
        la = sum(long_v) / len(long_v)
        return (sum(short_v) / len(short_v) / la) if la > 0 else None

    inflow, streak = {}, {}
    for c, vals in series.items():
        r = ratio_at(vals, kept - 1)
        if r is None:
            continue
        inflow[c] = round(r, 2)
        streak[c] = all((lambda x: x is not None and x >= INFLOW_TH)(ratio_at(vals, kept - 1 - b))
                        for b in range(INFLOW_STREAK))
    print(f"  [{mkey}] 유입배: {len(inflow)}종목 ({kept}일 기준"
          f"{'·근사치' if kept < INFLOW_LONG else ''}) / 지속유입 {sum(streak.values())}종목")
    return inflow, streak, kept


# ─────────────────── TDnet 적시공시 (일본) ───────────────────
KW_PATTERNS = [  # 비트 순서 = i18n.kw_labels 순서
    r"上方修正", r"下方修正", r"増配|復配", r"減配|無配", r"自己株式|自社株",
    r"株式分割", r"決算短信|決算説明", r"業績予想", r"配当予想",
    r"業務提携|資本提携", r"公開買付|TOB", r"月次",
]
KW_STRONG = (1 << 0) | (1 << 2) | (1 << 4) | (1 << 5) | (1 << 10)  # 상방·증배·자사주·분할·TOB
DIS_CAP_PLAIN = 700   # 키워드 미해당 공시 최대 보존 건수
TDNET_DAYS = 5        # 조회 영업일 수 (오늘 포함)


def _tdnet_day(yyyymmdd, retries=3):
    url = f"https://webapi.yanoshin.jp/webapi/tdnet/list/{yyyymmdd}.json?limit=3000"
    last = None
    for i in range(retries):
        try:
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=25)
            r.raise_for_status()
            break
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(2 * (i + 1))
    else:
        raise RuntimeError(f"TDnet {yyyymmdd} 재시도 실패: {last}")
    out = []
    for it in (r.json() or {}).get("items", []):
        if not isinstance(it, dict):
            continue
        # API 응답 구조 변경 대응: {"Tdnet": {...}} 와 {...} 두 형태 모두 처리
        td = it.get("Tdnet") if isinstance(it.get("Tdnet"), dict) else it
        code = str(td.get("company_code") or "")[:4]
        title = str(td.get("title") or "").strip()
        if not code or not title:
            continue
        bits = 0
        for i, pat in enumerate(KW_PATTERNS):
            if re.search(pat, title):
                bits |= 1 << i
        raw_pub = str(td.get("pubdate") or "")            # "YYYY-MM-DD HH:MM:SS"
        pub = raw_pub[5:16].replace("-", "/")             # 화면 표시용 "MM/DD HH:MM"
        out.append([pub, code, str(td.get("company_name") or ""), bits, title,
                    str(td.get("document_url") or ""), raw_pub])
    return out


def fetch_tdnet(universe_codes):
    """오늘 + 직전 영업일 공시. 실패 시 None(탭 숨김이 아닌 빈 목록으로 처리)."""
    from datetime import timedelta
    now = datetime.now(JST)
    days, d = [], now
    while len(days) < TDNET_DAYS:
        if d.weekday() < 5:
            days.append(d.strftime("%Y%m%d"))
        d -= timedelta(days=1)
    items = []
    for day in days:
        try:
            items += _tdnet_day(day)
        except Exception as e:  # noqa: BLE001
            print(f"  [jp] TDnet {day} 실패: {type(e).__name__}: {str(e)[:60]}")
    uni = set(universe_codes)
    items = [x for x in items if x[1] in uni]
    items.sort(key=lambda x: x[6], reverse=True)
    tagged = [x for x in items if x[3]]
    plain = [x for x in items if not x[3]][:DIS_CAP_PLAIN]
    merged = sorted(tagged + plain, key=lambda x: x[6], reverse=True)
    merged = [x[:6] for x in merged]          # 화면 전송 시 원본 시각 컬럼 제거
    dmap = {}
    for x in tagged:
        dmap[x[1]] = dmap.get(x[1], 0) | x[3]
    latest = merged[0][0] if merged else "-"
    print(f"  [jp] TDnet 공시 {len(merged)}건 (키워드 {len(tagged)} / 일반 {len(plain)}) 최신 {latest}")
    return {"items": merged, "map": dmap, "strong": KW_STRONG}


SIG_STREAK_DAYS = 10     # 이만큼의 과거 스냅샷을 본다
SPARK_DAYS = 60          # 미니 차트에 쓰는 최근 거래일 수


def _adjust_splits(arr):
    """history 스냅샷은 분할 미조정 종가라 분할일에 절벽이 생긴다.
    하루 사이 비율이 2:1·3:1·5:1… (±8%)이면 분할(또는 병합)로 보고 그 이전 값을 조정한다."""
    out = list(arr)
    idx = [i for i, v in enumerate(out) if v]
    for a, b in reversed(list(zip(idx, idx[1:]))):
        q = out[a] / out[b]
        f = None
        if q >= 1.8 and abs(q / round(q) - 1) < 0.08:          # 분할: 전날이 n배 높음
            f = 1 / round(q)
        elif q <= 1 / 1.8 and abs((1 / q) / round(1 / q) - 1) < 0.08:   # 병합
            f = round(1 / q)
        if f:
            for k in idx:
                if k <= a:
                    out[k] = out[k] * f
    return out


def compute_streaks(mkey, sig_keys):
    """{code: {sig_key: 연속일수}} — 어제까지의 스냅샷에서 시그널이 연속으로 켜진 일수.
    오늘 값은 build 시점에 더한다. 스냅샷이 없으면 빈 dict."""
    import glob
    files = histfmt.trading_files(BASE / "history" / mkey, SIG_STREAK_DAYS)
    if not files:
        return {}, 0
    days = []                      # 최신순 [{code: set(sig)}]
    prev_close = None
    for f in reversed(files):
        try:
            d = pd.read_csv(f, compression="gzip", dtype={"code": str})
        except Exception:
            continue
        cols = [c for c in sig_keys if c in d.columns]
        if not cols or "code" not in d.columns:
            continue
        d = d.dropna(subset=["code"]).drop_duplicates(subset="code")
        if prev_close is not None and "close" in d.columns:      # 휴장일 스냅샷 제거
            cur = d.set_index("code")["close"]
            if histfmt.is_repeat(cur, prev_close):
                continue
        if "close" in d.columns:
            prev_close = d.set_index("code")["close"]
        on = {}
        for c in cols:
            v = d[c].fillna(False).astype(bool).values
            for code in d["code"].values[v]:
                on.setdefault(str(code), set()).add(c)
        days.append(on)
    if not days:
        return {}, 0
    out = {}
    all_codes = set().union(*[set(x) for x in days])
    for code in all_codes:
        st = {}
        for c in sig_keys:
            n = 0
            for day in days:
                if c in day.get(code, ()):
                    n += 1
                else:
                    break
            if n:
                st[c] = n
        if st:
            out[code] = st
    return out, len(days)


def load_supply(mkey):
    """supply/{market}.json → {code: {...}}. 파일이 없으면 빈 dict."""
    if mkey not in ("jp", "kr", "us"):
        return {}, {}
    f = BASE / "supply" / f"{mkey}.json"
    if not f.exists():
        return {}, {}
    try:
        j = json.loads(f.read_text(encoding="utf-8"))
        return j.get("data", {}), j.get("meta", {})
    except Exception:
        return {}, {}


def load_profiles(mkey):
    p = BASE / "profiles" / f"{mkey}.json.gz"
    if not p.exists():
        return None
    try:
        return json.loads(gzip.decompress(p.read_bytes()).decode("utf-8"))
    except Exception:
        return None


# 시그널 가중치 — 성과분석 데이터가 쌓이면 실제 초과수익 기준으로 재조정할 것.
# 지금은 근거 없는 차등을 두지 않고 균등(1.0)에서 출발한다.
SIG_WEIGHT = {
    "sig_spike": 1.0, "sig_x5": 1.0, "sig_x20": 1.0, "sig_high": 1.0,
    "sig_gap": 1.0, "sig_oversold": 1.0,
    "sig_gc": 1.0, "sig_reclaim": 1.0, "sig_trend": 1.0, "sig_macd": 1.0,
    "sig_value": 1.0, "sig_div": 1.0, "sig_qual": 1.0,
    "sig_growth": 1.0, "sig_accel": 1.0, "sig_garp": 1.0,
    "sig_inflow": 1.0,
    "sig_squeeze": 1.0, "sig_churn": 1.0, "sig_accum": 1.0, "sig_distrib": 1.0,
    "sig_tt": 1.5,
    "sig_vcp": 0.0,      # 점수에 넣지 않는다 — 2026-12 실측에서 시장 대비 우위가 확인되지 않음(radar.py 성적표). 진입·손절 참고선 용도
}

SIG_KEYS = ["sig_spike", "sig_x5", "sig_x20", "sig_high", "sig_gap", "sig_oversold",
            "sig_gc", "sig_reclaim", "sig_trend", "sig_macd",
            "sig_value", "sig_div", "sig_qual",
            "sig_growth", "sig_accel", "sig_garp", "sig_inflow",
            "sig_squeeze", "sig_churn", "sig_accum", "sig_distrib", "sig_tt", "sig_vcp"]


MTF_TFS = [("60", "|60"), ("240", "|240"), ("D", ""), ("W", "|1W"), ("M", "|1M")]


def _tri(bull, bear):
    """상태 코드: 0 중립 · 1 강세 · 2 약세 (Series)."""
    return bull.astype(int) * 1 + (bear & ~bull).astype(int) * 2


def compute_mtf(d):
    """TF별로 추세·RSI·MACD·TV판정 상태를 하나의 정수로 압축해 d['mtf_<tf>'] 에 넣는다.
    값 = (추세 + 3·RSI + 9·MACD + 27·판정) × 100 + RSI(0~99). 값이 없으면 NaN."""
    for key, sfx in MTF_TFS:
        close = pd.to_numeric(d.get(f"close{sfx}", d["close"] if sfx == "" else None), errors="coerce")
        e20 = pd.to_numeric(d.get(f"EMA20{sfx}"), errors="coerce")
        e50 = pd.to_numeric(d.get(f"EMA50{sfx}"), errors="coerce")
        rsi = pd.to_numeric(d.get(f"RSI{sfx}"), errors="coerce")
        mh = pd.to_numeric(d.get(f"MACD.hist{sfx}"), errors="coerce")
        rec = pd.to_numeric(d.get(f"Recommend.All{sfx}"), errors="coerce")
        if close is None or e20 is None:
            d[f"mtf_{key}"] = float("nan")
            continue
        t = _tri((close > e20) & (close > e50), (close < e20) & (close < e50))
        r = _tri(rsi > 60, rsi < 40)
        m = _tri(mh > 0, mh < 0)
        c = _tri(rec > 0.1, rec < -0.1)
        code = t + 3 * r + 9 * m + 27 * c
        val = code * 100 + rsi.fillna(50).clip(0, 99).round()
        d[f"mtf_{key}"] = val.where(close.notna() & e20.notna())
    return d


def compute_rs(d):
    """RS 등급 1~99: IBD식 가중 성과(최근 3개월 2배 가중)의 시장 내 백분위."""
    p3 = pd.to_numeric(d.get("Perf.3M"), errors="coerce")
    p6 = pd.to_numeric(d.get("Perf.6M"), errors="coerce")
    p12 = pd.to_numeric(d.get("Perf.Y"), errors="coerce")
    if p3 is None:
        d["rs"] = float("nan")
        return d
    score = 0.4 * p3 + 0.2 * p6.fillna(p3) + 0.2 * p12.fillna(p6.fillna(p3)) + 0.2 * p3
    rank = score.rank(pct=True)
    d["rs"] = (rank * 98 + 1).round().where(score.notna())
    return d


def _ma_ago(mkey, col, days=20):
    """약 days 거래일 전 스냅샷의 이동평균 {code: value} — 200MA·150MA 기울기 판정용. 없으면 {}."""
    import glob
    files = histfmt.trading_files(BASE / "history" / mkey, days + 1)
    if len(files) <= days:
        return {}
    try:
        h = pd.read_csv(files[-days - 1], compression="gzip", usecols=["code", col], dtype={"code": str})
        return dict(zip(h["code"], pd.to_numeric(h[col], errors="coerce")))
    except Exception:
        return {}


def compute_trend_template(d, mkey):
    """미너비니 트렌드 템플릿(sig_tt) + 와인스타인 스테이지(stage 1~4).
    템플릿: 종가>150MA>200MA · 50MA>150MA · 종가>50MA · 200MA 1개월↑ 상승 · 52주저 +30%↑ · 52주고 -25% 이내 · RS 70↑"""
    close = pd.to_numeric(d["close"], errors="coerce")
    s50 = pd.to_numeric(d.get("SMA50"), errors="coerce")
    s150 = pd.to_numeric(d.get("SMA150"), errors="coerce")
    s200 = pd.to_numeric(d.get("SMA200"), errors="coerce")
    hi = pd.to_numeric(d.get("price_52_week_high"), errors="coerce")
    lo = pd.to_numeric(d.get("price_52_week_low"), errors="coerce")
    rs = pd.to_numeric(d.get("rs"), errors="coerce")
    ago200 = _ma_ago(mkey, "SMA200")
    ago150 = _ma_ago(mkey, "SMA150")
    s200_ago = d["code"].map(ago200) if ago200 else pd.Series(float("nan"), index=d.index)
    s150_ago = d["code"].map(ago150) if ago150 else pd.Series(float("nan"), index=d.index)
    rising200 = (s200 > s200_ago).where(s200_ago.notna(), close > s200)      # 기울기 데이터 없으면 200MA 위로 대체
    d["sig_tt"] = ((close > s150) & (s150 > s200) & (s50 > s150) & (close > s50)
                   & rising200 & (close >= lo * 1.30) & (close >= hi * 0.75) & (rs >= 70)).fillna(False)
    # 스테이지: 30주선(≈150MA) 기울기 × 가격 위치. 150MA 과거값이 없으면 200MA 기울기 사용
    base = s150.fillna(s200)
    base_ago = s150_ago.where(s150_ago.notna(), s200_ago)
    slope = (base - base_ago) / base_ago * 100
    flat = slope.abs() < 0.5
    above = close > base
    stage = pd.Series(float("nan"), index=d.index)
    stage = stage.mask(above & (slope > 0), 2).mask(~above & (slope < 0), 4)
    stage = stage.mask(above & ~(slope > 0) & stage.isna(), 3).mask(~above & ~(slope < 0) & stage.isna(), 1)
    stage = stage.where(base.notna() & base_ago.notna())
    d["stage"] = stage
    return d


def load_vcp(d, mkey, out_dir):
    """radar.py가 만든 VCP 피벗·손절을 붙이고, '현재가' 기준으로 대기/돌파를 다시 판정한다.
    sig_vcp = 손절 위 & 피벗 +5% 이내. 파일이 없으면(레이더 실패) 전부 꺼진 상태로 조용히 넘어가지 않고 로그를 남긴다."""
    v = {}
    try:
        v = (json.loads((out_dir / "radar" / "vcp.json").read_text(encoding="utf-8")).get(mkey) or {}).get("d") or {}
    except Exception as e:  # noqa: BLE001
        print(f"  [{mkey}] ★ VCP 데이터 없음 ({type(e).__name__}) — radar.py 로그 확인")
    close = pd.to_numeric(d["close"], errors="coerce")
    piv = pd.to_numeric(d["code"].map(lambda c: v.get(str(c), [None, None])[0]), errors="coerce")
    stop = pd.to_numeric(d["code"].map(lambda c: v.get(str(c), [None, None])[1]), errors="coerce")
    ok = (close > stop) & (close <= piv * 1.05) & (close >= piv * 0.90)
    d["sig_vcp"] = ok.fillna(False)
    d["vcp_pivot"], d["vcp_stop"] = piv.where(ok), stop.where(ok)
    d["vcp_gap"] = ((piv / close - 1) * 100).where(ok)
    if v:
        print(f"  [{mkey}] VCP: {int(ok.sum())}종목 (돌파 {int((ok & (close > piv)).sum())} · 이탈로 제외 {len(v) - int(ok.sum())})")
    return d


def compute_regime(d, mkey):
    """시장 체제(브레드스): 200MA·50MA 위 비율, 정배열 비율, 52주 신고가−신저가. 10거래일 전과 비교."""
    close = pd.to_numeric(d["close"], errors="coerce")
    s200 = pd.to_numeric(d.get("SMA200"), errors="coerce")
    s50 = pd.to_numeric(d.get("SMA50"), errors="coerce")
    pos = pd.to_numeric(d.get("pos52"), errors="coerce")
    ok = close.notna() & s200.notna()
    n = int(ok.sum()) or 1
    a200 = round(float((close > s200)[ok].mean() * 100), 1)
    a50 = round(float((close > s50)[ok & s50.notna()].mean() * 100), 1) if s50 is not None else None
    tr = round(float(d["sig_trend"].fillna(False)[ok].mean() * 100), 1) if "sig_trend" in d else None
    nh = int((pos >= 95).sum()); nl = int((pos <= 5).sum())
    prev = None
    try:
        import glob
        files = histfmt.trading_files(BASE / "history" / mkey, 11)
        if len(files) > 10:
            h = pd.read_csv(files[-11], compression="gzip", usecols=["close", "SMA200"])
            hc = pd.to_numeric(h["close"], errors="coerce"); hs = pd.to_numeric(h["SMA200"], errors="coerce")
            m = hc.notna() & hs.notna()
            prev = round(float((hc > hs)[m].mean() * 100), 1)
    except Exception:
        prev = None
    # 판정: 오닐식 — 넓이가 살아 있으면 Risk-on, 무너졌으면 Risk-off
    if a200 >= 60 and (a50 is None or a50 >= 55):
        regime = "on"
    elif a200 < 40 or (a50 is not None and a50 < 35):
        regime = "off"
    else:
        regime = "mid"
    return {"a200": a200, "a50": a50, "trend": tr, "nh": nh, "nl": nl, "a200_prev": prev, "n": n, "regime": regime}


def compute_signals(df):
    c = CONFIG
    d = df
    if "sig_inflow" not in d:
        d["sig_inflow"] = False
    close, low = d["close"], d["low"]
    s5, s20, s200 = d["SMA5"], d["SMA20"], d["SMA200"]
    macd, macds = d["MACD.macd"], d["MACD.signal"]
    per, pbr = d["price_earnings_ttm"], d["price_book_fq"]
    roe, divy = d["return_on_equity"], d["dividends_yield_current"]
    assets, liab = d["total_assets"], d["total_liabilities_fy"]

    d["eqr"] = ((assets - liab) / assets * 100).where(assets.notna() & liab.notna() & (assets > 0))
    d["macd_h"] = macd - macds
    # 단기
    d["sig_spike"] = d["relative_volume_10d_calc"] >= c["RVOL_SPIKE"]
    d["sig_x5"] = (low <= s5) & (s5 <= close) & (d["change"] > 0)
    d["sig_x20"] = (low <= s20) & (s20 <= close) & (d["change"] > 0)
    d["sig_high"] = close >= d["price_52_week_high"] * c["NEAR_HIGH_RATIO"]
    d["sig_gap"] = d["gap"] >= c["GAP_UP_PCT"]
    d["sig_oversold"] = (d["RSI"] <= c["RSI_REBOUND"]) & (d["change"] > 0)
    # 중장기
    valid = s200.notna() & (s200 > 0)
    d["sig_gc"] = valid & (s20 > s200) & ((s20 / s200 - 1) <= c["GC_MAX_SPREAD"])
    d["sig_reclaim"] = valid & (close > s200) & ((low <= s200) | ((close / s200 - 1) <= c["RECLAIM_MAX"]))
    d["sig_trend"] = valid & (close > s5) & (s5 > s20) & (s20 > s200) & ((close / s200 - 1) <= c["TREND_MAX_EXT"])
    d["sig_macd"] = (macd > macds) & (d["macd_h"] <= c["MACD_GC_MAX"] * close) & (close > 0)
    # 가치·펀더
    d["sig_value"] = (per > 0) & (per <= c["VAL_PER_MAX"]) & (pbr > 0) & (pbr <= c["VAL_PBR_MAX"])
    d["sig_div"] = divy >= c["DIV_MIN"]
    d["sig_qual"] = (roe >= c["QUAL_ROE"]) & (d["eqr"] >= c["QUAL_EQR"])
    # 성장
    rev_q = d["total_revenue_yoy_growth_fq"]
    eps_q = d["earnings_per_share_diluted_yoy_growth_fq"]
    cagr = d["total_revenue_cagr_5y"]
    opm = d["operating_margin_ttm"]
    psr = d["price_sales_ratio"]
    d["sig_growth"] = (rev_q >= c["GROW_YOY"]) & (cagr >= c["GROW_CAGR"])
    d["sig_accel"] = (eps_q >= c["ACCEL_YOY"]) & (rev_q > 0) & (eps_q >= rev_q * c["ACCEL_GAP"])
    d["sig_garp"] = ((psr > 0) & (psr <= c["GARP_PSR"]) & (rev_q >= c["GARP_YOY"])
                     & (opm >= c["GARP_OPM"]))


    d["ext200"] = ((close / s200 - 1) * 100).where(valid)
    # 52주 밴드 내 위치: 저가=0%, 고가=100%
    hi, lo = d["price_52_week_high"], d["price_52_week_low"]
    rng = hi - lo
    d["pos52"] = ((close - lo) / rng * 100).where(rng > 0)
    # 수급: VWAP 괴리(종가가 당일 평균 체결가보다 위/아래), 유동주식 회전율(당일 거래량÷유동주식)
    vw = d["VWAP"]
    d["vwap_dev"] = ((close / vw - 1) * 100).where(vw > 0)
    fl = d["float_shares_outstanding"]
    d["float_turn"] = (d["volume"] / fl * 100).where(fl > 0)

    # ── 수급 시그널 (시장별 재료가 다름; 없는 컬럼은 False) ──
    def col(name):
        return pd.to_numeric(d[name], errors="coerce") if name in d else pd.Series(float("nan"), index=d.index)
    pos52 = col("pos52")
    chg = col("change")
    # 숏스퀴즈(일본): 대차배율≤0.8 & 매도잔고 소화에 3일↑ & 종가>20MA
    #   ※ 주주우대 크로스(優待つなぎ売り) 종목이 걸리기 쉬움 — 외식·소매 업종은 해석 주의
    m_ratio, m_sell, av = col("m_ratio"), col("m_sell"), col("average_volume_10d_calc")
    sell_dtc = (m_sell / av).where(av > 0)
    gy = col("gy_rate")
    d["sig_squeeze"] = ((m_ratio > 0) & (m_ratio <= c["SQZ_RATIO"]) & (close > s20)
                        & ((sell_dtc >= c["SQZ_DTC"]) | (gy > 0))).fillna(False)
    # 손바뀜(공통): 유동주식 회전율 ≥30% & 상승 마감
    d["sig_churn"] = ((col("float_turn") >= c["CHURN_TURN"]) & (chg > 0)).fillna(False)
    # 바닥매집: 52주 하단인데 큰손이 사는 중
    #   한국: 외인 or 기관 3일↑ 연속 순매수 / 일본: 공개 숏포지션 감소 / 미국: 공매도비중 급감
    low = pos52 <= c["ACC_POS52"]
    if "kr_fd" in d:
        buyers = (col("kr_fd") >= c["ACC_DAYS"]) & (col("kr_o5") > 0)
    else:
        buyers = pd.Series(False, index=d.index)
    jp_cover = (col("s_chg") < -0.3) & (chg > 0)
    us_cover = (col("us_svc") <= -10.0) & (chg > 0)
    d["sig_accum"] = (low & (buyers | jp_cover | us_cover)).fillna(False)
    # 상투분산: 52주 상단인데 개인만 사고 외인·기관은 판다 (한국) / 신용매수 급증+외인 매도
    high = pos52 >= c["DIST_POS52"]
    if "kr_i5" in d:
        retail_only = (col("kr_i5") > 0) & (col("kr_fd") <= -2) & (col("kr_od") <= -2)
    else:
        retail_only = pd.Series(False, index=d.index)
    d["sig_distrib"] = (high & retail_only).fillna(False)
    return d


def _rnum(d, col, nd=None):
    """행 배열용 숫자 컬럼 — 없으면 NaN 시리즈, 있으면 반올림."""
    if col not in d:
        return pd.Series(float("nan"), index=d.index)
    s = pd.to_numeric(d[col], errors="coerce")
    if nd is not None:
        return s.round(nd)
    # 가격 계열: 100 미만은 소수 2자리, 이상은 정수 — 페이지 용량 절약
    return s.where(s >= 100, s.round(2)).round(0).where(s >= 100, s.round(2))


def build_rows(df, mc):
    df = df.copy()
    df["score"] = 0.0
    for k, w in SIG_WEIGHT.items():
        if k in df:
            df["score"] = df["score"] + df[k].fillna(False).astype(int) * w
    d = df.rename(columns={"Value.Traded": "val", "Perf.W": "pw", "Perf.1M": "p1", "Perf.3M": "p3"})
    sig = pd.Series(0, index=d.index)
    for i, k in enumerate(SIG_KEYS):
        sig = sig | (d[k].fillna(False).astype(int) * (1 << i))
    out = pd.DataFrame({
        "c0": d["code"], "c1": d["disp_name"], "c2": d["sector_final"], "c3": d["segment_final"],
        "c4": d["close"].round(4), "c5": d["change"].round(2),
        "c6": d["SMA5"].round(2), "c7": d["SMA20"].round(2), "c8": d["SMA200"].round(2),
        "c9": d["ext200"].round(2), "c10": d["volume"],
        "c11": d["relative_volume_10d_calc"].round(2), "c12": (d["val"] / mc["turn_div"]).round(2),
        "c13": d["RSI"].round(1), "c14": d["pw"].round(2), "c15": d["p1"].round(2),
        "c16": d["p3"].round(2), "c17": d["gap"].round(2), "c18": sig, "c19": d["ticker"],
        "c20": (d["market_cap_basic"] / mc["mcap_div"]).round(1),
        "c21": d["price_earnings_ttm"].round(1), "c22": d["price_book_fq"].round(2),
        "c23": d["earnings_per_share_basic_ttm"].round(2), "c24": d["return_on_equity"].round(2),
        "c25": d["dividends_yield_current"].round(2), "c26": d["eqr"].round(2),
        "c27": (d["ebitda"] / mc["ebitda_div"]).round(1), "c28": d["macd_h"].round(2),
        "c29": d["biz"].fillna(""),
        "c30": d["total_revenue_yoy_growth_fq"].round(1),
        "c31": d["total_revenue_yoy_growth_fy"].round(1),
        "c32": d["total_revenue_yoy_growth_ttm"].round(1),
        "c33": d["total_revenue_qoq_growth_fq"].round(1),
        "c34": d["total_revenue_cagr_5y"].round(1),
        "c35": d["earnings_per_share_diluted_yoy_growth_fq"].round(1),
        "c36": d["operating_margin_ttm"].round(1),
        "c37": d["return_on_invested_capital"].round(1),
        "c38": d["price_sales_ratio"].round(2),
        "c39": d["debt_to_equity"].round(2),
        "c40": d["price_earnings_growth_ttm"].round(2),
        "c41": d["Perf.YTD"].round(1),
        "c42": d["price_52_week_high"].round(2),
        "c43": d["price_52_week_low"].round(2),
        "c44": d["pos52"].round(0),
        "c45": d["Perf.Y"].round(1),
        "c46": d["inflow"].round(2) if "inflow" in d else None,
        "c47": d["score"].round(1),
        "c48": d["vwap_dev"].round(2),
        "c49": d["float_turn"].round(2),
        "c50": d["float_shares_percent_current"].round(1),
        "c51": d["m_ratio"].round(2) if "m_ratio" in d else None,
        "c52": d["m_days"].round(1) if "m_days" in d else None,
        "c53": d["m_buy_chg"] if "m_buy_chg" in d else None,
        "c54": d["s_pct"].round(2) if "s_pct" in d else None,
        "c55": d["s_chg"].round(2) if "s_chg" in d else None,
        "c56": d["kr_fd"],
        "c57": (d["kr_f5"] / 1000).round(0),
        "c58": d["kr_fr"].round(2),
        "c59": d["kr_od"],
        "c60": (d["kr_o5"] / 1000).round(0),
        "c61": (d["kr_i5"] / 1000).round(0),
        "c62": d["us_sv"].round(1),
        "c63": d["us_svc"].round(1),
        "c64": (d["us_si"] / 1e6).round(1),
        "c65": d["us_dtc"].round(2),
        "c66": d["sig_streak"],
        "c67": d["sig_dropped"],
        "c68": d["s_who"].apply(lambda v: v if isinstance(v, list) else None) if "s_who" in d else None,
        "c69": d["gy_rate"].round(2) if "gy_rate" in d else None,
        "c70": d["gy_pct"].round(1) if "gy_pct" in d else None,
        # 포지션 계산기·테크니컬 레벨 (71~82)
        "c71": _rnum(d, "ATR"), "c72": _rnum(d, "SMA50"),
        "c73": _rnum(d, "BB.upper"), "c74": _rnum(d, "BB.lower"),
        "c75": _rnum(d, "ADX", 1), "c76": _rnum(d, "Stoch.K", 1), "c77": _rnum(d, "Stoch.D", 1),
        "c78": _rnum(d, "Ichimoku.BLine"), "c79": _rnum(d, "Ichimoku.CLine"),
        "c80": _rnum(d, "Ichimoku.Lead1"), "c81": _rnum(d, "Ichimoku.Lead2"),
        "c82": _rnum(d, "Pivot.M.Classic.S1"), "c83": _rnum(d, "Pivot.M.Classic.R1"),
        "c84": _rnum(d, "Recommend.All", 2),
        # 멀티 TF 상태 코드 (85~89: 60분·4H·일·주·월) · RS 등급 (90)
        "c85": _rnum(d, "mtf_60", 0), "c86": _rnum(d, "mtf_240", 0), "c87": _rnum(d, "mtf_D", 0),
        "c88": _rnum(d, "mtf_W", 0), "c89": _rnum(d, "mtf_M", 0),
        "c90": _rnum(d, "rs", 0),
        "c91": _rnum(d, "stage", 0),
        "c92": _rnum(d, "earn_d", 0),
        # VCP: 피벗까지 %(음수 = 이미 돌파) · 피벗 · 손절
        "c93": _rnum(d, "vcp_gap", 1), "c94": _rnum(d, "vcp_pivot", 2), "c95": _rnum(d, "vcp_stop", 2),
    })
    out = out.astype(object).where(pd.notna(out), None)
    rows = out.values.tolist()
    for row in rows:
        if row[10] is not None:
            row[10] = int(row[10])
        row[18] = int(row[18])
    return rows


def nav_html(active, lang):
    """언어 유지한 채 시장 이동."""
    return "".join(
        f'<a href="../{k}/index.html" class="{"on" if k == active else ""}">'
        f'{i18n.MARKET_I18N[k][lang]["nav"]}</a>' for k in MARKETS)


def lang_nav(mkey, lang):
    other = "ja" if lang == "ko" else "ko"
    # ko는 /<mkey>/, ja는 /ja/<mkey>/
    href = f"../../{mkey}/index.html" if lang == "ja" else f"../ja/{mkey}/index.html"
    return f'<a href="{href}">{i18n.UI[other]["lang_name"]}</a>'


def biz_text(row_sector, row_industry, krx_products, lang):
    """사업내용: 섹터 · 세부업종 (+ 한국은 KRX 주요제품)."""
    idx = 0 if lang == "ko" else 1
    parts = []
    for raw, table in ((row_sector, i18n.SECTOR), (row_industry, i18n.INDUSTRY)):
        if isinstance(raw, str) and raw.strip():
            parts.append(table.get(raw, (raw, raw))[idx])
    base = " · ".join(parts)
    if isinstance(krx_products, str) and krx_products.strip():
        kp = krx_products.strip()
        kp = kp[:120] + "…" if len(kp) > 120 else kp
        return f"{base} — {kp}" if base else kp
    return base


def build_market(mkey, template, out_dir, generated, indices=None):
    """시장 데이터를 1회 수집해 ko/ja 두 페이지를 생성."""
    mc = MARKETS[mkey]
    df = fetch_tv(mkey)
    master = master_jp() if mkey == "jp" else master_kr() if mkey == "kr" else None

    df["code"] = df["name"].astype(str)
    if master is not None:
        df = df.merge(master, on="code", how="left")
        df["disp_name"] = df["m_name"].fillna(df["description"])
        df["segment_final"] = df["m_segment"].fillna("기타")
        df["krx_products"] = df["m_biz"]
    else:
        df["disp_name"] = df["description"]
        df["segment_final"] = "—"
        df["krx_products"] = None
    if mkey == "us":
        df["segment_final"] = df["exchange"]

    src = "TradingView"
    if mkey == "kr":
        df, src = apply_realtime_kr(df)

    inflow, in_streak, in_days = compute_inflow(mkey)
    df["inflow"] = df["code"].map(inflow)
    df["sig_inflow"] = df["code"].map(in_streak).fillna(False).astype(bool)

    sup, sup_meta = load_supply(mkey)
    if mkey == "kr":
        for skey, dst in [("f_net5", "kr_f5"), ("f_days", "kr_fd"), ("f_ratio", "kr_fr"),
                         ("o_net5", "kr_o5"), ("o_days", "kr_od"), ("i_net5", "kr_i5")]:
            df[dst] = pd.to_numeric(df["code"].map(lambda c, s=skey: sup.get(c, {}).get(s)),
                                    errors="coerce")
        if sup:
            print(f"  [kr] 수급: 투자자별 {df['kr_fd'].notna().sum()}종목 ({sup_meta.get('asof')})")
    else:
        for dst in ("kr_f5", "kr_fd", "kr_fr", "kr_o5", "kr_od", "kr_i5"):
            df[dst] = float("nan")

    if mkey == "us":
        for skey, dst in [("sv_pct", "us_sv"), ("sv_chg", "us_svc"),
                         ("si_shares", "us_si"), ("si_days", "us_dtc")]:
            df[dst] = pd.to_numeric(df["code"].map(lambda c, s=skey: sup.get(c, {}).get(s)),
                                    errors="coerce")
        if sup:
            print(f"  [us] 수급: 공매도비중 {df['us_sv'].notna().sum()}종목 "
                  f"({sup_meta.get('finra_asof')}) / SI {df['us_si'].notna().sum()}종목")
    else:
        for dst in ("us_sv", "us_svc", "us_si", "us_dtc"):
            df[dst] = float("nan")

    df["m_ratio"] = df["code"].map(lambda c: sup.get(c, {}).get("m_ratio"))
    df["m_sell"] = df["code"].map(lambda c: sup.get(c, {}).get("m_sell"))
    df["s_who"] = df["code"].map(lambda c: sup.get(c, {}).get("s_who"))       # 공개 숏 기관 상위 5
    df["gy_rate"] = pd.to_numeric(df["code"].map(lambda c: sup.get(c, {}).get("gy_rate")), errors="coerce")
    # 역일보 연율 부담(%) = 품대료(엔/주·일) ÷ 주가 × 365 — 숏 보유 비용의 체감치
    df["gy_pct"] = (df["gy_rate"] / pd.to_numeric(df["close"], errors="coerce") * 365 * 100).where(df["gy_rate"] > 0)
    df["m_buy"] = df["code"].map(lambda c: sup.get(c, {}).get("m_buy"))
    df["m_buy_chg"] = df["code"].map(lambda c: sup.get(c, {}).get("m_buy_chg"))
    df["s_pct"] = df["code"].map(lambda c: sup.get(c, {}).get("s_pct"))
    df["s_chg"] = df["code"].map(lambda c: sup.get(c, {}).get("s_chg"))
    # 신용매수잔고 부담일수 = 매수잔고 ÷ 10일 평균 거래량 (며칠치 거래량이 물려 있나)
    if "average_volume_10d_calc" in df:
        av = pd.to_numeric(df["average_volume_10d_calc"], errors="coerce")
        df["m_days"] = (pd.to_numeric(df["m_buy"], errors="coerce") / av).where(av > 0)
    else:
        df["m_days"] = float("nan")
    for c in ("m_ratio", "m_sell", "m_buy", "m_buy_chg", "s_pct", "s_chg"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if sup and mkey == "jp":
        print(f"  [{mkey}] 수급: 신용잔고 {df['m_ratio'].notna().sum()}종목 "
              f"({sup_meta.get('margin_asof')}) / 공매도 {df['s_pct'].notna().sum()}종목 ({sup_meta.get('short_asof')})")

    df = compute_signals(df)
    df = compute_mtf(df)
    df = compute_rs(df)
    df = compute_trend_template(df, mkey)
    df = load_vcp(df, mkey, out_dir)

    streaks, n_hist = compute_streaks(mkey, SIG_KEYS)
    def _streak_str(row):
        parts = []
        for i, k in enumerate(SIG_KEYS):
            if bool(row.get(k, False)):
                prev = streaks.get(str(row["code"]), {}).get(k, 0)
                parts.append(f"{i}:{prev + 1}")
        return ",".join(parts)
    df["sig_streak"] = df.apply(_streak_str, axis=1)
    # 이탈: 어제는 켜져 있었는데 오늘 꺼진 시그널 개수
    def _dropped(row):
        prev = streaks.get(str(row["code"]), {})
        return sum(1 for k in prev if not bool(row.get(k, False)))
    df["sig_dropped"] = df.apply(_dropped, axis=1)
    if n_hist:
        n_new = sum(1 for s in df["sig_streak"] if s and all(x.endswith(":1") for x in s.split(",")))
        print(f"  [{mkey}] 신호 지속성: 스냅샷 {n_hist}일 기준 · 오늘 신규 진입 {n_new}종목")

    dis = fetch_tdnet(df["code"].tolist()) if mkey == "jp" else None
    profiles = load_profiles(mkey)
    if profiles is not None:
        page_dir_common = out_dir / mkey
        page_dir_common.mkdir(parents=True, exist_ok=True)
        (page_dir_common / "profiles.json").write_text(
            json.dumps(profiles, ensure_ascii=False), encoding="utf-8")
        filled = sum(1 for v in profiles.values() if v.get("d"))
        print(f"  [{mkey}] 프로필 캐시 배포: {len(profiles)}건 (서술 {filled})")

    # ── 미니 차트용 종가 시계열 (상세 영역, 펼칠 때만 로드) ──
    #   트레이딩뷰 위젯은 TSE·KRX 임베드가 막혀 있어 history 스냅샷으로 직접 그린다.
    try:
        import glob
        files = histfmt.trading_files(BASE / "history" / mkey, SPARK_DAYS)
        dates, series = [], {}
        for i, f in enumerate(files):
            try:
                h = pd.read_csv(f, compression="gzip", usecols=["code", "close"], dtype={"code": str})
            except Exception:
                continue
            dates.append(Path(f).name[:10])
            j = len(dates) - 1
            for c, v in zip(h["code"].values, pd.to_numeric(h["close"], errors="coerce").values):
                if v == v:
                    series.setdefault(str(c), {})[j] = float(v)
        n = len(dates)
        packed = {}
        for c, m in series.items():
            arr = [None] * n
            for j, v in m.items():
                arr[j] = v
            arr = _adjust_splits(arr)
            packed[c] = [None if v is None else (round(v, 2) if v < 100 else round(v)) for v in arr]
        (out_dir / mkey).mkdir(parents=True, exist_ok=True)
        (out_dir / mkey / "spark.json").write_text(
            json.dumps({"dates": dates, "d": packed}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"  [{mkey}] 미니차트 시계열: {n}거래일 · {len(packed)}종목")
    except Exception as e:  # noqa: BLE001
        print(f"  [{mkey}] 미니차트 시계열 실패: {type(e).__name__}: {str(e)[:60]}")

    if mkey in CONFIG["HISTORY_MARKETS"]:
        hist = BASE / "history" / mkey
        hist.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(JST).strftime("%Y-%m-%d")
        # 저장용으로 줄인다(안 읽는 열 제외 + 자릿수 반올림) — 규칙은 histfmt.py. 실패하면 예전처럼 통째로 저장.
        # 휴장일이면 저장하지 않는다 — 전 거래일이 하루 더 있는 것처럼 기록되고, 브리프도 같은 날 것이 한 번 더 만들어진다
        last = histfmt.trading_files(hist, 1)
        closed = False
        try:
            closed = bool(last) and histfmt.is_holiday_snapshot(df, pd.read_csv(last[0], dtype={"code": str}, low_memory=False))
        except Exception as e:  # noqa: BLE001 — 판정에 실패하면 저장하는 쪽을 택한다
            print(f"  [{mkey}] 휴장 판정 실패({type(e).__name__}) → 저장 진행")
        try:
            if closed:
                raise InterruptedError
            nbytes, ncols = histfmt.save(df, hist / f"{stamp}.csv.gz")
            print(f"  [{mkey}] 스냅샷 저장: history/{mkey}/{stamp}.csv.gz ({nbytes / 1e6:.2f}MB · {ncols}열)")
        except InterruptedError:
            print(f"  [{mkey}] 휴장일 — {Path(last[0]).name[:10]} 시세와 같아 스냅샷을 저장하지 않음")
        except Exception as e:  # noqa: BLE001
            df.to_csv(hist / f"{stamp}.csv.gz", index=False, encoding="utf-8")
            print(f"  [{mkey}] 스냅샷 저장(줄이기 실패 → 원본 형식): {type(e).__name__}: {str(e)[:80]}")

    for lang in ("ko", "ja"):
        d = df.copy()
        L = i18n.UI[lang]
        ML = i18n.MARKET_I18N[mkey][lang]
        idx = 0 if lang == "ko" else 1

        # 업종 컬럼: 일본은 JPX 33업종(일본어) 유지, 한국어판은 그대로 두되 그 외는 번역
        if mkey == "jp" and "m_sector" in d:
            # JPX 33업종이 없는 종목은 TV 섹터의 '일본어' 명칭으로, 그것도 없으면 その他
            jp_fallback = d["sector"].map(
                lambda v: i18n.SECTOR.get(v, (None, None))[1] if pd.notna(v) else None)
            d["sector_final"] = d["m_sector"].fillna(jp_fallback).fillna("その他")
        else:
            d["sector_final"] = d["sector"].map(
                lambda v: i18n.SECTOR.get(v, (v, v))[idx] if pd.notna(v) and str(v).strip() else None)
            d["sector_final"] = d["sector_final"].fillna("기타" if lang == "ko" else "その他")

        misc = "その他" if (lang == "ja" or mkey == "jp") else "기타"
        vc = d["sector_final"].value_counts()
        rare = set(vc[vc < 3].index)
        if rare:
            d["sector_final"] = d["sector_final"].map(lambda v: misc if v in rare else v)

        if lang == "ja":
            d["segment_final"] = d["segment_final"].map(lambda v: i18n.SEG_JA.get(v, v))
            # 한국 종목명은 한글이라 일본어 독자가 읽을 수 없음 → 영문명으로 대체
            if mkey == "kr":
                d["disp_name"] = d["description"].fillna(d["disp_name"])

        kps = d["krx_products"] if lang == "ko" else [None] * len(d)
        d["biz"] = [biz_text(sec, ind, kp, lang) for sec, ind, kp
                    in zip(d["sector"], d["industry"], kps)]

        # 다음 실적 발표까지 남은 거래일 수(음수면 지난 것). 포지션 계산기 갭 경고용
        _ed = pd.to_numeric(d.get("earnings_release_next_date"), errors="coerce")
        _now = pd.Timestamp.now(tz="Asia/Tokyo").tz_localize(None).normalize()
        d["earn_d"] = ((pd.to_datetime(_ed, unit="s", errors="coerce") - _now).dt.days).where(_ed.notna())
        rows = build_rows(d, mc)
        cfg = dict(market=mkey, lang=lang, t=L,
                   turnLabel=ML["turn"], mcapLabel=ML["mcap"], ebitdaLabel=ML["ebitda"],
                   minOptions=i18n.min_options(mkey, lang), defaultMin=mc["default_min"],
                   segments=ML["segs"], allLabel=i18n.ALL_LABEL[lang],
                   usPrice=mc["us_price"])
        dis_payload = "null"
        if dis is not None:
            dis_payload = json.dumps({**dis, "kws": L["kw_labels"]},
                                     ensure_ascii=False).replace("</", "<" + chr(92) + "/")
        prof_url = ""
        if profiles is not None:
            prof_url = "profiles.json" if lang == "ko" else f"../../{mkey}/profiles.json"
        # 대시보드는 별도 사이트(github.io/dashboard). 일본어판은 index_ja.html로 연결
        dash_url = ("https://ocw-1027.github.io/dashboard/"
                    if lang == "ko" else "https://ocw-1027.github.io/dashboard/index_ja.html")
        study_url = ("https://ocw-1027.github.io/investment-study/"
                     if lang == "ko" else "https://ocw-1027.github.io/investment-study/jp.html")
        # 일본어 화면에서는 마켓 지표도 일본어로 열리게 ?lang=ja 를 붙인다
        macro_url = ("https://daiji-data.streamlit.app/"
                     if lang == "ko" else "https://daiji-data.streamlit.app/?lang=ja")
        def _nl(key):   # 데스크톱은 긴 이름(.lf), 모바일은 짧은 이름(.ls)
            return f'<span class="lf">{L[key]}</span><span class="ls">{L[key + "_s"]}</span>'
        extra_nav = (f'<a href="{macro_url}" target="_blank" rel="noopener" '
                     f'class="macro">{_nl("nav_macro")}</a>'
                     f'<a href="{study_url}" target="_blank" rel="noopener" '
                     f'class="study">{_nl("nav_study")}</a>'
                     f'<a href="{dash_url}" target="_blank" rel="noopener" '
                     f'class="dash">{_nl("nav_dash")}</a>'
                     + i18n.btc_link(lang) +
                     f'<a href="../radar/index.html#{mkey}" class="nv radar">{_nl("nav_radar")}</a>'
                     f'<a href="../ranking/index.html" class="nv rank">{_nl("nav_rank")}</a>'
                     f'<a href="../backtest/index.html" class="nv bt">{_nl("nav_bt")}</a>'
                     f'<a href="../brief/index.html" class="nv brief">{_nl("nav_brief")}</a>')
        html = template
        for k, v in {
            "__HTML_LANG__": lang, "__PAGE_TITLE__": mc["page_title"],
            "__TITLE_HTML__": ML["title"], "__MARKET_LABEL__": ML["label"],
            "__GENERATED__": generated, "__COUNT__": f"{len(rows):,}",
            "__NAV__": nav_html(mkey, lang), "__LANGNAV__": lang_nav(mkey, lang),
            "__META_PRE__": L["meta_pre"], "__META_STOCKS__": L["meta_stocks"],
            "__META_UP__": L["meta_up"], "__META_DN__": L["meta_dn"],
            "__TAB_SHORT__": L["tab_short"], "__TAB_LONG__": L["tab_long"],
            "__TAB_FUND__": L["tab_fund"], "__TAB_ALL__": L["tab_all"],
            "__STRIP_LABEL__": L["strip_label"], "__SEARCH_PH__": L["search_ph"],
            "__PRESET_TECH__": L["preset_tech"], "__PRESET_FIN__": L["preset_fin"],
            "__PRESET_ALL__": L["preset_all"], "__HINT__": L["hint"],
            "__PRESET_GROWTH__": L["preset_growth"], "__TAB_GROWTH__": L["tab_growth"],
            "__PRESET_SUPPLY__": L["preset_supply"], "__TAB_SUP__": L["tab_sup"], "__TAB_MINE__": L["tab_mine"],
            "__STAR_EXP__": L["star_exp"], "__STAR_IMP__": L["star_imp"],
            "__LINK_COPY__": L["link_copy"], "__DETAIL_HINT__": L["detail_hint"],
            "__PREV__": L["prev"], "__NEXT__": L["next"],
            "__WL_ALL__": L["wl_all"], "__WL_CLEAR__": L["wl_clear"],
            "__WL_DL__": L["wl_dl"], "__WL_HINT__": L["wl_hint"],
            "__DELAY__": L["delay"], "__DELAY_TIP__": L["delay_tip"],
            "__TAB_DIS__": L["tab_dis"], "__DIS_NONE__": L["dis_none"],
            "__DIS_ALL__": L["dis_all"], "__EXTRA_NAV__": extra_nav,
            "__FOOT_TOGGLE__": L["foot_toggle"],
            "__FOOTER__": L["foot"].format(credit=(" / Naver(실시간)" if src == "Naver" else "") + mc["data_credit"]),
        }.items():
            html = html.replace(k, v)
        idx_l = 0 if lang == "ko" else 1
        cfg["help"] = {k: v[idx_l] for k, v in i18n.HELP.items()}
        cfg["helpSig"] = {k: v[idx_l] for k, v in i18n.HELP_SIG.items()}
        cfg["market"] = mkey
        # 포지션 계산기 기대값용: 시그널별 +5일 승률 (backtest.py 산출물)
        try:
            _bt = json.loads((out_dir / "backtest" / "results.json").read_text(encoding="utf-8"))
            _sig = (_bt.get(mkey) or {}).get("signals") or {}
            cfg["win5"] = {k: {"win": v["5"]["win"], "avg": v["5"]["avg"], "n": v["5"]["n"]}
                           for k, v in _sig.items() if isinstance(v.get("5"), dict) and v["5"].get("n", 0) >= 20}
        except Exception:
            cfg["win5"] = {}
        cfg["today"] = datetime.now(JST).strftime("%Y-%m-%d")
        # 데이터 신선도: 소스별 기준시각 (화면 상단 패널용)
        _fresh = {"price": generated}
        if mkey == "jp":
            _fresh["margin"] = sup_meta.get("margin_asof")
            _fresh["short"] = sup_meta.get("short_asof")
            _fresh["premium"] = sup_meta.get("premium_asof")
        elif mkey == "kr":
            _fresh["investor"] = (sup_meta.get("asof") or "")[:10]
        elif mkey == "us":
            _fresh["finra"] = sup_meta.get("finra_asof")
            _fresh["si"] = sup_meta.get("si_asof")
        cfg["fresh"] = {k: v for k, v in _fresh.items() if v}
        cfg["regime"] = compute_regime(d, mkey)
        cfg["profilesUrl"] = prof_url
        cfg["sparkUrl"] = "spark.json" if lang == "ko" else f"../../{mkey}/spark.json"
        cfg["bizLoading"] = L["biz_loading"]
        cfg["bizNone"] = L["biz_none"]
        idx_payload = json.dumps(
            [[(x[0] if lang == "ko" else x[1]), x[2], x[3], x[4], x[5]] for x in (indices or [])],
            ensure_ascii=False)
        html = html.replace("__INDICES__", idx_payload)
        html = html.replace("__BTC_CSS__", i18n.BTC_CSS).replace("__BTC_JS__", i18n.BTC_JS)
        html = html.replace("__DIS__", dis_payload)
        html = html.replace("__CFG__", json.dumps(cfg, ensure_ascii=False))
        html = html.replace("__DATA__", json.dumps(rows, ensure_ascii=False, separators=(",", ":")))

        page = (out_dir / mkey) if lang == "ko" else (out_dir / "ja" / mkey)
        page.mkdir(parents=True, exist_ok=True)
        (page / "index.html").write_text(html, encoding="utf-8")

    dm = mc["default_min"]
    rows = build_rows(df.assign(sector_final=df["sector"], biz=""), mc)
    n_s = sum(1 for r in rows if r[18] & 0b0000000000111111 and (r[12] or 0) >= dm)
    n_l = sum(1 for r in rows if r[18] & 0b0000001111000000 and (r[12] or 0) >= dm)
    n_f = sum(1 for r in rows if r[18] & 0b0001110000000000 and (r[12] or 0) >= dm)
    n_g = sum(1 for r in rows if r[18] & 0b1110000000000000 and (r[12] or 0) >= dm)
    n_x = sum(1 for r in rows if r[18] & 0b111100000000000000000 and (r[12] or 0) >= dm)
    print(f"  [{mkey}] 완료 — {len(rows)}종목 / 단기 {n_s} / 중장기 {n_l} / "
          f"펀더 {n_f} / 성장 {n_g} / 수급 {n_x} (ko+ja)")


HUB = """<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=jp/index.html"><title>Stock Screener</title></head>
<body style="background:#0f141c;color:#e9eef6;font-family:sans-serif;padding:40px">
<p>이동 중... / 移動中...</p>
<p>한국어: <a href="jp/index.html" style="color:#ffb224">일본</a> ·
<a href="kr/index.html" style="color:#ffb224">한국</a> ·
<a href="us/index.html" style="color:#ffb224">미국</a></p>
<p>日本語: <a href="ja/jp/index.html" style="color:#ffb224">日本</a> ·
<a href="ja/kr/index.html" style="color:#ffb224">韓国</a> ·
<a href="ja/us/index.html" style="color:#ffb224">米国</a></p></body></html>"""


def main():
    print("=" * 60)
    print("Multi-Market Screener v3 실행 (ko/ja)", datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"))
    print("=" * 60)
    template = (BASE / "template.html").read_text(encoding="utf-8")
    out_dir = Path(CONFIG["OUTPUT_DIR"])
    if not out_dir.is_absolute():
        out_dir = BASE / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    generated = datetime.now(JST).strftime("%Y-%m-%d (%a) %H:%M JST")

    indices = fetch_indices()

    for mkey in MARKETS:
        try:
            build_market(mkey, template, out_dir, generated, indices=indices)
        except Exception as e:  # noqa: BLE001
            print(f"  [{mkey}] 페이지 생성 실패: {e}")
            if os.environ.get("GITHUB_ACTIONS") == "true":
                raise

    (out_dir / "index.html").write_text(HUB, encoding="utf-8")
    print(f"\n완료 → {out_dir}")
    if CONFIG["OPEN_BROWSER"]:
        try:
            webbrowser.open((out_dir / "jp" / "index.html").as_uri())
        except Exception:
            pass


if __name__ == "__main__":
    main()
