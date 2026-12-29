import datetime as dt
import json
from http.cookiejar import CookieJar
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen, build_opener, HTTPCookieProcessor
import re

today = dt.datetime.now(dt.timezone(dt.timedelta(hours=5))).date()
codes = ("USD", "KRW", "EUR", "JPY")
official = f"https://cbu.uz/ru/arkhiv-kursov-valyut/json/all/{today}/"
def read(url):
    with urlopen(Request(url, headers={"Accept": "application/json" if url == official else "text/html"}), timeout=12) as res:
        if res.geturl() != url or res.status != 200:
            raise ValueError("Unexpected origin or response")
        return res.read(3000000).decode("utf-8")


def positive(value):
    text = str(value)
    if not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,15})?", text) or Decimal(text) <= 0:
        raise ValueError("Invalid amount")
    return text


def customs():
    # Follow the public exchange-rate menu. Session cookies stay in memory.
    base = "https://notarif.customs.uz/notarif/"
    op = build_opener(HTTPCookieProcessor(CookieJar()))
    headers = {"Referer": base, "X-Requested-With": "XMLHttpRequest"}
    def page(path, data=None):
        req = Request(base + path, data=data, headers=headers if path else {})
        with op.open(req, timeout=12) as response:
            if not response.geturl().startswith(base):
                raise ValueError("Unexpected origin")
            return response.read(3000000)
    page("")
    page("menu/home/pageHome.jsp?x=1", b"")
    headers["Accept"] = "application/json, text/javascript, */*; q=0.01"
    data = json.loads(page("exchangeRateList?lang=OZ"), parse_float=str)
    rows = []
    for code, number in zip(codes, ("840", "410", "978", "392"), strict=True):
        item, = [r for r in data if str(r["id"]) == number]
        if item["dateSet"] != today.strftime("%d.%m.%Y"):
            raise ValueError("Customs publication date mismatch")
        rows.append(dict(Ccy=code, Rate=positive(item["rate"]), Nominal=positive(item["amount"]), Date=item["dateSet"]))
    return rows


def collect():
    try:
        data = json.loads(read(official), parse_float=str)
        sources = [official]
    except (OSError, ValueError):
        data = customs()
        sources = ["https://notarif.customs.uz/notarif/"]
    rows = []
    for code in codes:
        row, = [item for item in data if item["Ccy"] == code]
        date = dt.datetime.strptime(row["Date"], "%d.%m.%Y").date()
        if not 0 <= (today - date).days <= 14:
            raise ValueError("Invalid date")
        rows.append(dict(Ccy=code, Rate=positive(row["Rate"]), Nominal=positive(row["Nominal"]), Date=row["Date"]))
    if len({r["Date"] for r in rows}) != 1:
        raise ValueError("Mixed rates")
    path = Path("daily.json")
    if path.exists():
        last = json.loads(path.read_text())
        if dt.datetime.strptime(last["rows"][0]["Date"], "%d.%m.%Y").date() > date:
            raise ValueError("Older publication")
    path.write_text(json.dumps(dict(date=today.isoformat(), rows=rows, sources=sources), indent=2) + "\n")
    print(today, date, sources)


if __name__ == "__main__":
    collect()
