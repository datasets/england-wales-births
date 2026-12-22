About 585,000 babies were born in England and Wales in 2025, fewer than in any year since 1977. The fertility rate is the lowest since records began in 1938: at 2025's birth rates, a woman would have 1.39 children on average. This dataset has births for every year since 1838, by sex and by whether the parents were married, plus fertility rates and the average age of mothers since 1938.

Updated annually, after the Office for National Statistics (ONS) publishes its birth figures (see Upkeep).

## What stands out

- **The record is still 1920.** About 958,000 babies were born that year, just after the First World War, up 38% in a single year. The peaks of 1947 (881,000) and 1964 (876,000) didn't match it.
- **Below replacement level since 1973.** It takes about 2.08 children per woman to keep the population steady without migration. The rate reached 2.93 in 1964, and 1972 was the last year above that line.
- **Down more than a quarter since 2010.** The rate had recovered to 1.94 children per woman by 2010. It has set a new low in each of the last four years.
- **Mothers are the oldest since records began in 1938.** Their average age at birth was 31.1 in 2025, against 26.4 in the mid-1970s.
- **Most babies are born to married parents again.** Births outside marriage were about 4% of the total in 1900 and passed half in 2021 and 2022, but fell back to 47% by 2025.

## Data

### data/births.csv

One row per year since 1838.

- `births`, `male_births`, `female_births`: live births, all babies, boys and girls.
- `boys_per_1000_girls`: boys born for every 1,000 girls. More boys than girls were born in every year.
- `births_within_marriage`, `births_outside_marriage`, `outside_marriage_share`: births by whether the parents were married or in a civil partnership, and the share outside (%). From 1845.
- `total_fertility_rate`: the children a woman would have over her life at that year's birth rates. From 1938, like the other rates below.
- `general_fertility_rate`: births per 1,000 women aged 15 to 44.
- `crude_birth_rate`: births per 1,000 people.
- `mean_age_of_mother`: average age of mothers at childbirth, adjusted for how many women there are of each age.
- `source`: which ONS release the year's births come from.

## Caveats

- **Two ONS series joined at 2023.** ONS stopped its long summary table after 2022, so later years come from each year's birth-registrations workbook. Both count every birth in England and Wales, including 100 to 160 a year to mothers who live elsewhere.
- **Two years of rates use older population figures.** ONS later revised its population estimates for 2022 and 2023 and recalculated the fertility rate, which cut 2023 from 1.44 to 1.42. We use the new figures. We found no revised `general_fertility_rate` or `crude_birth_rate` for those two years, so those are as first published and probably slightly high.
- **Early totals are too low.** Parents had no legal duty to report a birth to the registrar until [an 1874 law](https://www.legislation.gov.uk/ukpga/Vict/37-38/88/enacted) took effect in 1875, and [some births were never recorded](https://doi.org/10.1080/00324728.1951.10416675), especially in the 1840s.
- **England and Wales only.** Scotland and Northern Ireland publish their own figures, so these are not UK totals.

## Source and licence

Source: Office for National Statistics, [Births in England and Wales: summary tables](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets/birthsummarytables) (1838 to 2022), [birth registrations](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/datasets/birthsinenglandandwalesbirthregistrations) (2023 on, and mothers' age for all years) and the data behind Figure 1 of the [2024 bulletin](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/bulletins/birthsummarytablesenglandandwales/2024refreshedpopulations) (revised fertility rates), retrieved 22 December 2026. The workbooks as downloaded are in [`archive/`](https://github.com/datasets/england-wales-births/tree/main/archive). The replacement level of 2.08 is from the ONS [user guide](https://www.ons.gov.uk/peoplepopulationandcommunity/birthsdeathsandmarriages/livebirths/methodologies/userguidetobirthstatistics).

Licence: [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). ONS says: "Most content on this website is subject to Crown copyright protection and is published under the Open Government Licence (OGL)" ([terms](https://www.ons.gov.uk/help/terms-conditions)). Source: Office for National Statistics licensed under the Open Government Licence. The sex ratio and the share outside marriage were calculated by DataHub.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/england-wales-births/blob/main/.github/workflows/update.yml) downloads the workbooks in June, September and October. ONS publishes each year's births in May with provisional rates and final rates in the autumn; the `source` column says when rates are provisional. The build stops if a heading changes, a year is missing, the parts don't add up to the total, or the fertility rate no longer matches ONS's rates by age. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
