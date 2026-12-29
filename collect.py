import datetime as dt
import json
import re
from decimal import Decimal
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

today = dt.datetime.now(ZoneInfo("Asia/Tashkent")).date()
url = f"https://cbu.uz/ru/arkhiv-kursov-valyut/json/all/{today}/"
with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=35) as res:
    if res.geturl() != url or res.status != 200:
        raise ValueError("Unexpected origin or response")
    data = json.loads(res.read(1000000), parse_float=str)

def positive(value):
    text = str(value)
    if not re.fullmatch(r"[0-9]{1,15}(?:\.[0-9]{1,15})?", text) or Decimal(text) <= 0:
        raise ValueError("Invalid amount")
    return text

rows = []
for code in ("USD", "KRW", "EUR", "JPY"):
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
path.write_text(json.dumps(dict(date=today.isoformat(), rows=rows), indent=2) + "\n")
print(today, date, len(rows))
