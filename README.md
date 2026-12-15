# Kenya OCDS Procurement Review

A short **red-flag and data-quality review** of Kenya's public procurement data for 2024, built from the
Open Contracting Data Standard (OCDS) release published by the Kenya Public Procurement Regulatory
Authority (PPRA) and mirrored in the Open Contracting Partnership data registry.

Prepared as a work sample by **Brian Kisala**.

## What it does
- Downloads one year (2024) of Kenya's OCDS data (~59,000 contracting processes).
- Cleans and flattens it with pandas.
- Produces three charts and a set of integrity-red-flag and data-quality statistics.

## Key findings (2024)
- **~KES 198 billion** awarded across ~29,000 contracts.
- The **top 10 suppliers hold ~21%** of all awarded value.
- **~10%** of tenders list one bidder or none.
- Data-quality gaps: **58%** of processes carry no award data, and **48%** record a tender
  start date that falls after its end date.

## Charts
![Awards by procurement method, Kenya 2024](images/chart1_method.png)

![Awarded value by month, Kenya 2024](images/chart2_month.png)

![Top 10 suppliers by awarded value, Kenya 2024](images/chart3_suppliers.png)

## Run it
```bash
pip install -r requirements.txt
python kenya_ocds_review.py
```
The script downloads the dataset on first run and writes `chart1_method.png`,
`chart2_month.png`, and `chart3_suppliers.png`.

## Data source & licence
Kenya PPRA, published to OCDS, via the OCP data registry:
https://data.open-contracting.org/en/publication/147 (CC-BY).
