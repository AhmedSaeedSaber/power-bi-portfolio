# Rossmann data

Source specification: [Rossmann Store Sales on Kaggle](https://www.kaggle.com/competitions/rossmann-store-sales/data), subject to the competition rules. This package includes generated demo data. The schema contains no Rossmann observations.

To use the official data, place `train.csv` and `store.csv` in the same source directory. From the project root, run the following with Node.js 22 or later, then refresh the PBIP. This replaces the prepared extracts in `data`. The Data Mode measure updates from the rebuilt extracts. The supplied PDF and PNG snapshots describe the packaged data and remain static.

```powershell
node tools/prepare.mjs rossmann "C:/path/to/official-rossmann-csv" data
```

To regenerate the demo:

```powershell
node tools/prepare.mjs rossmann demo data
```
