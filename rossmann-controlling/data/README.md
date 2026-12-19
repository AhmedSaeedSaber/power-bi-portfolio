# Rossmann data

Attribution. Rossmann Store Sales competition data, Rossmann via Kaggle, 2015. [Official data description](https://www.kaggle.com/competitions/rossmann-store-sales/data)

Use of the data is subject to the [Kaggle competition rules](https://www.kaggle.com/competitions/rossmann-store-sales/rules). The local revision used the original competition `train.csv` and `store.csv` from the [fast.ai teaching archive](https://forums.fast.ai/t/rossmann-data/18372). The download contained a full 1,017,209-row training file and 1,115 store records. CSVs and the imported model cache are excluded from Git.

Place `train.csv` and `store.csv` in the same source directory. From the project root, run the following with Node.js 22 or later, then refresh the PBIP. This replaces the prepared extracts in `data`. The supplied PDF and PNG snapshots describe the reconciled local build.

```powershell
node tools/prepare.mjs rossmann "C:/path/to/official-rossmann-csv" data
```

The plan growth rate is the editable `planGrowthRate` value in [assumptions.json](../tools/assumptions.json). Rebuild the CSVs after changing it. The supplied SQL reconciliation reports the gap against the package’s 8% baseline, so a changed rate will show up in that check.
