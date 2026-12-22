"""Build data/births.csv from the ONS workbooks in archive/.
    python3 scripts/build.py        (standard library only)

One row per year since 1838, joined from two ONS series:
  1838-2022  summary tables, Table 1 (rates from 2012 use population estimates based on the 2021 census)
  2023 on    each year's birth-registrations workbook, Table 1, row "ENGLAND, WALES AND ELSEWHERE".
             That row counts every birth in England and Wales, as the summary tables do. The row
             "ENGLAND AND WALES" leaves out about 130 births a year to mothers who live elsewhere.
Average age of mother comes from Table 11 of the newest workbook, which has every year since 1938.
The total fertility rates for 2022 and 2023 are the revised ones in the data behind Figure 1 of the
2024 bulletin (2023 went from 1.44 to 1.42).

ONS first publishes each year's births in May with provisional rates, then final rates in the autumn;
the `source` column says so when the rates are provisional.

Stops if a heading changes, a year is missing or repeated, boys and girls or inside and outside
marriage don't add up to the total, a repeated figure disagrees between workbooks, or the total
fertility rate doesn't match the rates by age in the newest workbook (which would mean ONS has
revised its rates).
"""
import csv, pathlib, re, zipfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive"
M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
ALL = "England, Wales and Elsewhere"


def stop(msg):
    raise SystemExit(f"build: {msg}")


def sheet(path, name):
    """Rows of one sheet as {row number: {column letter: text}}."""
    with zipfile.ZipFile(path) as z:
        text = ["".join(t.text or "" for t in s.iter(M + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        ids = {s.get("name"): s.get(REL) for s in ET.fromstring(z.read("xl/workbook.xml")).iter(M + "sheet")}
        if name not in ids:
            stop(f"{path.name}: no sheet {name}: {list(ids)}")
        rows = {}
        for c in ET.fromstring(z.read("xl/" + rels[ids[name]].removeprefix("/xl/"))).iter(M + "c"):
            col, row = re.match(r"([A-Z]+)(\d+)", c.get("r")).groups()
            v = c.find(M + "v")
            if c.get("t") == "inlineStr":
                value = "".join(t.text or "" for t in c.iter(M + "t"))
            elif v is None:
                continue
            else:
                value = text[int(v.text)] if c.get("t") == "s" else v.text
            rows.setdefault(int(row), {})[col] = " ".join(value.split())
        return rows


def table(path, name, first, want):
    """Rows below the heading row (the one starting with `first`), keyed by the names in `want`."""
    rows = sheet(path, name)
    top = next((n for n, r in rows.items() if r.get("A") == first), None)
    if top is None:
        stop(f"{path.name} {name}: no heading row starting {first!r}")
    cols = {}
    for key, pattern in want.items():
        hit = [c for c, h in rows[top].items() if re.fullmatch(pattern, h)]
        if len(hit) != 1:
            stop(f"{path.name} {name}: {len(hit)} columns match {pattern!r}: {rows[top]}")
        cols[key] = hit[0]
    return [{k: r.get(c, "") for k, c in cols.items()} for n, r in sorted(rows.items()) if n > top]


def num(v, digits=None):
    """'' for ONS's 'not available', else the number (Excel stores 9.7 as 9.6999999999999993)."""
    if v in ("[x]", ""):
        return ""
    return int(v.replace(",", "")) if digits is None else round(float(v), digits)


COUNTS = {"births": r"Number of live births Total", "male_births": r"Number of live births Male",
          "female_births": r"Number of live births Female",
          "births_within_marriage": r"Number of live births Within marriage or civil partnership",
          "births_outside_marriage": r"Number of live births Outside marriage or civil partnership"}
RATES = {"total_fertility_rate": (r"Total Fertility Rate \(TFR\).*", 2),
         "general_fertility_rate": (r"General Fertility Rate \(GFR\): all live births per 1,000 women aged 15 to 44", 1),
         "crude_birth_rate": (r"Crude Birth Rate \(CBR\): all live births per 1,000 population of all ages", 1)}
rows = {}

# 1838-2022: summary tables
summary = table(ARCHIVE / "summary-2022.xlsx", "Table_1", "Year",
                {"year": "Year", **COUNTS, **{k: p for k, (p, _) in RATES.items()},
                 "ratio": r"Sex ratio: .*", "outside": r"Percentage of live births outside marriage",
                 "age": r"Standardised mean age of mother at childbirth \(years\).*"})
printed = {}
for r in summary:
    y = int(r["year"])
    if y in rows:
        stop(f"summary: {y} listed twice")
    rows[y] = {**{k: num(r[k]) for k in COUNTS}, **{k: num(r[k], d) for k, (_, d) in RATES.items()}, "source": "summary tables"}
    printed[y] = {"ratio": num(r["ratio"]), "outside": num(r["outside"], 1), "age": num(r["age"], 1)}
if sorted(rows) != list(range(1838, 2023)):
    stop("summary: years are not 1838 to 2022")

# 2023 on: one workbook a year
books = {int(p.stem[-4:]): p for p in ARCHIVE.glob("registrations-20??.xlsx")}
last = max(books, default=0)
if sorted(books) != list(range(2023, last + 1)):
    stop(f"registration workbooks not continuous from 2023: {sorted(books)}")
OUTSIDE = ["Sole registrations", "Outside marriage or civil partnership with joint registration same address",
           "Outside marriage or civil partnership with joint registration different addresses"]
for y, path in sorted(books.items()):
    t = table(path, "Table_1", "Area of usual residence Code",
              {"area": "Area of usual residence Name", "sex": "Sex", "reg": "Registration type", "births": "Number of live births",
               "crude_birth_rate": r"(Provisional )?Crude Birth Rate \(CBR\)", "general_fertility_rate": r"(Provisional )?General Fertility Rate \(GFR\)( Ages 15 to 44)?",
               "total_fertility_rate": r"(Provisional )?Total Fertility Rate \(TFR\)( Ages 15 to 44)?"})
    got = {(r["sex"], r["reg"]): r for r in t if r["area"] == ALL.upper()}
    if len(got) != sum(r["area"] == ALL.upper() for r in t):
        stop(f"{y}: repeated national rows")
    every = "All registration types"
    try:
        whole = got["All births", every]
        rows[y] = {"births": num(whole["births"]), "male_births": num(got["Male", every]["births"]),
                   "female_births": num(got["Female", every]["births"]),
                   "births_within_marriage": num(got["All births", "Within marriage or civil partnership"]["births"]),
                   "births_outside_marriage": sum(num(got["All births", o]["births"]) for o in OUTSIDE),
                   **{k: num(whole[k], d) for k, (_, d) in RATES.items()}, "source": f"{y} registrations"}
        if any("Provisional" in h for r in sheet(path, "Table_1").values() for h in r.values()):
            rows[y]["source"] += " (provisional rates)"
    except KeyError as e:
        stop(f"{y}: no national row for {e}")
    if "" in rows[y].values():
        stop(f"{y}: blank value: {rows[y]}")

# Revised total fertility rates for 2022 and 2023, after ONS revised the population estimates in July 2025
revised = {int(r["year"]): r for r in table(ARCHIVE / "revised-fertility-2024.xlsx", "Sheet1", "Year",
           {"year": "Year", "births": "Number of Live Births", "tfr": "Total Fertility Rate"}) if r["year"]}
if sorted(revised) != list(range(1938, 2025)):
    stop("revised rates: years are not 1938 to 2024")
for y, r in revised.items():
    new = num(r["tfr"], 2)
    if num(r["births"]) != rows[y]["births"] or (y not in (2022, 2023) and new != rows[y]["total_fertility_rate"]):
        stop(f"revised rates: {y} disagrees: {r} vs {rows[y]}")
    rows[y]["total_fertility_rate"] = new

# Average age of mother, and the check of births and fertility against the newest workbook's back series
newest = books[last]
ages = {int(r["year"]): num(r["age"], 1) for r in table(newest, "Table_11", "Year",
        {"year": "Year", "area": "Area of usual residence Name", "age": "Standardised mean age of mother All births"}) if r["area"] == ALL}
if sorted(ages) != list(range(1938, last + 1)):
    stop(f"{newest.name} Table_11: years are not 1938 to {last}")
BANDS = ["Under 20", "20 to 24", "25 to 29", "30 to 34", "35 to 39", "40 and over"]
by_age = {}
for r in table(newest, "Table_10", "Year", {"year": "Year", "country": "Country", "parent": "Parent", "age": r"Age group \(years\)",
                                            "rate": r"Age-specific fertility rate( \(mothers aged 15 to 44\).*)?"}):
    if r["country"] == ALL and r["parent"] == "Mother" and r["age"] in BANDS:
        by_age.setdefault(int(r["year"]), {})[r["age"]] = float(r["rate"])
worst = 0
for y in range(1938, last + 1):
    approx = 5 * sum(by_age[y][b] for b in BANDS) / 1000
    gap = abs(approx - rows[y]["total_fertility_rate"])
    worst = max(worst, gap)
    if gap > (0.06 if y < 2012 else 0.025):  # five-year ages are approximate; 1942 is 0.055 out in ONS's own tables
        stop(f"{y}: total fertility rate {rows[y]['total_fertility_rate']} but rates by age give {approx:.3f}")
back = {(int(r["year"]), r["reg"].lower()): num(r["births"]) for r in table(newest, "Table_6", "Year",
        {"year": "Year", "country": "Country", "reg": "Registration type", "mother": r"Age of Mother at birth \(years\)",
         "father": r"Age of Father at birth \(years\)", "births": "Number of Live births"})
        if r["country"] == ALL and r["mother"] == r["father"] == "All ages"}

out = []
for y in sorted(rows):
    r = rows[y]
    if r["male_births"] + r["female_births"] != r["births"]:
        stop(f"{y}: boys and girls don't add up")
    ratio, share = round(1000 * r["male_births"] / r["female_births"]), ""
    if r["births_within_marriage"] != "":
        if r["births_within_marriage"] + r["births_outside_marriage"] != r["births"]:
            stop(f"{y}: inside and outside marriage don't add up")
        share = round(100 * r["births_outside_marriage"] / r["births"], 1)
    elif y > 1844:
        stop(f"{y}: no marriage split")
    if y >= 1938:
        if r["births"] != back.get((y, "all registration types"), back.get((y, "all registrations"))):
            stop(f"{y}: births differ from {newest.name} Table_6")
        if r["births_within_marriage"] != back.get((y, "within marriage or civil partnership"), back.get((y, "within marriage"))):
            stop(f"{y}: births within marriage differ from {newest.name} Table_6")
    p = printed.get(y)
    if p and (abs(p["ratio"] - ratio) > 1 or (share != "" and abs(p["outside"] - share) > 0.11) or p["age"] != ages.get(y, "")):
        stop(f"{y}: sex ratio, marriage share or age differs from the printed one: {p}, {ratio}, {share}, {ages.get(y)}")
    out.append([y, r["births"], r["male_births"], r["female_births"], ratio, r["births_within_marriage"], r["births_outside_marriage"], share,
                *[f"{r[k]:.{d}f}" if r[k] != "" else "" for k, (_, d) in RATES.items()], ages.get(y, ""), r["source"]])

(ROOT / "data").mkdir(exist_ok=True)
with open(ROOT / "data" / "births.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["year", "births", "male_births", "female_births", "boys_per_1000_girls", "births_within_marriage",
                "births_outside_marriage", "outside_marriage_share", *RATES, "mean_age_of_mother", "source"])
    w.writerows(out)
print(f"{len(out)} years to {last}; largest gap between the fertility rate and the rates by age: {worst:.3f}")
