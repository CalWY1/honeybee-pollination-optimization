# Data

`sample_stressors.csv` and `sample_colonies.csv` are **synthetic** (generated with a fixed seed) so the
scripts run out of the box. They are not the data used in the paper.

The paper used the USDA NASS *Honey Bee Colonies* reports (Cornell USDA ESMIS, publication `rn301137d`).
To rerun the analysis on real data, export from those reports:

**colonies.csv** – U.S. colonies at the start of each quarter

| quarter | colonies |
|---|---|
| 2015Q1 | ... |

**stressors.csv** – per state and quarter, % of colonies affected by each stressor, plus % lost

| state | quarter | varroa_mites | other_pests_parasites | diseases | pesticides | other | unknown | colonies_lost_pct |
|---|---|---|---|---|---|---|---|---|
