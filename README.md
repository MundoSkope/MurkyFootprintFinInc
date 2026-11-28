# Replication package: The Murky Footprint of Financial Access in Development Accounting

Marcus Marktanner (Kennesaw State University) and Renesh Mylapuram

Reproduces Tables 2, 3 and 4 of the letter.

## Contents
- `Murky_Footprint_Replication.ipynb`: step-by-step notebook (executed, with outputs)
- `data/FinAccess2.xlsx`: country-year panel, sheet `Final` (217 economies x 2004-2023; `Sample == 1` marks the 119 countries used). Missing values are coded `..`
- `output/`: Tables 2-4 as CSV, written by the notebook
- `requirements.txt`

## How to run
```
pip install -r requirements.txt
jupyter notebook Murky_Footprint_Replication.ipynb
```
Run all cells. Runtime is under a minute.

## Notes on the data file
- Raw inputs: Y, L, K, hc, capsh (Penn World Table 11.0); ATMs, bank branches, domestic credit (World Development Indicators); account ownership (Global Findex).
- The columns `T, C, H, lny, zATM, zBR, zDC, zAcct, rawX, FAidx` were computed earlier for convenience. The notebook recomputes them from the raw columns and checks that they agree (section 7).
- z-scores are standardized over all available rows of the 119 included countries; the index is re-standardized on the 2,031-row estimation sample.

## Data sources and terms
Penn World Table, World Development Indicators and Global Findex are openly licensed (CC BY 4.0); please cite the original sources (see the letter's Table 1). Check the terms of any underlying IMF Financial Access Survey series before redistributing.
Code: MIT license.

## Use of AI
The code was drafted with the assistance of Claude (Anthropic) and verified by the authors against their gretl results.

## Citation
Marktanner, M. and Mylapuram, R. (2026). The Murky Footprint of Financial Access in Development Accounting. Working paper.
