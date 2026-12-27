# E-commerce Customer Retention & Churn Analysis (Olist)

![Power BI dashboard](dashboard/dashboard.png)

## Business question

Olist is a Brazilian online marketplace. Almost all of its customers buy once and never come back.
I wanted to answer three things:

1. How bad is retention, really?
2. What separates the customers who do come back from the ones who don't?
3. Which customers should marketing spend its budget on?

**Tools:** MySQL · Python (pandas, matplotlib, seaborn, scikit-learn) · Jupyter · Power BI

## Dataset

[Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) on Kaggle:
about 100k orders from Sep 2016 to Aug 2018. I used 7 of its CSVs (orders, customers, items,
payments, reviews, products, category names).
The data is by Olist and shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/);
the saved Power BI file in `dashboard/` contains a cleaned copy of it.

After cleaning (delivered orders only, with a delivery date and at least one item), there are
**96,470 orders from 93,350 customers, worth R$ 15,418,395**.

One thing that matters a lot here: `customer_id` is a new ID for every order, so the same person
gets a different ID each time. I used `customer_unique_id` (the real person) for everything.
I also counted a customer as a repeat buyer only if they ordered on **2 or more different days**,
because some people place several orders in one checkout session, and that isn't really "coming back".

## Method

| Step | What I did | Where |
|---|---|---|
| 1. Load & clean | Loaded the CSVs into MySQL, checked for missing values, duplicates and odd statuses, and built one `clean_orders` view | `sql/00`–`03` |
| 2. SQL analysis | Monthly trend, repeat rate, cohort retention, revenue by category and state, delivery delay vs review score | `sql/04`–`09` |
| 3. RFM segmentation | Scored every customer on Recency, Frequency and Monetary value and grouped them into 6 segments | `notebooks/03_rfm_segmentation.ipynb` |
| 4. Repeat-purchase model | Logistic regression and random forest predicting whether a customer comes back within 180 days, using only their first order. I split by time (trained on earlier customers, tested on later ones) so the model never sees the future | `notebooks/04_repeat_purchase_model.ipynb` |
| 5. Dashboard | Power BI report with 14 DAX measures on a star schema (orders, customers, items, cohorts, a date table) | `dashboard/` |

## Key findings

**1. Retention is close to zero.** Only **2.16%** of customers (2,015 of 93,350) ever bought again on
a different day. In the cohort table, the share of a month's new customers who buy again the
next month is between **0.18% and 0.72%**, and **0.48%** overall.

**2. Repeat customers are worth about twice as much.** A repeat customer spends **R$ 320.74** on
average, against **R$ 161.74** for a one-time buyer. They are 2.16% of customers but bring in
4.19% of revenue.

**3. Late deliveries destroy reviews.** **6.77%** of orders arrived late. On-time orders average
**4.29 stars**, and orders 8–14 days late average **1.67**. Late customers also came back less
(1.61% vs 2.00% within 180 days).

**4. The first order barely predicts who comes back.** The best model (logistic regression) reached
a ROC AUC of only **0.583**. Still, the top 10% of customers it scored returned at 2.98% against
1.80% overall (**1.66x lift**). The strongest single signal: customers who placed **2+ orders on
their first day** returned at **5.14%**, compared to **1.94%** for everyone else.

**5. Revenue is concentrated.** Black Friday month (Nov 2017) brought in R$ 1,153,229, **53.5% more**
than October. São Paulo alone is **37.41%** of revenue, and the top 3 categories (health & beauty,
watches & gifts, bed/bath/table) are about a quarter of all item sales.

## Recommendations

1. **Target the 14,610 "priority" customers first.** These are recent first-time buyers who spent in
   the top 40% (average R$ 302.46). They already spend like repeat customers, so turning even a few
   of them into repeat buyers matters most.
2. **Fix late deliveries before spending more on marketing.** A late order drops the review from 4.29
   to around 1.7 stars and makes the customer less likely to return. Flagging sellers with late
   orders would protect the customers marketing paid to get.
3. **Start a follow-up campaign right after the first order.** Repeat buying is so rare that Olist
   can't wait for people to come back on their own. Customers who place several orders on day one
   are 2.7x more likely to return, so they are a good first test group.
4. **Plan for Black Friday.** It is the biggest month for new customers, so it is the best time to
   start a retention flow with them.

**Limitations:** I can't see marketing emails, site visits or competitor prices, and those
probably explain most of why people come back. That's why the model's AUC is low. A 2% repeat
rate also means very few positive examples for a model to learn from.

## Dashboard

The Power BI report is one page with KPI cards, the monthly revenue trend, segment shares, a
cohort retention heatmap, delivery delay vs review score, and the top 10 categories. Each chart's
title states the finding instead of just naming the chart. Slicers for date, state and segment
filter the cards and charts. The cohort heatmap is pre-computed in SQL, so it always shows all customers.

- `dashboard/olist_retention.pbix`: open in Power BI Desktop (the data is already loaded)
- `dashboard/olist_retention/`: the same report as a Power BI Project (PBIP), saved as text so
  changes show up in git. `scripts/make_pbip.py` generates it.
- `dashboard/dashboard_spec.md`: every DAX measure, the layout, and the numbers to check against

## Project structure

```
data/         raw Kaggle CSVs (not on GitHub, see data/README.md)
sql/          database setup (00-03) and analysis queries (04-11)
notebooks/    RFM segmentation and the repeat-purchase model
scripts/      setup, loading, running SQL, Power BI export
outputs/      charts, plus clean CSVs for Power BI (CSVs not on GitHub)
dashboard/    Power BI report, spec and screenshots
```

## How to run it

Download the data first: see [data/README.md](data/README.md). You need Python 3 and MySQL 8+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # then set DB_PASSWORD in .env
zsh scripts/setup_mysql.sh        # asks for your MySQL root password
python scripts/check_setup.py     # should print OK for everything
python scripts/load_data.py       # create tables and load the CSVs
python scripts/run_sql.py sql/03_clean_orders.sql   # build the clean_orders view
python scripts/run_sql.py sql/05_repeat_rate.sql    # or any analysis file 02-11
jupyter lab                       # run notebooks/03 and 04
python scripts/export_powerbi.py  # clean CSVs for Power BI -> outputs/
```

To rebuild the dashboard from your own run, copy the 4 CSVs from `outputs/` to `C:\olist\`, open
`dashboard/olist_retention/olist_retention.pbip` in Power BI Desktop and click **Refresh**.
