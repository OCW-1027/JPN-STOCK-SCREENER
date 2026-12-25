# -*- coding: utf-8 -*-
"""
supply_us.py — 미국 수급 데이터 수집
=====================================
① FINRA 일별 공매도 거래량 (CNMSshvol) — 12,000+종목, 매일 갱신, 파일 1개로 전량.
   → 당일 거래량 중 공매도 비중(%). "오늘 얼마나 숏이 걸렸나"를 매일 볼 수 있다.
   미국에만 있는 데이터로, 일본·한국에는 대응물이 없다.

② FINRA Short Interest — 월 2회(15일·말일 결제분) 공시 잔고 + Days to Cover. 파일 1개로 전 종목.
   예전엔 나스닥 API(종목당 1회 호출, 상위 300종목)를 썼지만 GitHub Actions에서 응답이 끊겨
   12월 내내 0종목이었다(si_count=0). 2026-12-25에 FINRA 공식 파일로 교체.

출력: supply/us.json
  {code: {sv_pct, sv_pct_prev, sv_chg, si_shares, si_days}}
    sv_pct       당일 공매도 거래량 비중(%)
    sv_pct_prev  직전 영업일 비중(%)
    sv_chg       증감(%p)
    si_shares    Short Interest 잔고(주)
    si_days      Days to Cover

주의: ①의 sv_pct는 '잔고'가 아니라 '당일 거래 중 숏 비중'이다. 40~60%도 흔하며
      시장조성자의 헤지 물량이 상당수 포함되므로, 높다고 곧 하락 신호는 아니다.
      의미가 있는 건 절대 수준보다 '평소 대비 급변'(sv_chg)이다.
"""
import io
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = Path(__file__).resolve().parent
JST = ZoneInfo("Asia/Tokyo")
ET = ZoneInfo("America/New_York")
UA = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")}
FINRA = "https://cdn.finra.org/equity/regsho/daily/CNMSshvol{d}.txt"
SI_URL = "https://cdn.finra.org/equity/otcmarket/biweekly/shrt{d}.csv"


def finra_day(d):
    """하루치 FINRA 파일 → {symbol: (short, total)}."""
    r = requests.get(FINRA.format(d=d), headers=UA, timeout=40)
    if r.status_code != 200 or len(r.content) < 10000:
        return None
    df = pd.read_csv(io.StringIO(r.text), sep="|")
    df = df[df["Symbol"].notna() & df["TotalVolume"].notna()]
    df = df[df["TotalVolume"] > 0]
    return dict(zip(df["Symbol"].astype(str),
                    zip(df["ShortVolume"].astype(float), df["TotalVolume"].astype(float))))


def fetch_finra():
    """최근 영업일 2개를 받아 당일 비중과 증감을 계산."""
    days, d = [], datetime.now(ET)
    while len(days) < 6:
        if d.weekday() < 5:
            days.append(d.strftime("%Y%m%d"))
        d -= timedelta(days=1)

    got = []
    for day in days:
        m = finra_day(day)
        if m:
            got.append((day, m))
            print(f"  [FINRA] {day} {len(m)}종목")
        if len(got) == 2:
            break
    if not got:
        raise RuntimeError("FINRA 파일 없음")

    cur_day, cur = got[0]
    prev = got[1][1] if len(got) > 1 else {}
    out = {}
    for sym, (s, t) in cur.items():
        pct = round(s / t * 100, 1)
        p = prev.get(sym)
        pp = round(p[0] / p[1] * 100, 1) if p and p[1] else None
        out[sym] = {"sv_pct": pct, "sv_pct_prev": pp,
                    "sv_chg": round(pct - pp, 1) if pp is not None else None}
    return out, cur_day


def si_dates(now, months=3):
    """Short Interest 결제일 후보(최신순): 매월 15일과 말일, 휴일이면 직전 영업일이라 며칠씩 앞으로 훑는다."""
    out, y, m = [], now.year, now.month
    for _ in range(months):
        nxt = datetime(y + (m == 12), m % 12 + 1, 1)
        for end in (nxt - timedelta(days=1), datetime(y, m, 15)):
            out += [end - timedelta(days=k) for k in range(5) if (end - timedelta(days=k)).weekday() < 5]
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return [d for d in out if d.date() < now.date()]


def fetch_short_interest():
    """FINRA 격주 공시 파일 1개로 전 종목 잔고·Days to Cover. (공개 전 날짜는 403)"""
    for d in si_dates(datetime.now(ET).replace(tzinfo=None)):
        r = requests.get(SI_URL.format(d=d.strftime("%Y%m%d")), headers=UA, timeout=60)
        if r.status_code != 200 or len(r.content) < 100000:
            continue
        # 티커 "NA"가 결측으로 바뀌지 않게 빈 칸만 결측으로 읽는다
        df = pd.read_csv(io.StringIO(r.text), sep="|", dtype=str, keep_default_na=False, na_values=[""])
        q = pd.to_numeric(df["currentShortPositionQuantity"], errors="coerce")
        dtc = pd.to_numeric(df["daysToCoverQuantity"], errors="coerce")
        out = {s: {"si_shares": int(a), "si_days": round(float(b), 2) if b == b else None}
               for s, a, b in zip(df["symbolCode"], q, dtc) if isinstance(s, str) and a == a}
        if len(out) < 5000:
            raise RuntimeError(f"Short Interest {len(out)}종목뿐 — 파일 형식 변경 의심")
        print(f"  [FINRA] Short Interest {d:%Y-%m-%d} 결제분 {len(out)}종목")
        return out, d.strftime("%Y-%m-%d")
    raise RuntimeError("최근 3개월 Short Interest 파일 없음 — URL 변경 의심")


def main():
    print("=" * 60)
    print("미국 수급 데이터 수집", datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"))
    print("=" * 60)
    merged, meta = {}, {}

    try:
        sv, day = fetch_finra()
        meta["finra_asof"] = f"{day[:4]}-{day[4:6]}-{day[6:]}"
        for k, v in sv.items():
            merged.setdefault(k, {}).update(v)
    except Exception as e:  # noqa: BLE001
        print(f"  [FINRA] 실패: {type(e).__name__}: {str(e)[:80]}")

    try:
        si, meta["si_asof"] = fetch_short_interest()
        if not merged:                       # 당일 비중(FINRA 일별)이 실패한 날
            merged = {k: {} for k in si}
        n = 0
        for k, v in si.items():              # 장외 종목까지 2만여 개라, 이미 있는 종목에만 붙인다(파일 크기)
            if k in merged:
                merged[k].update(v)
                n += 1
        meta["si_count"] = n
    except Exception as e:  # noqa: BLE001
        print(f"  [Short Interest] ★ 실패: {type(e).__name__}: {str(e)[:80]}")

    if not merged:
        print("  수집 0건 — 기존 파일 유지")
        return
    meta["asof"] = datetime.now(JST).strftime("%Y-%m-%d %H:%M JST")
    out = BASE / "supply"
    out.mkdir(exist_ok=True)
    (out / "us.json").write_text(json.dumps({"meta": meta, "data": merged}, ensure_ascii=False),
                                 encoding="utf-8")
    print(f"  완료 → supply/us.json ({len(merged)}종목)")


if __name__ == "__main__":
    main()
