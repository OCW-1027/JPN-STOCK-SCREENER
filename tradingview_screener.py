"""TradingView 스캐너 최소 클라이언트 (tradingview-screener 패키지 대체).

2026-12-02 PyPI·GitHub에서 tradingview-screener 패키지가 삭제돼 `pip install`이 실패,
daily·brief·profiles·수급 워크플로가 전부 멈췄다. 이 리포가 쓰는 기능은
  Query().set_markets(m).select(...).where(col(a) == v, col(b).isin([...])).limit(n).get_scanner_data()
뿐이라, 같은 인터페이스를 이 파일 하나로 직접 구현한다. 외부 의존은 requests·pandas만.
리포 루트에 있으므로 기존 `from tradingview_screener import Query, col` 이 그대로 이 파일을 읽는다.
"""
import requests
import pandas as pd

URL = "https://scanner.tradingview.com/{market}/scan"
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Origin": "https://www.tradingview.com",
    "Referer": "https://www.tradingview.com/",
}


class Column:
    def __init__(self, name):
        self.name = name

    def _f(self, op, right):
        return {"left": self.name, "operation": op, "right": right}

    def __eq__(self, other):
        return self._f("equal", other)

    def __ne__(self, other):
        return self._f("nequal", other)

    def __gt__(self, other):
        return self._f("greater", other)

    def __ge__(self, other):
        return self._f("egreater", other)

    def __lt__(self, other):
        return self._f("less", other)

    def __le__(self, other):
        return self._f("eless", other)

    def isin(self, values):
        return self._f("in_range", list(values))

    def not_in(self, values):
        return self._f("not_in_range", list(values))

    def between(self, a, b):
        return self._f("in_range", [a, b])

    __hash__ = object.__hash__


def col(name):
    return Column(name)


class Query:
    def __init__(self):
        self.market = "america"
        self.query = {
            "markets": ["america"],
            "symbols": {"query": {"types": []}, "tickers": []},
            "options": {"lang": "en"},
            "columns": ["name", "close", "volume", "market_cap_basic"],
            "filter": [],
            "sort": {"sortBy": "Value.Traded", "sortOrder": "desc"},
            "range": [0, 50],
        }

    def set_markets(self, *markets):
        self.market = markets[0]
        self.query["markets"] = list(markets)
        return self

    def select(self, *columns):
        self.query["columns"] = list(columns)
        return self

    def where(self, *filters):
        self.query["filter"] = list(filters)
        return self

    def order_by(self, column, ascending=True):
        self.query["sort"] = {"sortBy": column, "sortOrder": "asc" if ascending else "desc"}
        return self

    def limit(self, n):
        self.query["range"] = [self.query["range"][0], n]
        return self

    def get_scanner_data(self, timeout=40, **kw):
        r = requests.post(URL.format(market=self.market), json=self.query,
                          headers=HEADERS, timeout=timeout, **kw)
        if r.status_code >= 400:
            # TradingView는 없는 컬럼명 등을 400 + 본문 메시지로 알려 준다 → 로그에 남긴다
            raise requests.HTTPError(f"{r.status_code} {r.text[:300]}", response=r)
        j = r.json()
        cols = self.query["columns"]
        data = j.get("data") or []
        df = pd.DataFrame(([row["s"], *row["d"]] for row in data), columns=["ticker", *cols])
        return j.get("totalCount", len(df)), df
