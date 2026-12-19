# 中国卒中数据 / China stroke burden data

This directory stores a small source-linked set of published aggregate statistics used by `/data/` and `/en/data/`. It is not a patient dataset, real-time surveillance feed, or ranking of clinical facilities. All dates refer to the **data year or study period**, not the date the page was refreshed.

| Data slice / 数据范围 | Provenance / 来源 | Reading rule / 阅读提示 |
| --- | --- | --- |
| 全国人数与疾病负担 / National counts and DALYs, 2023 | [JACC: Asia Table 1](https://doi.org/10.1016/j.jacasi.2026.05.005), GBD 2023 | Counts converted from published thousands; incidence, prevalence and deaths are not the same cohort. DALYs measure healthy years lost, not people. |
| 全球比例 / Approximate share of global burden, 2023 | [Global fact sheet Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13327665/) | Divide corresponding China and rounded world totals from GBD 2023. Do not add the percentages together or infer ratios of uncertainties. |
| 长期趋势 / Age-standardized rate changes, 1990–2023 | [China Stroke Statistics 2023, Tables 1–4](https://doi.org/10.1136/svn-2026-005565) | These are relative changes in age-standardized rates, not changes in head count. An interval crossing zero means the direction is uncertain. |
| 城乡粗死亡率 / Crude urban–rural rates, 2021 | [Report Figure 1](https://doi.org/10.1136/svn-2026-005565), National Mortality Surveillance System | Surveillance rates per 100,000, not GBD modeled or age-standardized rates. The chart does not explain the reasons for regional differences. |
| 卒中分型 / Subtype counts, 2023 | [Report results](https://doi.org/10.1136/svn-2026-005565) | Counts rounded by the publication. Divide neither deaths by new cases nor subtype counts by hospital admissions to estimate risk. |
| 康复需求 / Potential rehabilitation need, 2019 | [GBD 2019-based rehabilitation needs study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11904947/) | Modeled number who could benefit, not an estimate of people who accessed or completed treatment. |

The same GBD 2023 model can appear in several publications; these are **not** independent replications. The website exports `data.json` unchanged as a small public aggregate JSON file. Source tables remain linked, not republished wholesale. No further reuse rights are inferred.

### How to expand / 如何扩展
Add the original publication, table or figure, year, population, measurement type, case definition, place, weighting and uncertainty where known. Keep GBD modeled denominators separate from registries, mortality surveillance and hospital admissions. Use a blank or missing status rather than zero where no defensible observation exists. Do not build a province choropleth until measurements have compatible denominators, definitions and coverage. Never contribute any patient-level record.
