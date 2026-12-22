# Fact sheet (excluded from DataHub sync)
Births 2025: 585,396. Lower years: 1838-1849, 1933 (580,413), 1941 (579,091), 1976 (584,270), 1977 (569,259); so fewest since 1977 (ONS's own chart says the same). Record 957,782 (1920), +38.3% on 1919 (692,438), the largest yearly rise; 2025 is 38.9% below it. Since 1920 the highest are 1947 (881,026) and 1964 (875,972).
Total fertility rate 2025: 1.39, lowest since 1938. Peak 2.93 (1964). 1972 2.17, 1973 2.00: last year at 2.08 or more is 1972 (before that also below in 1938-1943 and 1945). 2001 1.63; 2010 1.94; 2010 to 2025 -28.4%. New low in 2022 (1.49), 2023 (1.42), 2024 (1.41), 2025 (1.39); 2021 (1.55) was above 2020 (1.53).
Average age of mother 2025: 31.1, highest since 1938; low 26.4 (1973, 1974, 1975).
Outside marriage: 4.0% (1900), 51.3% (2021), 51.4% (2022), 49.5% (2023), 47.6% (2024), 46.8% (2025); over half only in 2021 and 2022. More boys than girls in every year (1,032 to 1,065 per 1,000).

Joins and checks, 22 December 2026:
- 2023 on uses the row "ENGLAND, WALES AND ELSEWHERE". ONS note 3 (2025 workbook): it "correspond[s] to figures published at the national level". The row "ENGLAND AND WALES" is 126 to 137 births lower.
- All 188 yearly totals match the data behind Figure 1 of ONS's 2025 (final rates) bulletin, https://www.ons.gov.uk/visualisations/dvc3620/fig01/datadownload.xlsx.
- 2023 fertility rate: 1.44 first published, 1.42 revised (2024 refreshed-populations bulletin). 2022 stayed at 1.49. No revised general fertility or crude birth rate found for 2022 and 2023.
- In 1942 ONS's rates by age add up to 1.995 against its printed 1.94; the printed rate fits the general fertility rate, so the fault looks to be in the age table, which we don't publish.
- The build also ran cleanly on the May 2026 version of the 2025 workbook, which has provisional rates.
Not from the data: replacement level 2.08 (ONS user guide, glossary); 1874 Act, section 1 (legislation.gov.uk), in force from 1 January 1875; under-registration (Glass, Population Studies 5(1), 1951; title checked, full text not read).

```
python3 -c "
import csv
a=[{k:(float(v) if v and k!='source' else v) for k,v in r.items()} for r in csv.DictReader(open('data/births.csv'))]
Y={int(r['year']):r for r in a}; n=max(Y)
def last(k,test): return [y for y in Y if Y[y][k]!='' and test(Y[y][k])]
print('newest',Y[n])
print('fewer births than newest:',last('births',lambda v:v<Y[n]['births']))
print('most births:',sorted(((r['births'],int(r['year'])) for r in a),reverse=True)[:6]); print('after 1920:',sorted(((r['births'],int(r['year'])) for r in a if r['year']>1920),reverse=True)[:5])
d=sorted((round(100*(Y[y]['births']/Y[y-1]['births']-1),1),y) for y in Y if y-1 in Y); print('biggest yearly changes %',d[:5],d[-5:])
for k in ('total_fertility_rate','general_fertility_rate','crude_birth_rate','mean_age_of_mother','outside_marriage_share','boys_per_1000_girls'):
    s=sorted((r[k],int(r['year'])) for r in a if r[k]!=''); print(k,'low',s[:6],'high',s[-6:])
print('TFR 2.08 or more:',last('total_fertility_rate',lambda v:v>=2.08))
print('half or more outside marriage:',last('outside_marriage_share',lambda v:v>=50),'10%+ from',min(last('outside_marriage_share',lambda v:v>=10)))
print('boys fewer than girls:',[y for y in Y if Y[y]['male_births']<=Y[y]['female_births']])
for y in (1838,1919,1920,1933,1938,1941,1947,1964,1973,1976,1977,2001,2002,2010,2012,2019,2021,2022,2023,2024): print(y,[Y[y][k] for k in ('births','total_fertility_rate','crude_birth_rate','mean_age_of_mother','outside_marriage_share')])
"
```
