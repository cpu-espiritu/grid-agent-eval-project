# Data

What the data actually looks like. Facts only, checked against `data/grid.duckdb` on 2026-12-22.

- Source: National Grid ESO Carbon Intensity API, https://api.carbonintensity.org.uk
- Coverage: national, half-hourly, 2025-01-01 00:00 to 2025-12-31 23:30 UTC (period start). Regional data is not loaded.
- Timestamps are stored as naive UTC. The UK is on BST from 30 March to 26 October 2025, so those two local days have 46 and 50 half-hours.

## carbon_intensity

One row per half-hour: 17,520 rows, no missing half-hours.

| Column | Type | Notes |
| --- | --- | --- |
| `period_start_utc` | TIMESTAMP | Primary key |
| `period_end_utc` | TIMESTAMP | Always 30 minutes after the start |
| `forecast_gco2_per_kwh` | INTEGER | 20 to 299, null in 43 rows |
| `actual_gco2_per_kwh` | INTEGER | 24 to 293, mean 129.2, no nulls |
| `intensity_index` | VARCHAR | Five bands, no nulls |

| Index | Rows | Observed actual (gCO2/kWh) |
| --- | --- | --- |
| very low | 14 | 24 to 29 |
| low | 6,516 | 30 to 99 |
| moderate | 7,120 | 90 to 179 |
| high | 3,499 | 170 to 249 |
| very high | 371 | 250 to 293 |

The observed ranges overlap for low/moderate and moderate/high, so the index can't be worked out from the actual value alone.

## generation_mix

Long format, one row per half-hour per fuel: 157,446 rows (17,494 half-hours x 9 fuels).

| Column | Type | Notes |
| --- | --- | --- |
| `period_start_utc` | TIMESTAMP | Primary key with `fuel` |
| `period_end_utc` | TIMESTAMP | Always 30 minutes after the start |
| `fuel` | VARCHAR | Nine values, below |
| `percentage` | DOUBLE | Share of generation in that half-hour, 0 to 100, no nulls |

| Fuel | Mean % | Min % | Max % |
| --- | --- | --- | --- |
| wind | 32.10 | 0.6 | 76.0 |
| gas | 28.16 | 3.6 | 72.3 |
| nuclear | 13.29 | 6.8 | 26.6 |
| imports | 12.48 | 0.0 | 33.5 |
| biomass | 7.63 | 0.4 | 17.5 |
| solar | 6.27 | 0.0 | 44.5 |
| hydro | 0.04 | 0.0 | 0.4 |
| coal | 0.00 | 0.0 | 0.0 |
| other | 0.00 | 0.0 | 0.0 |

- Percentages in a half-hour sum to between 99.8 and 100.2.
- 26 half-hours are missing: 2 on 12 January, 15 on 13 January, 2 on 10 August, 6 on 11 August and 1 on 31 December (UTC dates). An inner join with `carbon_intensity` drops them.
