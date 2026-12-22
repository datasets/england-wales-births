"""Download the ONS birth statistics workbooks into archive/.
    python3 scripts/fetch.py        (standard library only)

Finds every yearly birth-registrations workbook (2023 onwards) on its ONS landing page and downloads
them, with the last summary-tables workbook (1838 to 2022) and the data behind Figure 1 of the 2024
bulletin (total fertility rates for 2022 and 2023 as revised in 2025). Each full workbook is about
1 MB. Writes archive/sources.json (URL, bytes, sha256, date).
"""
import datetime, hashlib, json, pathlib, re, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
ONS = "https://www.ons.gov.uk"
SETS = "/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets"
LANDING = f"{ONS}{SETS}/birthsinenglandandwalesbirthregistrations"
FIXED = [
    ("summary-2022.xlsx", f"{ONS}/file?uri={SETS}/birthsummarytables/2022/birthssummary2022refreshedpopulations.xlsx"),
    ("revised-fertility-2024.xlsx", f"{ONS}/visualisations/dvc3343/fig1wrapper/datadownload.xlsx"),
]


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read()
            time.sleep(3)  # ONS limits the rate of requests
            return body
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(15 * attempt)


links = re.findall(r'href="(/file\?uri=[^"]*birthsinenglandandwalesbirthregistrations/(20\d\d)[^"/]*/[^"/]+\.xlsx)"', get(LANDING).decode("utf-8"))
years = sorted(int(y) for _, y in links)
if not years or years != list(range(2023, years[-1] + 1)):
    raise SystemExit(f"fetch: expected one workbook a year from 2023 on {LANDING}, found {years}")
files = FIXED + sorted((f"registrations-{y}.xlsx", ONS + path) for path, y in links)

meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": []}
ARCHIVE.mkdir(exist_ok=True)
for name, url in files:
    body = get(url)
    if body[:2] != b"PK":
        raise SystemExit(f"fetch: {url}: not an Excel workbook")
    (ARCHIVE / name).write_bytes(body)
    meta["files"].append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    print(f"{name}: {len(body)} bytes")
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
