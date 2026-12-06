# covid-economic-trajectories-dashboard
# COVID-19 and Economic Trajectories: Interactive Dashboard


# COVID-19 and Economic Trajectories: Interactive Dashboard

Course project for SDS 3786, University of Ottawa, by Oumar Laouan and Gabka Sobdibé Pebah.

## Summary
An interactive dashboard that compares how economic trajectories differed across 217 countries and territories before and during the pandemic (2018–2022). It is aimed at economics students and analysts.

## Features
Eight panels:
1. Economic evolution over time
2. Deviations from the 2018–2019 baseline
3. World map of indicators
4. Health and economy (reported deaths per million vs GDP growth)
5. Country rankings
6. Economic profiles (K-means groups)
7. Distributions by continent
8. Detailed data table with CSV export

Global filters: continent, country, economic group. Local filters: year, indicator and panel options.

## Findings and limits
- Spearman correlation of -0.349 between reported deaths per million and GDP growth in 2020 (205 countries). This is an association, not proof of causation.
- 161 countries grouped into three clusters with K-means. Silhouette ≈ 0.178 means weak separation, so the groups are exploratory.
- Missing data and incomplete reporting limit some comparisons.

## Data
https://www.kaggle.com/datasets/tanishksharma9905/global-economic-indicators-20102025
https://github.com/owid/covid-19-data

## Built with
google colab (jupyter notebook)

## How to run
1. open google collab add the two files 
2. Run all the cells 
