# Power BI dashboard spec: Olist Customer Retention

**One page. One question:** *Who comes back, why, and who should marketing target?*

Create the CSVs first: `python scripts/export_powerbi.py` (writes 4 files to `outputs/`).

---

## 1. Load the data

**Home → Get data → Text/CSV**, load all four files from `outputs/`:

| Table | One row per | Key columns |
|---|---|---|
| `orders` | order (96,470) | order_id, customer_unique_id, purchase_date, state, order_value, is_late, delivery_bucket, review_score, category, in_full_month |
| `order_items` | item (110,189) | order_id, category, price |
| `customers` | real customer (93,350) | customer_unique_id, state, cohort_month, is_repeat, segment, priority_target |
| `cohort_retention` | cohort × month (190) | cohort_month, month_number, cohort_size, active_customers |

In **Power Query**, check the types: dates as *Date*, money as *Decimal number*, 0/1 flags as *Whole number*.

## 2. Date table

**Modeling → New table:**

```DAX
Dates = CALENDAR ( DATE ( 2016, 9, 1 ), DATE ( 2018, 8, 31 ) )
```

Add a column (**Modeling → New column** on `Dates`):

```DAX
Month = DATE ( YEAR ( Dates[Date] ), MONTH ( Dates[Date] ), 1 )
```

Mark it: **Table tools → Mark as date table → Date**.

## 3. Relationships (Model view)

| From (one side) | To (many side) | Direction |
|---|---|---|
| `customers[customer_unique_id]` | `orders[customer_unique_id]` | single |
| `orders[order_id]` | `order_items[order_id]` | single |
| `Dates[Date]` | `orders[purchase_date]` | single |

`cohort_retention` has **no relationship**: it's already summarised, so slicers don't filter it.

**Why this shape?** It's a *star schema*: one central fact table (`orders`) with lookup tables around it. Filters flow from the "one" side to the "many" side, so a slicer on `customers[state]` filters orders and items too.

## 4. DAX measures

Create a blank table named `_Measures` (**Enter data → OK**) to keep these together.

```DAX
Total Revenue = SUM ( orders[order_value] )

Total Orders = COUNTROWS ( orders )

Customers = COUNTROWS ( customers )

AOV = DIVIDE ( [Total Revenue], [Total Orders] )

Repeat Customers = CALCULATE ( COUNTROWS ( customers ), customers[is_repeat] = 1 )

Repeat Rate % = DIVIDE ( [Repeat Customers], [Customers] )

Late Delivery % = DIVIDE ( CALCULATE ( [Total Orders], orders[is_late] = 1 ), [Total Orders] )

Avg Review = AVERAGE ( orders[review_score] )

Bad Review % =
DIVIDE (
    CALCULATE ( COUNTROWS ( orders ), orders[review_score] <= 2 ),
    CALCULATE ( COUNTROWS ( orders ), NOT ISBLANK ( orders[review_score] ) )
)

Retention % =
DIVIDE ( SUM ( cohort_retention[active_customers] ), SUM ( cohort_retention[cohort_size] ) )

Priority Targets = CALCULATE ( COUNTROWS ( customers ), customers[priority_target] = 1 ) + 0   -- "+ 0" shows 0, not (Blank)

Category Revenue = SUM ( order_items[price] )

% of Customers = DIVIDE ( [Customers], CALCULATE ( [Customers], REMOVEFILTERS ( customers[segment], customers[segment_order] ) ) )

% of Revenue = DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], REMOVEFILTERS ( customers[segment], customers[segment_order] ) ) )
```

Format the `%` measures as **Percentage, 2 decimals**, and `Total Revenue` / `AOV` as currency (R$).

**What each one does (for your interview):**
- **`DIVIDE`** instead of `/`: it returns blank instead of an error when dividing by 0.
- **`CALCULATE`** changes the filter for one calculation, e.g. "count customers, but only where `is_repeat` = 1".
- **`REMOVEFILTERS(...)`** removes the segment filter, which gives the grand total to divide by. That's how a share-of-total works. Both `segment` and `segment_order` have to be listed: because `segment` is sorted by `segment_order`, the chart filters both columns, and removing only one gives 100% on every bar (I hit this bug on the first try).
- **`Retention %`** sums active customers and cohort sizes *before* dividing. This is a **weighted** average: big cohorts count more. Averaging the percentages directly would let a cohort of 700 count as much as one of 7,000.

## 5. Layout (16:9 page)

```
┌────────────────────────────────────────────────────────────────────────────┐
│ Olist Customer Retention                 [Date range] [State] [Segment]    │  ← title + slicers
├───────────┬───────────┬───────────┬───────────┬───────────┬────────────────┤
│  Revenue  │ Customers │    AOV    │  Repeat   │   Late    │   Priority     │  ← 6 KPI cards
│           │           │           │  Rate %   │ Delivery %│   Targets      │
├───────────┴───────────┴───────────┴───────┬───┴───────────┴────────────────┤
│ A. Monthly revenue (line)                 │ B. Segments: % customers vs    │
│                                           │    % revenue (clustered bar)   │
├──────────────────────────┬────────────────┴─────┬──────────────────────────┤
│ C. Cohort retention      │ D. Delivery delay vs │ E. Top 10 categories     │
│    (matrix heatmap)      │    review (column)   │    by revenue (bar)      │
└──────────────────────────┴──────────────────────┴──────────────────────────┘
```

### Slicers (top right)
- **Date range:** `Dates[Date]`, style *Between*
- **State:** `customers[state]`, style *Dropdown*
- **Segment:** `customers[segment]`, style *Dropdown*

### KPI cards (use the *Card* visual)
`Total Revenue`, `Customers`, `AOV`, `Repeat Rate %`, `Late Delivery %`, `Priority Targets`.

### A. Monthly revenue (Line chart)
- X-axis: `Dates[Month]` (turn off the date hierarchy)
- Y-axis: `Total Revenue`
- Tooltips: `Total Orders`, `AOV`
- Visual-level filter: `orders[in_full_month]` = 1 (hides the near-empty months at the start and end of the data)
- Title: *Revenue grew all 2017, with a Black Friday spike in Nov 2017*

### B. Segments (Clustered bar chart)
- Y-axis: `customers[segment]`, sorted Champions → Lost. In the Data view select `customers[segment]` → **Column tools → Sort by column → `segment_order`** (already in the CSV).
- X-axis: `% of Customers` and `% of Revenue`
- Data labels: on
- Title: *Repeat buyers are 2% of customers but spend about 2× more each*

### C. Cohort retention (Matrix)
- Rows: `cohort_retention[cohort_month]`
- Columns: `cohort_retention[month_number]`, filtered to 1-6 so the matrix stays readable (later months are all under 0.5% too)
- Values: `Retention %`
- **Conditional formatting → Background color → Gradient**, one colour from light (`#eef5fe`) to mid blue (`#5c9ee8`), light enough that the black numbers stay readable. Use a single hue, so darker simply means "more retained".
- Title: *Under 1% of any cohort buys again in a later month*

### D. Delivery delay vs review (Clustered column chart)
- X-axis: `orders[delivery_bucket]`
- Y-axis: `Avg Review`
- Tooltips: `Total Orders`, `Bad Review %`
- Title: *Late orders lose stars: 4.29 on time vs 1.67 late*

### E. Top categories (Bar chart)
- Y-axis: `order_items[category]`
- X-axis: `Category Revenue`
- Filter: **Top N = 10** by `Category Revenue`
- Title: *Top 10 categories by revenue*

### Colours
- Main series: blue `#257de0`. Second series (B, % of Revenue): orange `#f47230`.
- Text: dark grey `#191919`, axis labels `#666666`. White background, light or no gridlines.
- Use colour only to tell series apart, never for decoration.

## 6. Check your build

With **no slicers selected**, your cards should show these values (from the analysis):

| Measure | Expected |
|---|---|
| Total Revenue | R$ 15,418,395 |
| Customers | 93,350 |
| Total Orders | 96,470 |
| AOV | R$ 159.83 |
| Repeat Rate % | 2.16% |
| Late Delivery % | 6.77% |
| Avg Review | 4.16 |
| Priority Targets | 14,610 |
| Retention % (matrix, month 1, all cohorts) | 0.48% |

If a number differs, check the column types in Power Query and the relationship directions first.

## 7. Save

- Save the file as `dashboard/olist_retention.pbix`.
- Screenshot saved as `dashboard/dashboard.png` (the README links to it); `dashboard/powerbi_desktop.png` shows it open in Power BI Desktop.
