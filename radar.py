# -*- coding: utf-8 -*-
"""
radar.py — 셋업 레이더 (시장 체력 · 업종 로테이션 · VCP 변동성 수축)
=====================================================================
history/{jp,kr,us}/*.csv.gz 스냅샷만으로 계산해 site/radar/(ja/radar/) 페이지와
site/radar/vcp.json(스크리너가 읽는 피벗·손절)을 만든다. 외부 호출 없음.

공개 도구들의 '방법'을 참고해 직접 구현했다(코드 복사 아님):
- VCP(변동성 수축): 고점에서 시작해 눌림 폭이 차례로 줄어드는지 ZigZag로 재고 피벗·손절을 뽑는다
- RRG(업종 순환): 원조 JdK 공식은 비공개라 '시장 대비 상대강도가 최근 40일 평균보다 몇 % 위인가 / 5일간 변화'로 대신한다
- 분산일(오닐·IBD): 지수 -0.2% 이하 & 거래대금 증가. 25거래일이 지나거나 지수가 그날 종가보다 5% 오르면 소멸

원칙: 화면에 나오는 규칙은 전부 같은 규칙을 과거 날짜마다 적용한 '실측 성적'을 함께 보여 준다.
      2026-12 검증에서 VCP는 시장 대비 우위가 확인되지 않아 스크리너 점수에는 넣지 않는다(SIG_WEIGHT 0).
"""
import glob
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

import histfmt
import i18n

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = Path(__file__).resolve().parent
JST = ZoneInfo("Asia/Tokyo")
OUT = Path(os.environ.get("OUTPUT_DIR", "site"))
if not OUT.is_absolute():
    OUT = BASE / OUT

MIN_VAL = {"jp": 1e8, "kr": 1e9, "us": 5e6}      # 20일 평균 거래대금 하한 (1억엔 / 10억원 / $5M)
MIN_PRICE = {"jp": 100, "kr": 1000, "us": 5}
WARMUP = 40                                      # 판정에 필요한 최소 거래일
HORIZONS = (5, 10, 20)
RRG_AVG, RRG_MOM, RRG_TAIL = 40, 5, 5            # 상대강도 기준 평균(일) / 모멘텀 간격(일) / 꼬리 점 개수
DD_WIN, DD_DROP, DD_GAIN = 25, -0.2, 1.05
COLS = {"c": "close", "h": "high", "l": "low", "v": "volume", "val": "Value.Traded", "s50": "SMA50",
        "s200": "SMA200", "hi": "price_52_week_high", "p3": "Perf.3M", "p6": "Perf.6M", "p12": "Perf.Y",
        "cap": "market_cap_basic"}


# ─────────── 데이터 ───────────
def load_panel(m):
    """스냅샷 → {항목: (날짜 × 종목) 배열}. 휴장일 제거, 액면분할·병합 이전 가격 보정."""
    want = set(COLS.values()) | {"code", "disp_name", "sector", "m_sector", "ticker"}
    days, frames, prev = [], [], None
    for f in sorted(glob.glob(str(BASE / "history" / m / "*.csv.gz"))):
        try:
            d = pd.read_csv(f, compression="gzip", dtype={"code": str}, keep_default_na=False, na_values=[""],
                            usecols=lambda c: c in want, low_memory=False)
        except Exception as e:  # noqa: BLE001
            print(f"  [{m}] {Path(f).name} 읽기 실패: {type(e).__name__}")
            continue
        if "code" not in d or "close" not in d:
            continue
        d = d.dropna(subset=["code", "close"]).drop_duplicates("code").set_index("code")
        if prev is not None:
            if histfmt.is_repeat(d["close"], prev):                # 휴장일
                continue
        prev = d["close"]
        days.append(Path(f).name[:10])
        frames.append(d)
    if not days:
        return None
    codes = pd.Index(sorted(set().union(*[set(d.index) for d in frames])))
    n = len(codes)

    def grid(col):
        return np.vstack([pd.to_numeric(d[col], errors="coerce").reindex(codes).to_numpy(float)
                          if col in d else np.full(n, np.nan) for d in frames])
    X = {k: grid(c) for k, c in COLS.items()}
    X["raw"] = X["c"].copy()                                       # 이동평균·52주고가 비교용 (당일 기준 가격)
    fac, last = np.ones_like(X["c"]), np.full(n, np.nan)
    for t in range(len(days)):                                     # 하루 가격비가 정수배(±8%)면 분할·병합 — backtest.py와 같은 규칙
        r = X["c"][t] / last
        for j in np.where((r >= 1.8) | (r <= 0.56))[0]:
            up = r[j] > 1
            k = round(r[j]) if up else round(1 / r[j])
            if k >= 2 and abs((r[j] / k if up else r[j] * k) - 1) <= 0.08:
                fac[:t, j] *= k if up else 1 / k
        last = np.where(np.isnan(X["c"][t]), last, X["c"][t])
    for k in ("c", "h", "l"):
        X[k] = X[k] * fac
    X["v"] = X["v"] / fac
    p6 = np.where(np.isnan(X["p6"]), X["p3"], X["p6"])
    p12 = np.where(np.isnan(X["p12"]), p6, X["p12"])
    X["rs"] = pd.DataFrame(0.6 * X["p3"] + 0.2 * p6 + 0.2 * p12).rank(axis=1, pct=True).to_numpy() * 98 + 1
    X["val20"] = pd.DataFrame(X["val"]).rolling(20, min_periods=10).mean().to_numpy()

    name, sec, tick = (pd.Series(index=codes, dtype=object) for _ in range(3))
    for d in frames:                                               # 최신 스냅샷 값이 남는다
        for ser, col in ((name, "disp_name"), (sec, "m_sector" if m == "jp" else "sector"), (tick, "ticker")):
            if col in d:
                s = d[col].dropna()
                ser.loc[s.index] = s
    return {"m": m, "days": days, "codes": codes, "X": X, "name": name, "sec": sec, "tick": tick}


# ─────────── 지수·시장 체력 ───────────
def share_weights(P):
    """최신 시총 ÷ 최신 주가 = 고정 주식 수. 우선주·복수 클래스가 회사 전체 시총을 중복으로 갖는 문제를 제거."""
    X = P["X"]
    cap = pd.DataFrame(X["cap"]).ffill().to_numpy()[-1].copy()
    px = pd.DataFrame(X["c"]).ffill().to_numpy()[-1]
    if P["m"] == "kr":                                             # 보통주 코드는 0으로 끝난다
        cap[[not str(c).endswith("0") for c in P["codes"]]] = np.nan
    val = np.nan_to_num(X["val20"][-1])
    seen = {}
    for j in np.argsort(-val):                                     # GOOG/GOOGL 등: 시총이 같으면 거래 많은 쪽만
        if cap[j] == cap[j] and cap[j] > 0:
            if round(cap[j]) in seen:
                cap[j] = np.nan
            else:
                seen[round(cap[j])] = j
    return np.where(px > 0, cap / px, np.nan)


def chain_index(X, sh, mask):
    mv, out = X["c"] * sh, [100.0]
    for t in range(1, len(mv)):
        a, b = mv[t - 1][mask], mv[t][mask]
        g = ~np.isnan(a) & ~np.isnan(b) & (a > 0)
        out.append(out[-1] * (b[g].sum() / a[g].sum() if g.any() else 1.0))
    return np.array(out)


def market_health(P, idx):
    X, T = P["X"], len(P["days"])
    ret = np.r_[0, idx[1:] / idx[:-1] - 1] * 100
    tot = np.nansum(X["val"], axis=1)
    med = pd.Series(tot).rolling(20, min_periods=5).median().bfill().to_numpy()
    short = tot < 0.6 * med                                        # 조기폐장 등 반쪽 거래일은 비교 기준에서 뺀다
    dd = []
    for t in range(1, T):
        p = t - 1
        while p > 0 and short[p]:
            p -= 1
        if ret[t] <= DD_DROP and not short[t] and tot[t] > tot[p]:
            dd.append(t)

    def alive(t):
        return [q for q in dd if t - DD_WIN < q <= t and (q == t or idx[q + 1:t + 1].max() < idx[q] * DD_GAIN)]
    cnt = [len(alive(t)) for t in range(T)]
    ma50 = pd.Series(idx).rolling(50, min_periods=30).mean().to_numpy()
    # 넓이(브레드스): 스크리너 상단 배너(compute_regime)와 같은 정의·같은 기준 — 두 화면의 판정이 엇갈리지 않게 한다
    def above(col, t):
        g = ~np.isnan(X["raw"][t]) & ~np.isnan(X[col][t])
        return float((X["raw"][t][g] > X[col][t][g]).mean() * 100) if g.sum() > 50 else None
    a50, a200 = [above("s50", t) for t in range(T)], [above("s200", t) for t in range(T)]
    gap = (idx[-1] / ma50[-1] - 1) * 100 if ma50[-1] == ma50[-1] else None
    n = cnt[-1]
    why = []                                                       # 화면에 그대로 보여 줄 판정 이유
    if n >= 5:
        why.append("dd")
    if gap is not None and gap < 0:
        why.append("below")
    if (a200[-1] is not None and a200[-1] < 40) or (a50[-1] is not None and a50[-1] < 35):
        why.append("breadth")
    level = min(3, len(why) + 1) if why else 1 if n >= 3 else 0
    k = min(60, T)
    rnd = (lambda a, d=2: [None if v is None or v != v else round(float(v), d) for v in a])
    live = set(alive(T - 1))
    return {"level": level, "dd": n, "dd_avg": round(float(np.mean(cnt[DD_WIN:])), 1) if T > DD_WIN else None,
            "gap50": None if gap is None else round(gap, 1), "a50": None if a50[-1] is None else round(a50[-1], 1),
            "a200": None if a200[-1] is None else round(a200[-1], 1),
            "a200_prev": None if T < 11 or a200[-11] is None else round(a200[-11], 1), "why": why,
            "days": P["days"][-k:], "idx": rnd(idx[-k:]), "ma": rnd(ma50[-k:]),
            "ddx": [t - (T - k) for t in dd if t >= T - k], "live": [t - (T - k) for t in sorted(live) if t >= T - k]}


# ─────────── 업종 로테이션 ───────────
def rotation(P, sh, idx):
    X, sec, T = P["X"], P["sec"].to_numpy(), len(P["days"])
    liq = X["val20"][-1] >= MIN_VAL[P["m"]]
    S, members = {}, {}
    for s in sorted({x for x in sec if isinstance(x, str) and x.strip()}):
        k = sec == s
        if (k & liq & ~np.isnan(sh)).sum() >= 5 and s not in ("Miscellaneous", "その他", "Government"):
            S[s], members[s] = chain_index(X, sh, k), k
    if not S or T < RRG_AVG // 2 + RRG_MOM + 2:
        return [], {}
    D = pd.DataFrame(S)
    R = D.div(idx, axis=0).ewm(span=5, adjust=False).mean()
    x = (R / R.rolling(RRG_AVG, min_periods=RRG_AVG // 2).mean() - 1) * 100
    y = x - x.shift(RRG_MOM)

    def quad(a, b):
        return None if a != a or b != b else (0 if b > 0 else 1) if a > 0 else (3 if b > 0 else 2)   # 0주도 1약화 2부진 3개선
    # 실측: 그날 그 사분면이던 업종이 이후 전체 업종 평균보다 얼마나 더 올랐나
    stats = {}
    for h in HORIZONS:
        f = (D.shift(-h) / D - 1) * 100
        f = f.sub(f.mean(axis=1), axis=0)
        for q in range(4):
            mk = pd.DataFrame({s: [quad(a, b) == q for a, b in zip(x[s], y[s])] for s in D})
            v = f.where(mk).stack().dropna()
            stats.setdefault(q, {})[h] = {"n": int(len(v)), "x": round(float(v.mean()), 2), "w": round(float((v > 0).mean() * 100))} if len(v) else None
    out, p1, p20 = [], T - 6, max(0, T - 21)
    for s in D:
        a, b = x[s].to_numpy(), y[s].to_numpy()
        tail = [[round(float(a[t]), 2), round(float(b[t]), 2)] for t in range(T - 1 - (RRG_TAIL - 1) * 5, T, 5)
                if t >= 0 and a[t] == a[t] and b[t] == b[t]]
        if not tail:
            continue
        k = np.where(members[s] & liq)[0]
        rs = X["rs"][-1][k]
        top = [k[i] for i in np.argsort(-np.nan_to_num(rs))[:3]]
        out.append({"s": s, "q": quad(a[-1], b[-1]), "t": tail, "n": int(len(k)),
                    "w": round(float(D[s].iloc[-1] / D[s].iloc[p1] - 1) * 100, 1),
                    "m": round(float(D[s].iloc[-1] / D[s].iloc[p20] - 1) * 100, 1),
                    "top": [[P["codes"][j], P["name"].iloc[j]] for j in top]})
    order = {3: 0, 0: 1, 1: 2, 2: 3, None: 4}
    out.sort(key=lambda r: (order[r["q"]], -r["t"][-1][1]))
    return out, stats


# ─────────── VCP ───────────
def detect_vcp(h, l, c, v, look=65, min_base=15):
    """끝이 '오늘'인 배열(과거→현재). 베이스 고점 이후 눌림들의 깊이가 차례로 줄었는지 본다."""
    n = len(c)
    if n < WARMUP:
        return None
    a = max(0, n - look)
    i0 = a + int(np.argmax(h[a:]))                                 # 베이스 시작 = 최근 65일 최고가
    if n - 1 - i0 < min_base:
        return None
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    thr = min(max(1.5 * tr[-20:].mean() / c[-1], 0.03), 0.10)      # 되돌림 인정 폭: ATR 1.5배 (3~10%)
    H, L = h[i0:].tolist(), l[i0:].tolist()
    legs, hi, ex, down = [], (0, H[0]), (0, L[0]), True
    for i in range(1, len(H)):
        if down:
            if L[i] < ex[1]:
                ex = (i, L[i])
            elif H[i] >= ex[1] * (1 + thr):
                legs.append((hi, ex))
                down, ex = False, (i, H[i])
        else:
            if H[i] > ex[1]:
                ex = (i, H[i])
            elif L[i] <= ex[1] * (1 - thr):
                hi, down, ex = ex, True, (i, L[i])
    if down:
        legs.append((hi, ex))
    elif len(H) - 1 - ex[0] >= 2:                                  # 마지막 고점 뒤 작게 쉬는 중 = 진행 중인 수축
        j = ex[0] + 1 + int(np.argmin(L[ex[0] + 1:]))
        legs.append((ex, (j, L[j])))
    if len(legs) < 2:
        return None
    dep = [(p[1] - q[1]) / p[1] * 100 for p, q in legs]
    seq = [len(dep) - 1]
    for q in range(len(dep) - 2, -1, -1):                          # 뒤에서부터: 직전 수축의 80% 이하로 줄었을 때만 연결
        if dep[seq[0]] <= dep[q] * 0.8:
            seq.insert(0, q)
        elif dep[q] > dep[seq[0]]:
            break
    base_v = np.nanmean(v[-50:])
    return {"pivot": legs[-1][0][1], "stop": legs[-1][1][1], "top": H[0], "max": max(dep),
            "seq": [dep[i] for i in seq], "base": n - 1 - i0, "dry": float(np.nanmean(v[-7:]) / base_v) if base_v > 0 else None}


def is_setup(s, close):
    if s is None:
        return False
    q = s["seq"]
    return (len(q) >= 2 and 8 <= s["max"] <= 35 and q[0] >= s["max"] * 0.6 and q[-1] <= 12 and q[-1] <= s["max"] * 0.6
            and s["pivot"] >= s["top"] * 0.90 and s["stop"] < close <= s["pivot"] and s["pivot"] / close - 1 <= 0.08)


def scan_vcp(P):
    X, T, m = P["X"], len(P["days"]), P["m"]
    setups, trend = {}, {}
    for t in range(WARMUP, T):
        raw = X["raw"][t]
        with np.errstate(invalid="ignore"):
            ok = ((X["val20"][t] >= MIN_VAL[m]) & (raw >= MIN_PRICE[m]) & (raw > X["s50"][t]) & (X["s50"][t] > X["s200"][t])
                  & (raw >= X["hi"][t] * 0.75) & (X["rs"][t] >= 70))
        trend[t] = np.where(ok)[0]
        setups[t] = {}
        w0 = max(0, t - 89)
        for j in trend[t]:
            cc = X["c"][w0:t + 1, j]
            hh, ll = X["h"][w0:t + 1, j], X["l"][w0:t + 1, j]
            g = ~(np.isnan(cc) | np.isnan(hh) | np.isnan(ll))
            if g.sum() < WARMUP or not g[-1]:
                continue
            s = detect_vcp(hh[g], ll[g], cc[g], X["v"][w0:t + 1, j][g])
            if is_setup(s, X["c"][t, j]):
                setups[t][j] = s
    # 돌파: 직전 5일 안에 셋업이던 종목이 그 피벗을 종가로 처음 넘은 날
    events, seen = [], set()
    for t in range(WARMUP + 1, T):
        for j in {j for u in range(max(WARMUP, t - 5), t) for j in setups[u]}:
            u = max(q for q in range(max(WARMUP, t - 5), t) if j in setups[q])
            s = setups[u][j]
            key = (j, round(s["pivot"], 6))
            if key in seen or not X["c"][t, j] > s["pivot"] or any(X["c"][q, j] > s["pivot"] for q in range(u, t)):
                continue
            seen.add(key)
            bv = np.nanmean(X["v"][max(0, t - 50):t, j])
            events.append({"t": t, "j": j, "s": s, "vr": float(X["v"][t, j] / bv) if bv > 0 else None})
    return setups, trend, events


def vcp_stats(P, setups, trend, events):
    """실측 성적: 시장 대비 = 같은 기간 유동성 하한을 넘는 전 종목 평균을 뺀 값."""
    X, T, m = P["X"], len(P["days"]), P["m"]
    acc = {g: {h: [] for h in HORIZONS} for g in ("setup", "break", "breakv", "trend")}
    for h in HORIZONS:
        for t in range(WARMUP, T - h):
            r = (X["c"][t + h] / X["c"][t] - 1) * 100
            mk = np.nanmean(r[X["val20"][t] >= MIN_VAL[m]])
            acc["setup"][h] += [r[j] - mk for j in setups[t]]
            acc["trend"][h] += list(r[trend[t]] - mk)
            for e in events:
                if e["t"] == t:
                    acc["break"][h].append(r[e["j"]] - mk)
                    if (e["vr"] or 0) >= 1.4:
                        acc["breakv"][h].append(r[e["j"]] - mk)
    out = {}
    for g, by in acc.items():
        out[g] = {}
        for h, v in by.items():
            v = np.array([x for x in v if x == x])
            out[g][h] = {"n": int(len(v)), "x": round(float(v.mean()), 2), "w": round(float((v > 0).mean() * 100))} if len(v) else None
    return out


def px(v):
    return None if v is None or v != v else round(float(v), 4 if v < 1 else 2 if v < 1000 else 1)


def vcp_rows(P, setups, events, quad_of):
    X, T = P["X"], len(P["days"])
    last = T - 1
    picks = {j: (s, 0, None, None) for j, s in setups.get(last, {}).items()}
    for e in events:                                               # 최근 5일 돌파 후 아직 +5% 이내·손절 위
        c = X["c"][last, e["j"]]
        if e["t"] >= last - 4 and e["j"] not in picks and e["s"]["pivot"] < c <= e["s"]["pivot"] * 1.05:
            picks[e["j"]] = (e["s"], 1, last - e["t"], e["vr"])
    rows = []
    for j, (s, st, ago, vr) in picks.items():
        c = X["c"][last, j]
        sp = X["c"][-WARMUP:, j]
        sc = P["sec"].iloc[j]
        rows.append({"c": P["codes"][j], "n": P["name"].iloc[j], "s": sc, "q": quad_of.get(sc), "tk": P["tick"].iloc[j],
                     "rs": int(round(X["rs"][last, j])), "px": px(c), "pv": px(s["pivot"]), "sl": px(s["stop"]),
                     "gap": round((s["pivot"] / c - 1) * 100, 1), "risk": round((1 - s["stop"] / max(c, s["pivot"])) * 100, 1),
                     "seq": [round(v, 1) for v in s["seq"]], "base": s["base"],
                     "dry": None if s["dry"] is None else round(s["dry"], 2), "st": st, "ago": ago,
                     "vr": None if vr is None else round(vr, 1),
                     "sp": [None if v != v else px(v) for v in sp]})
    rows.sort(key=lambda r: (-r["st"], -r["rs"]))
    return rows


def analyze(m):
    P = load_panel(m)
    if P is None:
        return None
    res = {"n_days": len(P["days"]), "asof": P["days"][-1]}
    if res["n_days"] < WARMUP + 2:
        return res
    sh = share_weights(P)
    idx = chain_index(P["X"], sh, ~np.isnan(sh))
    res["mkt"] = market_health(P, idx)
    res["sec"], res["secstat"] = rotation(P, sh, idx)
    setups, trend, events = scan_vcp(P)
    res["vcp"] = vcp_rows(P, setups, events, {r["s"]: r["q"] for r in res["sec"]})
    res["vstat"] = vcp_stats(P, setups, trend, events)
    res["n_trend"] = int(len(trend[len(P["days"]) - 1]))
    return res


# ─────────── 페이지 ───────────
HTML = r"""<!DOCTYPE html><html lang="__LANG__"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__PAGE_TITLE__ — __GEN__</title><style>
:root{--bg:#0f141c;--surface:#171e29;--surface2:#1d2634;--line:#26303f;--text:#e9eef6;
--muted:#8a94a6;--faint:#6b7585;--up:#ff4f5e;--down:#3f8cff;--amber:#ffb224;--teal:#2dd4bf}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:'Pretendard','Malgun Gothic','Yu Gothic UI','Noto Sans JP',sans-serif;
font-size:13px;line-height:1.5;padding:14px 16px 50px;overflow-x:hidden}
.num{font-family:ui-monospace,Consolas,monospace;font-variant-numeric:tabular-nums}
a{color:var(--amber);text-decoration:none}
.topbar{display:flex;align-items:center;gap:9px;margin-bottom:8px;flex-wrap:wrap}
.langbtn{padding:5px 12px;border:1px solid var(--line);border-radius:999px;background:var(--surface);
color:var(--muted);font-weight:600;font-size:12.5px}
.langbtn.last{margin-left:auto;color:var(--text)}
.langbtn.nv{color:var(--nv);border-color:color-mix(in srgb,var(--nv) 45%,transparent);background:var(--surface2)}
.rank{--nv:#fdba74}.bt{--nv:#a5b4fc}.brief{--nv:#f9a8d4}
h1{font-size:18px;font-weight:800;margin-bottom:4px}h1 span{color:var(--amber)}
h2{font-size:15px;font-weight:700;margin:24px 0 3px}
.sub{color:var(--muted);font-size:12px;margin-bottom:9px;max-width:78ch}
.meta{color:var(--muted);font-size:12px;margin-bottom:10px}
.tabs{display:flex;gap:5px;margin:10px 0;flex-wrap:wrap}
.tab{padding:7px 13px;border:1px solid var(--line);border-radius:8px;background:var(--surface);cursor:pointer;
font:inherit;font-weight:600;color:var(--muted)}
.tab.on{color:var(--text);border-color:var(--amber);background:var(--surface2)}
.tab small{color:var(--faint);font-size:11px;font-weight:400}
.box{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.health{display:grid;grid-template-columns:minmax(230px,330px) minmax(0,1fr);gap:18px;align-items:center}
.lv{font-size:21px;font-weight:800}.lv0{color:var(--teal)}.lv1{color:#f5d565}.lv2{color:var(--amber)}.lv3{color:var(--up)}
.facts{margin-top:7px;display:grid;grid-template-columns:auto auto;gap:3px 14px;justify-content:start}
.facts dt{color:var(--muted)}.facts dd{text-align:right}
svg{display:block;max-width:100%;height:auto}
svg text{font-family:inherit;fill:var(--muted);font-size:11px}
.rot{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:14px;align-items:start}
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:10px;-webkit-overflow-scrolling:touch}
table{border-collapse:collapse;width:100%;background:var(--surface)}
th{background:var(--surface2);color:var(--muted);font-size:11.5px;font-weight:600;text-align:right;padding:8px 9px;
border-bottom:1px solid var(--line);white-space:nowrap}
th[data-k]{cursor:pointer}th.on{color:var(--amber)}
th.l,td.l{text-align:left}td{padding:6px 9px;border-bottom:1px solid #1c2431;text-align:right;white-space:nowrap}
tr:last-child td{border-bottom:0}
td svg{max-width:none}
tbody tr[data-s]{cursor:pointer}tbody tr:hover td{background:#1b2433}tr.sel td{background:#243149!important}
.nm{max-width:190px;overflow:hidden;text-overflow:ellipsis;display:block}
.tops{max-width:300px;overflow:hidden;text-overflow:ellipsis;display:block;color:var(--muted)}
.q{font-weight:700}.q0{color:var(--up)}.q1{color:var(--amber)}.q2{color:var(--down)}.q3{color:var(--teal)}
.up{color:var(--up)}.dn{color:var(--down)}.fl{color:var(--muted)}
.brk{color:#2a1f05;background:var(--amber);border-radius:4px;padding:1px 6px;font-weight:700;font-size:11px}
.wait{color:var(--muted);font-size:11.5px}
.perf{margin-top:9px;width:fit-content;max-width:100%}.perf table{width:auto}.perf td{line-height:1.4}.perf td .fl{font-size:11.5px}
.verdict{margin:9px 0 0;color:var(--text);max-width:78ch}.verdict b{color:var(--amber)}
.empty{padding:16px;color:var(--muted)}
footer{margin-top:22px;color:var(--faint);font-size:11.5px;line-height:1.7;max-width:90ch}
@media(max-width:900px){.rot,.health{grid-template-columns:minmax(0,1fr)}}
@media(max-width:760px){body{padding:10px 8px 30px}.hide-m{display:none}td,th{padding:6px 7px}.nm{max-width:112px}
.tab{padding:6px 10px;font-size:12.5px}}
__BTC_CSS__
</style></head><body>
<div class="topbar">
  <a href="__BACK_HREF__">__BACK__</a>
  <a class="langbtn nv rank" href="../ranking/index.html">__RANK__</a>
  <a class="langbtn nv bt" href="../backtest/index.html">__BT__</a>
  <a class="langbtn nv brief" href="../brief/index.html">__BRIEF__</a>
  __BTC_LINK__
  <a class="langbtn last" href="__LANG_HREF__">__OTHER_LANG__</a>
</div>
<h1>__TITLE__</h1>
<div class="meta">__GEN_LABEL__ __GEN__ · __LEAD__</div>
<div class="tabs" id="mt"></div>
<div id="body"></div>
<footer>__FOOTER__</footer>
<script>
const R=__DATA__, T=__T__, SEC=__SEC__;
const ms=Object.keys(R); let mkt=(location.hash||'').slice(1); if(!R[mkt]) mkt=ms[0];
let sel=null, vt='all', sk='', sd=-1;
const $=s=>document.querySelector(s);
const esc=v=>String(v==null?'':v).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const sn=s=>SEC[s]||s||'—';
const pc=(v,d=1)=>v==null?'—':`<span class="${v>0?'up':v<0?'dn':'fl'}">${v>0?'+':''}${v.toFixed(d)}%</span>`;
const pr=v=>v==null?'—':v.toLocaleString(undefined,{minimumFractionDigits:mkt==='us'?2:0,maximumFractionDigits:mkt==='us'?2:v<1000?1:0});
const QC=['var(--up)','var(--amber)','var(--down)','var(--teal)'];
const qn=q=>q==null?'—':`<span class="q q${q}">${T.quads[q]}</span>`;

function healthChart(k){
  const nw=innerWidth<760,W=nw?340:700,H=nw?140:160,L=4,Rr=40,Tp=8,B=20,n=k.days.length,all=k.idx.concat(k.ma).filter(v=>v!=null);
  const lo=Math.min(...all),hi=Math.max(...all),x=i=>L+(W-L-Rr)*i/(n-1),y=v=>Tp+(H-Tp-B)*(1-(v-lo)/((hi-lo)||1));
  const path=a=>{let d='',pen=0;a.forEach((v,i)=>{if(v==null){pen=0;return}d+=(pen?'L':'M')+x(i).toFixed(1)+' '+y(v).toFixed(1);pen=1});return d};
  let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(T.h_chart)}">`;
  s+=`<path d="${path(k.ma)}" fill="none" stroke="#6b7585" stroke-width="1.3" stroke-dasharray="4 3"/>`;
  s+=`<path d="${path(k.idx)}" fill="none" stroke="#e9eef6" stroke-width="1.8"/>`;
  k.ddx.forEach(i=>{const on=k.live.includes(i);s+=`<circle cx="${x(i).toFixed(1)}" cy="${y(k.idx[i]).toFixed(1)}" r="${on?4:3}" fill="${on?'var(--amber)':'#0f141c'}" stroke="${on?'var(--amber)':'#6b7585'}" stroke-width="1.3"><title>${k.days[i]} ${esc(T.dd)}</title></circle>`});
  s+=`<text x="${x(n-1)+5}" y="${y(k.idx[n-1])+4}" style="fill:#e9eef6">${k.idx[n-1].toFixed(1)}</text>`;
  [0,Math.floor(n/2),n-1].forEach((i,z)=>{s+=`<text x="${x(i)}" y="${H-4}" text-anchor="${['start','middle','end'][z]}">${k.days[i].slice(5)}</text>`});
  return s+'</svg>';
}
function health(M){
  const k=M.mkt; if(!k) return '';
  return `<h2>${T.h_title}</h2><p class="sub">${T.h_sub}</p><div class="box health"><div>
  <div class="lv lv${k.level}">${T.levels[k.level]}</div><div class="fl">${k.why.length?k.why.map(w=>T.why[w]).join(" · "):T.why_none[k.level]}</div>
  <dl class="facts"><dt>${T.f_dd}</dt><dd class="num">${k.dd} <span class="fl">(${T.avg} ${k.dd_avg==null?'—':k.dd_avg})</span></dd>
  <dt>${T.f_gap}</dt><dd class="num">${pc(k.gap50)}</dd>
  <dt>${T.f_a200}</dt><dd class="num">${k.a200==null?'—':k.a200.toFixed(0)+'%'} <span class="fl">(${T.ago} ${k.a200_prev==null?'—':k.a200_prev.toFixed(0)+'%'})</span></dd>
  <dt>${T.f_a50}</dt><dd class="num">${k.a50==null?'—':k.a50.toFixed(0)+'%'}</dd></dl></div>
  <div>${healthChart(k)}<div class="fl" style="font-size:11.5px">${T.h_legend}</div></div></div>`;
}

function rrg(M){
  const nw=innerWidth<760,W=nw?340:560,H=nw?340:440,P=nw?18:30,rows=M.sec; let mx=1,my=1;
  const ax=rows.map(r=>Math.abs(r.t[r.t.length-1][0])).sort((a,b)=>a-b), ay=rows.flatMap(r=>(sel===r.s?r.t:r.t.slice(-1)).map(p=>Math.abs(p[1]))).sort((a,b)=>a-b);
  if(sel) rows.filter(r=>r.s===sel).forEach(r=>r.t.forEach(p=>ax.push(Math.abs(p[0])))),ax.sort((a,b)=>a-b);
  mx=Math.max(1,ax[ax.length-1]*1.12); my=Math.max(1,ay[ay.length-1]*1.15);
  const cl=(v,m)=>Math.max(-m,Math.min(m,v)), x=v=>P+(W-2*P)*(cl(v,mx)+mx)/(2*mx), y=v=>P+(H-2*P)*(my-cl(v,my))/(2*my);
  let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(T.r_title)}">`;
  [[x(0),P,QC[0],0,'end',W-P-6,P+16],[x(0),y(0),QC[1],1,'end',W-P-6,H-P-8],[P,y(0),QC[2],2,'start',P+6,H-P-8],[P,P,QC[3],3,'start',P+6,P+16]].forEach(q=>{
    s+=`<rect x="${q[0]}" y="${q[1]}" width="${(W-2*P)/2}" height="${(H-2*P)/2}" style="fill:${q[2]};opacity:.055"/>`;
    s+=`<text x="${q[5]}" y="${q[6]}" text-anchor="${q[4]}" style="fill:${q[2]};font-weight:700;font-size:13px">${T.quads[q[3]]}</text>`});
  s+=`<line x1="${x(0)}" y1="${P}" x2="${x(0)}" y2="${H-P}" stroke="#3a4658"/><line x1="${P}" y1="${y(0)}" x2="${W-P}" y2="${y(0)}" stroke="#3a4658"/>`;
  s+=`<text x="${W-P}" y="${H-(nw?4:9)}" text-anchor="end">${T.ax_x} →</text><text x="${P}" y="${P-(nw?5:10)}">↑ ${T.ax_y}</text>`;
  const pl=[];
  const ord=[...rows].sort((a,b)=>(a.s===sel)-(b.s===sel));
  ord.forEach(r=>{
    const p=(sel===r.s?r.t:r.t.slice(-2)).map(q=>[x(q[0]),y(q[1])]), e=p[p.length-1], c=QC[r.q]||'#8a94a6', on=sel===r.s, dim=sel&&!on;
    s+=`<g data-s="${esc(r.s)}" style="cursor:pointer;opacity:${dim?.18:1}"><polyline points="${p.map(q=>q.map(v=>v.toFixed(1)).join(',')).join(' ')}" fill="none" style="stroke:${c};stroke-width:${on?2.6:1.2};opacity:${on?1:.45}"/>`;
    if(on) p.slice(0,-1).forEach(q=>{s+=`<circle cx="${q[0]}" cy="${q[1]}" r="2.4" style="fill:${c}"/>`});
    s+=`<circle cx="${e[0].toFixed(1)}" cy="${e[1].toFixed(1)}" r="${on?6:4.4}" style="fill:${c}"/><circle cx="${e[0]}" cy="${e[1]}" r="13" fill="transparent"/><title>${esc(sn(r.s))}</title></g>`;
    pl.push([e,r,on,c]);
  });
  // 이름표: 중심에서 먼 업종부터, 다른 이름표와 겹치면 생략(점·표를 누르면 표시)
  const used=pl.map(o=>[o[0][0]-5,o[0][1]-5,o[0][0]+5,o[0][1]+5]);
  pl.sort((a,b)=>(b[2]-a[2])||(Math.hypot(b[0][0]-x(0),b[0][1]-y(0))-Math.hypot(a[0][0]-x(0),a[0][1]-y(0)))).forEach(o=>{
    if(sel&&!o[2]) return;
    const nm=sn(o[1].s), w=[...nm].reduce((a,ch)=>a+(ch.charCodeAt(0)>255?11.2:6.2),0);
    for(const [dx,dy,an] of [[8,4,0],[-8,4,1],[0,-9,2],[0,17,2]]){
      const x0=an===0?o[0][0]+dx:an===1?o[0][0]+dx-w:o[0][0]-w/2, b=[x0,o[0][1]+dy-10,x0+w,o[0][1]+dy+3];
      if(b[0]<P-24||b[2]>W-2||b[1]<P-6||b[3]>H-P+6) continue;
      if(!o[2]&&used.some(u=>b[0]<u[2]&&b[2]>u[0]&&b[1]<u[3]&&b[3]>u[1])) continue;
      used.push(b); s+=`<text x="${x0.toFixed(1)}" y="${(o[0][1]+dy).toFixed(1)}" style="fill:${o[2]?'#e9eef6':'#b4bccb'};pointer-events:none">${esc(nm)}</text>`; break;
    }
  });
  return s+'</svg>';
}
const cellx=o=>o?`${pc(o.x,2)} <span class="fl">${o.w}%<br>${o.n.toLocaleString()}${T.cases}</span>`:'<span class="fl">—</span>';
function perf(rows,first){
  return `<div class="perf tw"><table><thead><tr><th class="l">${first}</th><th>${T.d5}</th><th>${T.d10}</th><th>${T.d20}</th></tr></thead><tbody>`+
    rows.map(r=>`<tr><td class="l">${r[0]}</td>${[5,10,20].map(h=>`<td class="num">${cellx(r[1]&&r[1][h])}</td>`).join('')}</tr>`).join('')+'</tbody></table></div>';
}
function rotation(M){
  if(!M.sec||!M.sec.length) return '';
  const best=[0,1,2,3].filter(q=>M.secstat[q]&&M.secstat[q][20]).sort((a,b)=>M.secstat[b][20].x-M.secstat[a][20].x)[0];
  return `<h2>${T.r_title}</h2><p class="sub">${T.r_sub}</p><div class="rot"><div class="box" id="rrg">${rrg(M)}</div>
  <div class="tw" style="max-height:460px;overflow-y:auto"><table><thead><tr><th class="l">${T.c_sec}</th><th class="l">${T.c_quad}</th><th>${T.c_w}</th><th>${T.c_m}</th><th class="l">${T.c_top}</th></tr></thead><tbody>`+
  M.sec.map(r=>`<tr data-s="${esc(r.s)}" class="${sel===r.s?'sel':''}"><td class="l">${esc(sn(r.s))}</td><td class="l">${qn(r.q)}</td><td class="num">${pc(r.w)}</td><td class="num">${pc(r.m)}</td><td class="l"><span class="tops">${r.top.map(t=>esc(t[1])).join(' · ')}</span></td></tr>`).join('')+
  `</tbody></table></div></div>
  <p class="verdict">${best==null?'':T.r_verdict.replace('{q}',`<b>${T.quads[best]}</b>`).replace('{x}',pc(M.secstat[best][20].x,2)).replace('{w}',M.secstat[best][20].w)}</p>`+
  perf([3,0,1,2].map(q=>[qn(q),M.secstat[q]]),T.p_sec);
}
function spark(r){
  const W=110,H=30,a=r.sp,v=a.filter(z=>z!=null).concat([r.pv,r.sl]),lo=Math.min(...v),hi=Math.max(...v),y=z=>2+(H-4)*(1-(z-lo)/((hi-lo)||1));
  let d='',pen=0;a.forEach((z,i)=>{if(z==null){pen=0;return}d+=(pen?'L':'M')+(W*i/(a.length-1)).toFixed(1)+' '+y(z).toFixed(1);pen=1});
  return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-hidden="true"><line x1="0" x2="${W}" y1="${y(r.pv)}" y2="${y(r.pv)}" stroke="var(--amber)" stroke-width="1" stroke-dasharray="3 2"/><line x1="0" x2="${W}" y1="${y(r.sl)}" y2="${y(r.sl)}" stroke="var(--down)" stroke-width="1" stroke-dasharray="3 2"/><path d="${d}" fill="none" stroke="#e9eef6" stroke-width="1.4"/></svg>`;
}
const VC=[['c','c_code',1],['n','c_name',1],[0],['s','c_sec',1],['rs','c_rs'],['px','c_px'],['pv','c_pv'],['gap','c_gap'],['sl','c_sl'],['risk','c_risk'],['seq','c_seq',1],['base','c_base'],['dry','c_dry']];
function vcp(M){
  const all=M.vcp||[], nb=all.filter(r=>r.st).length;
  let rows=all.filter(r=>vt==='all'||(vt==='brk'?r.st:!r.st)).filter(r=>!sel||r.s===sel);
  if(sk) rows=[...rows].sort((a,b)=>{const f=r=>sk==='seq'?r.seq[r.seq.length-1]:r[sk],p=f(a),q=f(b);if(p==null)return 1;if(q==null)return -1;return sd*(typeof p==='string'?p.localeCompare(q):p-q)});
  const V=M.vstat, b=V&&V.break[20], ref=V&&V.trend[20];
  const verdict=b?(b.n<30?T.v_few:(b.x>0&&b.w>50&&(!ref||b.x>ref.x))?T.v_good:T.v_none).replace('{x}',pc(b.x,2)).replace('{w}',b.w).replace('{n}',b.n).replace('{r}',ref?pc(ref.x,2):'—'):'';
  return `<h2>${T.v_title}</h2><p class="sub">${T.v_sub}</p>
  <p class="verdict">${verdict}</p>`+(V?perf([[T.g_break,V.break],[T.g_breakv,V.breakv],[T.g_setup,V.setup],[T.g_trend,V.trend]],T.p_vcp):'')+
  `<div class="tabs" id="vt" style="margin-top:14px">${[['all',T.t_all,all.length],['wait',T.t_wait,all.length-nb],['brk',T.t_brk,nb]].map(z=>`<button class="tab ${vt===z[0]?'on':''}" data-v="${z[0]}">${z[1]} <small>${z[2]}</small></button>`).join('')}${sel?`<button class="tab on" data-v="x">${esc(sn(sel))} ✕</button>`:''}</div>
  <div class="tw">`+(rows.length?`<table><thead><tr id="vh"><th class="l">${T.c_st}</th>${VC.map(c=>!c[0]?`<th class="l">${T.c_chart}</th>`:`<th data-k="${c[0]}" class="${c[2]?'l ':''}${sk===c[0]?'on':''}">${T[c[1]]}${sk===c[0]?(sd<0?' ▼':' ▲'):''}</th>`).join('')}</tr></thead><tbody>`+
  rows.map(r=>`<tr><td class="l">${r.st?`<span class="brk">${T.t_brk}</span> <span class="wait">${r.ago?T.dago.replace('{n}',r.ago):T.today}${r.vr!=null?' · '+T.vol+r.vr+'x':''}</span>`:`<span class="wait">${T.t_wait}</span>`}</td>
  <td class="l num"><a href="../${mkt}/index.html?q=${encodeURIComponent(r.c)}">${esc(r.c)}</a></td><td class="l"><span class="nm" title="${esc(r.n)}">${esc(r.n)}</span></td><td>${spark(r)}</td><td class="l">${esc(sn(r.s))}<br>${qn(r.q)}</td>
  <td class="num">${r.rs}</td><td class="num">${pr(r.px)}</td><td class="num">${pr(r.pv)}</td><td class="num">${r.gap>0?'+':''}${r.gap.toFixed(1)}%</td><td class="num">${pr(r.sl)}</td><td class="num">-${r.risk.toFixed(1)}%</td>
  <td class="l num">${r.seq.map(v=>v.toFixed(0)).join(' → ')}%</td><td class="num">${r.base}${T.days}</td><td class="num">${r.dry==null?'—':(r.dry*100).toFixed(0)+'%'}</td></tr>`).join('')+'</tbody></table>'
  :`<div class="empty">${T.v_empty}</div>`)+'</div>';
}
function render(){
  $('#mt').innerHTML=ms.map(m=>`<button class="tab ${m===mkt?'on':''}" data-m="${m}">${T.markets[m]} <small>${R[m].asof||''}</small></button>`).join('');
  const M=R[mkt];
  $('#body').innerHTML=M.mkt?health(M)+rotation(M)+vcp(M):`<div class="box">${T.acc.replace('{n}',M.n_days)}</div>`;
}
document.addEventListener('click',e=>{
  const m=e.target.closest('[data-m]'); if(m){mkt=m.dataset.m;sel=null;vt='all';sk='';history.replaceState(null,'','#'+mkt);return render()}
  const v=e.target.closest('[data-v]'); if(v){v.dataset.v==='x'?sel=null:vt=v.dataset.v;return keep()}
  const h=e.target.closest('#vh [data-k]'); if(h){const k=h.dataset.k;if(sk===k)sd=-sd;else{sk=k;sd=-1}return keep()}
  const s=e.target.closest('[data-s]'); if(s){sel=sel===s.dataset.s?null:s.dataset.s;return keep()}
});
function keep(){const y=scrollY,w=[...document.querySelectorAll('.tw')].map(t=>[t.scrollLeft,t.scrollTop]);render();
  document.querySelectorAll('.tw').forEach((t,i)=>{if(w[i]){t.scrollLeft=w[i][0];t.scrollTop=w[i][1]}});scrollTo(0,y)}
render();
</script>__BTC_JS__
</body></html>"""


def js(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"), default=float).replace("</", "<" + chr(92) + "/")


def main():
    print("=" * 60)
    print("셋업 레이더", datetime.now(JST).strftime("%Y-%m-%d %H:%M JST"))
    print("=" * 60)
    data = {}
    for m in ("jp", "kr", "us"):
        t0 = time.time()
        try:
            r = analyze(m)
        except Exception as e:  # noqa: BLE001 — 한 시장이 실패해도 나머지 페이지는 만든다
            print(f"  [{m}] ★ 계산 실패: {type(e).__name__}: {str(e)[:120]}")
            continue
        if r is None:
            print(f"  [{m}] 스냅샷 없음")
            continue
        data[m] = r
        if "mkt" in r:
            print(f"  [{m}] {r['asof']} · {r['n_days']}거래일 · 분산일 {r['mkt']['dd']} · 업종 {len(r['sec'])} · "
                  f"VCP {len(r['vcp'])}(돌파 {sum(x['st'] for x in r['vcp'])}) · {time.time() - t0:.1f}초")
    if not data:
        print("  ★ 데이터 없음 — 페이지를 만들지 않음")
        return 1
    gen = datetime.now(JST).strftime("%Y-%m-%d %H:%M JST")
    for lang in ("ko", "ja"):
        L, U = i18n.RADAR_UI[lang], i18n.UI[lang]
        html = HTML
        for k, v in {
            "__LANG__": lang, "__PAGE_TITLE__": L["page_title"], "__TITLE__": L["title"], "__LEAD__": L["lead"],
            "__BACK__": L["back"], "__BACK_HREF__": "../jp/index.html", "__OTHER_LANG__": L["other_lang"],
            "__LANG_HREF__": "../ja/radar/index.html" if lang == "ko" else "../../radar/index.html",
            "__GEN_LABEL__": L["gen"], "__GEN__": gen, "__FOOTER__": L["foot"],
            "__RANK__": U["nav_rank"], "__BT__": U["nav_bt"], "__BRIEF__": U["nav_brief"],
            "__BTC_LINK__": i18n.btc_link(lang, "langbtn btc"), "__BTC_CSS__": i18n.BTC_CSS, "__BTC_JS__": i18n.BTC_JS,
        }.items():
            html = html.replace(k, v)
        names = {k: v[0 if lang == "ko" else 1] for k, v in i18n.SECTOR.items()}
        html = html.replace("__SEC__", js(names)).replace("__T__", js(L)).replace("__DATA__", js(data))
        out = (OUT / "radar") if lang == "ko" else (OUT / "ja" / "radar")
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(html, encoding="utf-8")
        print(f"  [{lang}] 완료 → {out}/index.html ({len(html) / 1e3:.0f}KB)")
    # 스크리너(screener.py load_vcp)가 읽는 파일: 종목별 피벗·손절. 대기/돌파는 스크리너가 현재가로 다시 판정한다
    (OUT / "radar" / "vcp.json").write_text(js({m: {"asof": r["asof"], "d": {x["c"]: [x["pv"], x["sl"]] for x in r.get("vcp", [])}}
                                                for m, r in data.items()}), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
