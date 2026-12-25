# -*- coding: utf-8 -*-
"""
histfmt.py — 종가 스냅샷(history/{시장}/날짜.csv.gz) 저장 형식
============================================================
스냅샷은 한 번 커밋하면 git에 영구히 남는다. 2026-12까지는 화면용 데이터프레임을 통째로
(163열 · 소수 17자리) 저장해 하루 약 9MB씩 리포가 불어났다(3개월 600MB).
여기서는 ① 아무도 읽지 않는 열을 빼고 ② 숫자를 '화면에 쓰는 자릿수 + 1'로 반올림해 하루 약 3MB로 줄인다.
검증(2026-12-05): 같은 날 스냅샷을 옛 형식·새 형식으로 각각 읽혔을 때 백테스트 결과 동일, 순위추이 순위 동일,
브리프 후보·순서 동일(상세 숫자는 약 0.5%가 끝자리 ±1).

원칙
- 종가·고가·저가는 그대로(부동소수 잡음만 제거). 백테스트 수익률·휴장일 판정·미니차트가 여기에 달려 있다.
- 주식 수·날짜(유닉스초)·코드형 정수(mtf_*, rs, stage)처럼 값이 전부 정수인 열은 손대지 않는다.
- 나머지 실수는 유효숫자 기준으로 반올림한다. 화면에 쓰는 자릿수보다 한 자리 더 남긴다
  (딱 맞춰 자르면 브리프가 다시 반올림할 때 끝자리가 0.1씩 어긋난다). 규칙에 없는 새 열은 유효숫자 6자리(DEFAULT).
- 읽는 쪽(backtest·ranking·brief·screener)은 고치지 않아도 된다 — 열 이름·파일 형식(csv.gz)은 그대로.

열을 history에서 읽어 쓰게 되면 DROP에 들어 있지 않은지 먼저 확인할 것.
직접 실행:  python histfmt.py FILE.csv.gz          # 변환 결과 크기만 출력 (파일은 그대로)
            python histfmt.py --inplace FILE...    # 그 파일을 새 형식으로 덮어씀
"""
import gzip
import io
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

# 그대로 두는 가격 열 (부동소수 잡음만 제거)
EXACT = {"close", "high", "low", "open", "volume"}

# (정규식, 유효숫자, 최대 소수자리) — 위에서부터 처음 맞는 규칙 적용
RULES = [
    (r"^(Value\.Traded|market_cap_basic)$", 8, 2),                 # 순위추이: 6자리면 근소한 차이의 순위가 뒤바뀐다
    (r"^price_52_week_(high|low)$", 6, 4),
    (r"^(RSI|ADX|Stoch\.[KD])$", 4, 2),                            # 오실레이터: 소수 2자리 (화면 1자리 + 여유 1)
    (r"^(price_earnings.*|price_book.*|price_sales.*|debt_to_equity|relative_volume.*|inflow|"
     r"m_ratio|m_days|us_dtc|gy_rate|Recommend\.All)$", 5, 4),     # 배수·비율
    (r"^(change|gap|ext200|pos52|vwap_dev|float_turn|eqr|gy_pct|s_pct|s_chg|kr_fr|us_sv|us_svc|"
     r"Perf\..*|.*growth.*|.*cagr.*|.*margin.*|return_on_.*|.*yield.*|.*percent.*)$", 5, 3),   # % 값 (화면 1~2자리 + 여유 1)
]
DEFAULT = (6, 4)

# 저장하지 않는 열 — history에서 읽는 코드가 없고, 남긴 열로 다시 계산할 수 있는 것
DROP = {
    "MACD.hist", "MACD.macd", "MACD.signal",      # macd_h(=MACD.hist)와 sig_macd를 남긴다
    "EMA20", "EMA50",                             # mtf_D 계산 재료 (mtf_* 코드를 남긴다)
    "VWAP",                                       # vwap_dev를 남긴다
    "float_shares_outstanding",                   # float_turn·float_shares_percent_current를 남긴다
    "average_volume_10d_calc",                    # volume ÷ relative_volume_10d_calc
    "total_assets", "total_liabilities_fy",       # eqr(자기자본비율)를 남긴다
    "ebitda",
    "name",                                       # code와 같음
    "m_name", "m_segment", "m_biz",               # disp_name·segment_final과 같음
    "vcp_pivot", "vcp_stop", "vcp_gap",           # radar.py가 history로 다시 계산 (sig_vcp는 남긴다)
    "sig_streak",                                 # sig_* 열에서 다시 계산
}


# 휴장일에 저장된 스냅샷(전 거래일을 다시 찍은 것) 판정 기준: 종가가 그대로인 종목의 비율.
# 실제 거래일은 세 시장 모두 0.11 이하, 휴장일은 1.0. 한국은 시간외 시세가 섞여 0.24~0.26까지 내려간다
# (9/19·9/24·12/25가 예전 기준 0.97을 빠져나가 거래일로 잘못 세어지고 있었다).
SAME_DAY = 0.15


def is_repeat(cur, prev):
    """cur·prev: code→종가 Series. 같은 거래일을 다시 저장한 스냅샷이면 True."""
    if prev is None:
        return False
    both = cur.index.intersection(prev.index)
    return len(both) > 100 and float((cur.loc[both] == prev.loc[both]).mean()) > SAME_DAY


def is_holiday_snapshot(df, last):
    """저장 직전 확인용: 지금 시세(df)가 마지막 스냅샷(last)과 같은 거래일인가. 진짜 거래일을 버리면 복구할 수 없으므로
    종가뿐 아니라 등락률까지 같아야 휴장으로 본다 (실측: 거래일 0.17 이하, 휴장일 0.47 이상)."""
    a, b = df.drop_duplicates("code").set_index("code"), last.drop_duplicates("code").set_index("code")
    if not is_repeat(a["close"], b["close"]):
        return False
    both = a.index.intersection(b.index)
    return float(((a.loc[both, "change"] - b.loc[both, "change"]).abs() < 0.3).mean()) > 0.4


_TF = {}


def trading_files(folder, n):
    """폴더의 스냅샷 중 휴장일을 뺀 최근 n거래일 파일 (오래된 것 → 최신). 'N거래일 전'을 셀 때는 반드시 이걸 쓴다."""
    folder = Path(folder)
    if folder not in _TF:
        kept, prev = [], None
        for f in sorted(folder.glob("*.csv.gz"))[-120:]:
            try:
                d = pd.read_csv(f, compression="gzip", usecols=["code", "close"], dtype={"code": str})
            except Exception:
                continue
            c = d.dropna().drop_duplicates("code").set_index("code")["close"]
            if not is_repeat(c, prev):
                kept.append(str(f))
                prev = c
        _TF[folder] = kept
    return _TF[folder][-n:]


def _round(series, sig, maxdec):
    """유효숫자 sig자리로 반올림하되 소수는 maxdec자리까지만. NaN·0·inf는 그대로."""
    x = pd.to_numeric(series, errors="coerce").to_numpy(dtype="float64")
    out = x.copy()
    m = np.isfinite(x) & (x != 0)
    if not m.any():
        return out
    v = x[m]
    mag = np.floor(np.log10(np.abs(v))).astype(int)
    dec = np.minimum(sig - 1 - mag, maxdec)
    r = np.empty_like(v)
    pos = dec >= 0
    # 10의 거듭제곱으로 '나누는' 쪽만 쓴다(곱하면 0.30000000000000004 같은 잡음이 생긴다)
    f = np.power(10.0, np.clip(dec, 0, 15))
    r[pos] = np.round(v[pos] * f[pos]) / f[pos]
    g = np.power(10.0, np.clip(-dec, 0, 22))
    r[~pos] = np.round(v[~pos] / g[~pos]) * g[~pos]
    out[m] = r
    return out


def is_slim(columns):
    """이미 새 형식인지 — 멀티TF 원시 열(…|60 등)이 없으면 새 형식으로 본다."""
    cols = list(columns)
    return not any("|" in c for c in cols) and "MACD.signal" not in cols


def slim(df):
    """저장용으로 줄인 사본을 돌려준다. 원본 df는 건드리지 않는다."""
    drop = set(DROP)
    if "macd_h" not in df.columns:
        drop.discard("MACD.hist")                 # 옛 스냅샷: macd_h가 없으면 원시 값을 남긴다
    if "disp_name" not in df.columns:
        drop.discard("m_name")
    if "segment_final" not in df.columns:
        drop.discard("m_segment")
    if "code" not in df.columns:
        drop.discard("name")
    cols = [c for c in df.columns if c not in drop and "|" not in c]
    d = df[cols].dropna(axis=1, how="all").copy()
    # 영문명(description)은 표시명이 전부 있을 때만 뺀다 (브리프·순위추이의 폴백)
    if "disp_name" in d.columns and "description" in d.columns and d["disp_name"].notna().all():
        d = d.drop(columns=["description"])
    for c in d.columns:
        if d[c].dtype.kind != "f":
            continue
        if c in EXACT:
            d[c] = _round(d[c], 10, 8)            # 부동소수 잡음만 제거 (미국 1달러 미만 종목은 소수 5자리까지 있다)
            continue
        rule = next(((s, m) for p, s, m in RULES if re.match(p, c)), None)
        if rule is None:
            v = d[c].dropna()
            if len(v) and bool((v % 1 == 0).all()):
                continue                          # 주식 수·날짜·코드 등 정수 값은 그대로
            rule = DEFAULT
        d[c] = _round(d[c], *rule)
    return d


def to_bytes(df):
    """gzip(csv) 바이트. mtime=0 으로 같은 내용이면 같은 바이트가 나오게 한다."""
    raw = df.to_csv(index=False).encode("utf-8")
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:
        g.write(raw)
    return buf.getvalue()


def save(df, path):
    """df를 줄여서 path(.csv.gz)에 저장. (바이트 수, 열 수)를 돌려준다."""
    d = slim(df)
    b = to_bytes(d)
    Path(path).write_bytes(b)
    return len(b), d.shape[1]


def main(argv):
    inplace = "--inplace" in argv
    files = [a for a in argv if not a.startswith("--")]
    if not files:
        print(__doc__)
        return 1
    tot0 = tot1 = 0
    for f in files:
        p = Path(f)
        # keep_default_na=False: 미국 티커 "NA"(Nano Labs)가 결측으로 바뀌지 않게 빈 칸만 결측으로 읽는다
        df = pd.read_csv(p, compression="gzip", dtype={"code": str, "name": str},
                         keep_default_na=False, na_values=[""])
        n0 = p.stat().st_size
        d = slim(df)
        b = to_bytes(d)
        if b == p.read_bytes():
            print(f"{f}: 이미 새 형식 ({n0/1e6:.2f}MB, {df.shape[1]}열) — 그대로")
            tot0 += n0
            tot1 += n0
            continue
        if inplace:
            p.write_bytes(b)
        tot0 += n0
        tot1 += len(b)
        print(f"{f}: {n0/1e6:.2f}MB {df.shape[1]}열 → {len(b)/1e6:.2f}MB {d.shape[1]}열"
              + (" (저장)" if inplace else ""))
    print(f"합계 {tot0/1e6:.1f}MB → {tot1/1e6:.1f}MB ({len(files)}개)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
