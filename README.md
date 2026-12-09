[README.md](https://github.com/user-attachments/files/36102977/README.md)
# Time Series Diagnostics and Decomposition

## Objective

I examined seasonality, stationarity and structural breaks to understand what retail sales and GDP data can tell me before building a forecasting model.

## Methodology

- I used U.S. retail sales from FRED's RSXFSN series, from 2000 to June 2026, and real GDP from GDPC1 starting in 1960.
- I repaired the retail sales decomposition by running STL on log sales, so growth in sales would not be mistaken for stronger seasonality.
- I included a constant and a trend in both ADF and KPSS when testing log GDP, then tested GDP growth with a constant.
- I used MSTL to separate daily and weekly cycles in simulated hourly electricity demand.
- I used a moving block bootstrap with blocks of 8 quarters and 200 repetitions to measure uncertainty in the log GDP trend.
- I used PELT to find changes in GDP growth and wrote a function to test each period, leaving out periods with fewer than 20 observations.
- I saved the decomposition, stationarity and break-detection functions in `src/decompose.py`.

## Key Findings

The original retail sales decomposition measured seasonal swings in dollars even though those swings grew with the level of sales. Taking logs changed the ratio of the 2025 seasonal swing to the 2000 swing from **2.18 to 0.90**, showing that relative seasonality fell rather than more than doubled.

The original GDP tests did not properly allow for a straight-line trend. With that fixed, the tests still classified log GDP as non-stationary, while GDP growth and the simulated trend-stationary series were classified as stationary. This supported differencing log GDP rather than just removing a line.

MSTL estimated daily and weekly swings of **184.5 MW and 117.9 MW**, compared with true swings of **160 MW and 80 MW**. Some random noise was absorbed into the fitted components, leaving a residual standard deviation of **12.24 MW** rather than **15 MW**.

The moving block bootstrap produced a **90% pointwise band** for the log GDP trend with a mean width of **0.0072 log points**. Resampling blocks kept some of the connection between neighboring quarters.

With a penalty of **2**, PELT found breaks after **1983-10-01** and **2000-01-01**. All three periods were classified as stationary, but their average quarterly growth rates were **0.8585%, 0.8756% and 0.5468%**, with standard deviations of **1.0759, 0.5061 and 1.2380 percentage points**.

I found that passing a stationarity test does not establish that the same growth pattern held throughout the sample. A forecasting model fitted to the whole period could miss changes in average growth and volatility.
