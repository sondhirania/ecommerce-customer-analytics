# Builds the Power BI dashboard as a Power BI Project (.pbip): plain text files
# that Power BI Desktop opens like a normal report.
#
# Why "report as code"? Every table, relationship, DAX measure and chart is
# written down here, so the dashboard can be rebuilt exactly, reviewed on GitHub
# and changed without clicking through menus again.
#
# Output: dashboard/olist_retention/olist_retention.pbip  (+ two folders)
#   *.SemanticModel = the data model (tables, relationships, measures) in TMDL
#   *.Report        = the page and its visuals in PBIR (JSON)
#
# On Windows: copy the 4 CSVs from outputs/ to C:\olist\, open the .pbip,
# click Refresh, then File > Save as > olist_retention.pbix.

import json
import shutil
import uuid
from pathlib import Path

NAME = "olist_retention"
ROOT = Path("dashboard") / NAME
MODEL = ROOT / f"{NAME}.SemanticModel"
REPORT = ROOT / f"{NAME}.Report"
DATA_FOLDER = "C:\\olist\\"          # where the CSVs live on the Windows machine

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path, data):
    write(path, json.dumps(data, indent=2))


# ===============================================================
# 1. DATA MODEL (TMDL)
# ===============================================================

# Each table: (name, csv file, [(column, TMDL type, M type, summarize)], measures)
# TMDL types: string, int64, double, dateTime.  summarize "none" = don't add it up.
TABLES = [
    ("orders", "orders.csv", [
        ("order_id", "string", "type text", "none"),
        ("customer_unique_id", "string", "type text", "none"),
        ("purchase_date", "dateTime", "type date", "none"),
        ("state", "string", "type text", "none"),
        ("order_value", "double", "type number", "sum"),
        ("product_value", "double", "type number", "sum"),
        ("freight_value", "double", "type number", "sum"),
        ("items", "int64", "Int64.Type", "sum"),
        ("delivery_days", "int64", "Int64.Type", "none"),
        ("days_late", "int64", "Int64.Type", "none"),
        ("is_late", "int64", "Int64.Type", "none"),
        ("delivery_bucket", "string", "type text", "none"),
        ("review_score", "double", "type number", "none"),
        ("payment_type", "string", "type text", "none"),
        ("category", "string", "type text", "none"),
        ("in_full_month", "int64", "Int64.Type", "none"),
    ], [
        ("Total Revenue", "SUM ( orders[order_value] )", "R$ #,0"),
        ("Total Orders", "COUNTROWS ( orders )", "#,0"),
        ("AOV", "DIVIDE ( [Total Revenue], [Total Orders] )", "R$ #,0.00"),
        ("Late Delivery %", "DIVIDE ( CALCULATE ( [Total Orders], orders[is_late] = 1 ), [Total Orders] )", "0.00%"),
        ("Avg Review", "AVERAGE ( orders[review_score] )", "0.00"),
        ("Bad Review %", "DIVIDE ( CALCULATE ( COUNTROWS ( orders ), orders[review_score] <= 2 ), "
                         "CALCULATE ( COUNTROWS ( orders ), NOT ISBLANK ( orders[review_score] ) ) )", "0.00%"),
    ]),
    ("order_items", "order_items.csv", [
        ("order_id", "string", "type text", "none"),
        ("order_item_id", "int64", "Int64.Type", "none"),
        ("category", "string", "type text", "none"),
        ("price", "double", "type number", "sum"),
        ("freight_value", "double", "type number", "sum"),
    ], [
        ("Category Revenue", "SUM ( order_items[price] )", "R$ #,0"),
    ]),
    ("customers", "customers.csv", [
        ("customer_unique_id", "string", "type text", "none"),
        ("state", "string", "type text", "none"),
        ("first_order_date", "dateTime", "type date", "none"),
        ("last_order_date", "dateTime", "type date", "none"),
        ("orders", "int64", "Int64.Type", "sum"),
        ("shopping_days", "int64", "Int64.Type", "sum"),
        ("total_spent", "double", "type number", "sum"),
        ("cohort_month", "dateTime", "type date", "none"),
        ("is_repeat", "int64", "Int64.Type", "none"),
        ("recency_days", "int64", "Int64.Type", "none"),
        ("r_score", "int64", "Int64.Type", "none"),
        ("m_score", "int64", "Int64.Type", "none"),
        ("segment", "string", "type text", "none"),
        ("segment_order", "int64", "Int64.Type", "none"),
        ("priority_target", "int64", "Int64.Type", "none"),
    ], [
        ("Customers", "COUNTROWS ( customers )", "#,0"),
        ("Repeat Customers", "CALCULATE ( COUNTROWS ( customers ), customers[is_repeat] = 1 )", "#,0"),
        ("Repeat Rate %", "DIVIDE ( [Repeat Customers], [Customers] )", "0.00%"),
        # "+ 0" shows 0 instead of (Blank) when a filter leaves no priority customers
        ("Priority Targets", "CALCULATE ( COUNTROWS ( customers ), customers[priority_target] = 1 ) + 0", "#,0"),
        # REMOVEFILTERS drops the segment filter -> grand total to divide by (share of total).
        # segment is sorted by segment_order, so the chart filters BOTH columns: remove both.
        ("% of Customers", "DIVIDE ( [Customers], CALCULATE ( [Customers], "
                           "REMOVEFILTERS ( customers[segment], customers[segment_order] ) ) )", "0.00%"),
        ("% of Revenue", "DIVIDE ( [Total Revenue], CALCULATE ( [Total Revenue], "
                         "REMOVEFILTERS ( customers[segment], customers[segment_order] ) ) )", "0.00%"),
    ]),
    ("cohort_retention", "cohort_retention.csv", [
        ("cohort_month", "string", "type text", "none"),   # shown as text "2017-01" in the matrix
        ("month_number", "int64", "Int64.Type", "none"),
        ("cohort_size", "int64", "Int64.Type", "sum"),
        ("active_customers", "int64", "Int64.Type", "sum"),
        ("retention_pct", "double", "type number", "none"),
    ], [
        # Weighted: add up customers first, then divide (big cohorts count more)
        ("Retention %", "DIVIDE ( SUM ( cohort_retention[active_customers] ), SUM ( cohort_retention[cohort_size] ) )", "0.00%"),
    ]),
]

FORMATS = {"dateTime": "yyyy-mm-dd", "double": "#,0.00", "int64": "0"}


def table_tmdl(name, csv, columns, measures):
    lines = [f"table {name}", ""]
    for m_name, expr, fmt in measures:
        lines += [f"\tmeasure '{m_name}' = {expr}", f"\t\tformatString: {fmt}", ""]
    for col, dtype, _, summ in columns:
        lines += [f"\tcolumn {col}", f"\t\tdataType: {dtype}"]
        if dtype in FORMATS:
            lines.append(f"\t\tformatString: {FORMATS[dtype]}")
        lines += [f"\t\tsummarizeBy: {summ}", f"\t\tsourceColumn: {col}"]
        if name == "customers" and col == "segment":
            lines.append("\t\tsortByColumn: segment_order")   # Champions -> Lost, not A-Z
        lines.append("")

    # Power Query (M): read the CSV, use row 1 as headers, set each column's type.
    types = ", ".join(f'{{"{c}", {m}}}' for c, _, m, _ in columns)
    steps = [
        "let",
        f'    Source = Csv.Document(File.Contents(DataFolder & "{csv}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        "    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
    ]
    if name == "cohort_retention":
        steps.append('    Short = Table.TransformColumns(Headers, {{"cohort_month", each Text.Start(_, 7)}}),')
        last = "Short"
    else:
        last = "Headers"
    steps.append(f'    Typed = Table.TransformColumnTypes({last}, {{{types}}}, "en-US"){"," if name in ("orders", "order_items") else ""}')
    if name in ("orders", "order_items"):
        # Readable category names: "bed_bath_table" -> "Bed Bath Table"
        steps.append('    Pretty = Table.TransformColumns(Typed, {{"category", each if _ = null then null '
                     'else Text.Proper(Text.Replace(_, "_", " ")), type text}})')
        steps += ["in", "    Pretty"]
    else:
        steps += ["in", "    Typed"]
    lines += [f"\tpartition {name} = m", "\t\tmode: import", "\t\tsource ="]
    lines += ["\t\t\t\t" + s for s in steps]
    return "\n".join(lines) + "\n"


DATES_TMDL = """table Dates
\tdataCategory: Time

\tcolumn Date
\t\tdataType: dateTime
\t\tisKey
\t\tformatString: yyyy-mm-dd
\t\tsummarizeBy: none
\t\tsourceColumn: [Date]

\tcolumn Month = DATE ( YEAR ( Dates[Date] ), MONTH ( Dates[Date] ), 1 )
\t\tdataType: dateTime
\t\tformatString: mmm yyyy
\t\tsummarizeBy: none

\tpartition Dates = calculated
\t\tmode: import
\t\tsource = CALENDAR ( DATE ( 2016, 9, 1 ), DATE ( 2018, 8, 31 ) )
"""

# Star schema: orders in the middle. "from" = many side, "to" = one side.
RELATIONSHIPS = [
    ("orders.customer_unique_id", "customers.customer_unique_id"),
    ("order_items.order_id", "orders.order_id"),
    ("orders.purchase_date", "Dates.Date"),
]


def build_model():
    write_json(MODEL / "definition.pbism", {
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.0", "settings": {}})
    d = MODEL / "definition"
    write(d / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    names = [t[0] for t in TABLES] + ["Dates"]
    write(d / "model.tmdl", "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
          "\tsourceQueryCulture: en-US\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n"
          + "".join(f"ref table {n}\n" for n in names))
    write(d / "expressions.tmdl",
          f'expression DataFolder = "{DATA_FOLDER}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n')
    for t in TABLES:
        write(d / "tables" / f"{t[0]}.tmdl", table_tmdl(*t))
    write(d / "tables" / "Dates.tmdl", DATES_TMDL)
    write(d / "relationships.tmdl", "\n".join(
        f"relationship {uuid.uuid5(uuid.NAMESPACE_URL, f + t)}\n\tfromColumn: {f}\n\ttoColumn: {t}\n"
        for f, t in RELATIONSHIPS))


# ===============================================================
# 2. REPORT PAGE (PBIR)
# ===============================================================

def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def measure(table, name):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def column(table, name):
    return {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def proj(field, label=None):
    inner = field.get("Measure") or field.get("Column")
    ref = f'{inner["Expression"]["SourceRef"]["Entity"]}.{inner["Property"]}'
    p = {"field": field, "queryRef": ref, "nativeQueryRef": inner["Property"]}
    if label:
        p["displayName"] = label          # what the visual shows instead of the column name
    return p


def in_filter(table, col, values):
    # Visual-level filter: keep rows where table[col] is one of the values
    return {"name": f"f_{col}", "type": "Categorical", "field": column(table, col),
            "filter": {"Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}}],
                           "Values": [[{"Literal": {"Value": v}}] for v in values]}}}]}}


def top_n_filter(table, col, by_measure, n):
    sub = {"Version": 2, "From": [{"Name": "t", "Entity": table, "Type": 0}],
           "Select": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}, "Name": "field"}],
           "OrderBy": [{"Direction": 2, "Expression": {"Measure": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": by_measure}}}],
           "Top": n}
    return {"name": f"f_top_{col}", "type": "TopN", "field": column(table, col),
            "filter": {"Version": 2,
                       "From": [{"Name": "subquery", "Expression": {"Subquery": {"Query": sub}}, "Type": 2},
                                {"Name": "t", "Entity": table, "Type": 0}],
                       "Where": [{"Condition": {"In": {
                           "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "t"}}, "Property": col}}],
                           "Table": {"SourceRef": {"Source": "subquery"}}}}}]}}


VISUALS = []


def visual(name, vtype, pos, roles, title=None, objects=None, filters=None, sort=None, labels=None):
    # roles: {"Category": [field, ...]}; labels: {"table.column": "Nice name"}; sort: (field, "Ascending"/"Descending")
    x, y, w, h = pos
    labels = labels or {}
    query = {"queryState": {role: {"projections": [proj(f, labels.get(proj(f)["queryRef"])) for f in fields]}
                            for role, fields in roles.items()}}
    if sort:
        query["sortDefinition"] = {"sort": [{"field": sort[0], "direction": sort[1]}], "isDefaultSort": False}
    v = {"visualType": vtype, "query": query, "objects": objects or {}}
    if title:
        safe = title.replace("'", "''")      # DAX/PBIR literal strings double their quotes
        v["visualContainerObjects"] = {"title": [{"properties": {
            "show": lit("true"), "text": lit(f"'{safe}'"), "fontColor": {"solid": {"color": lit("'#191919'")}}}}]}
    c = {"$schema": f"{SCHEMA}/item/report/definition/visualContainer/1.0.0/schema.json",
         "name": name, "position": {"x": x, "y": y, "z": len(VISUALS), "width": w, "height": h,
                                    "tabOrder": len(VISUALS)}, "visual": v}
    if filters:
        c["filterConfig"] = {"filters": filters}
    VISUALS.append(c)


def build_page():
    # Title (text box)
    VISUALS.append({
        "$schema": f"{SCHEMA}/item/report/definition/visualContainer/1.0.0/schema.json",
        "name": "title", "position": {"x": 20, "y": 10, "z": 0, "width": 560, "height": 66, "tabOrder": 0},
        "visual": {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": [
            {"textRuns": [{"value": "Olist Customer Retention",
                           "textStyle": {"fontSize": "18pt", "fontWeight": "bold", "color": "#191919"}}]},
            {"textRuns": [{"value": "Who comes back, why, and who should marketing target?",
                           "textStyle": {"fontSize": "10pt", "color": "#666666"}}]}]}}]}}})

    # Slicers
    visual("slicer_date", "slicer", (600, 10, 260, 60), {"Values": [column("Dates", "Date")]},
           objects={"data": [{"properties": {"mode": lit("'Between'")}}]}, labels={"Dates.Date": "Order date"})
    visual("slicer_state", "slicer", (880, 10, 180, 60), {"Values": [column("customers", "state")]},
           objects={"data": [{"properties": {"mode": lit("'Dropdown'")}}]}, labels={"customers.state": "State"})
    visual("slicer_segment", "slicer", (1080, 10, 180, 60), {"Values": [column("customers", "segment")]},
           objects={"data": [{"properties": {"mode": lit("'Dropdown'")}}]}, labels={"customers.segment": "Segment"})

    # 6 KPI cards; display units "None" (1D) shows R$ 15,418,395, not 15.42M
    cards = [("orders", "Total Revenue"), ("customers", "Customers"), ("orders", "AOV"),
             ("customers", "Repeat Rate %"), ("orders", "Late Delivery %"), ("customers", "Priority Targets")]
    for i, (t, m) in enumerate(cards):
        visual(f"card_{i}", "card", (20 + i * 208, 80, 198, 90), {"Values": [measure(t, m)]},
               objects={"labels": [{"properties": {"labelDisplayUnits": lit("1D"), "color": {"solid": {"color": lit("'#191919'")}}}}],
                        "categoryLabels": [{"properties": {"color": {"solid": {"color": lit("'#666666'")}}}}]})

    # A. Monthly revenue (line). Filter hides the near-empty first/last months.
    visual("a_revenue", "lineChart", (20, 180, 750, 260),
           {"Category": [column("Dates", "Month")], "Y": [measure("orders", "Total Revenue")],
            "Tooltips": [measure("orders", "Total Orders"), measure("orders", "AOV")]},
           title="Revenue grew all 2017, with a Black Friday spike in Nov 2017",
           filters=[in_filter("orders", "in_full_month", ["1L"])])

    # B. Segments: % of customers vs % of revenue
    visual("b_segments", "clusteredBarChart", (780, 180, 480, 260),
           {"Category": [column("customers", "segment")],
            "Y": [measure("customers", "% of Customers"), measure("customers", "% of Revenue")]},
           title="Repeat buyers are 2% of customers but spend about 2x more each",
           objects={"labels": [{"properties": {"show": lit("true")}}]},
           sort=(column("customers", "segment"), "Ascending"), labels={"customers.segment": "Segment"})

    # C. Cohort retention matrix, single-hue gradient (darker = more retained)
    gradient = {"solid": {"color": {"expr": {"FillRule": {
        "Input": measure("cohort_retention", "Retention %"),
        "FillRule": {"linearGradient2": {
            "min": {"color": {"Literal": {"Value": "'#eef5fe'"}}},
            "max": {"color": {"Literal": {"Value": "'#5c9ee8'"}}},
            "nullColoringStrategy": {"strategy": {"Literal": {"Value": "'noColor'"}}}}}}}}}}
    visual("c_cohorts", "pivotTable", (20, 450, 520, 260),
           {"Rows": [column("cohort_retention", "cohort_month")],
            "Columns": [column("cohort_retention", "month_number")],
            "Values": [measure("cohort_retention", "Retention %")]},
           title="Under 1% of any cohort buys again in a later month",
           objects={"values": [{"properties": {"backColor": gradient},
                                "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                                             "metadata": "cohort_retention.Retention %"}}]},
           # months 1-6 keep the matrix readable at this size; later months stay under 0.5% too
           filters=[in_filter("cohort_retention", "month_number", [f"{i}L" for i in range(1, 7)])],
           labels={"cohort_retention.cohort_month": "First order", "cohort_retention.month_number": "Months later",
                   "cohort_retention.Retention %": "Retained"})

    # D. Delivery delay vs average review
    visual("d_delivery", "clusteredColumnChart", (550, 450, 350, 260),
           {"Category": [column("orders", "delivery_bucket")], "Y": [measure("orders", "Avg Review")],
            "Tooltips": [measure("orders", "Total Orders"), measure("orders", "Bad Review %")]},
           title="Late orders lose stars: 4.29 on time vs 1.67 late",
           objects={"labels": [{"properties": {"show": lit("true")}}]},
           labels={"orders.delivery_bucket": "Delivery", "orders.Avg Review": "Avg review"})

    # E. Top 10 categories by item revenue
    visual("e_categories", "clusteredBarChart", (910, 450, 350, 260),
           {"Category": [column("order_items", "category")], "Y": [measure("order_items", "Category Revenue")]},
           title="Top 10 categories by revenue",
           filters=[top_n_filter("order_items", "category", "Category Revenue", 10)],
           sort=(measure("order_items", "Category Revenue"), "Descending"),
           labels={"order_items.category": "Category", "order_items.Category Revenue": "Revenue"})


# Report theme: one place for colours and fonts, so every visual matches.
# Grey page + white rounded panels makes each chart read as its own "card".
def solid(color):
    return {"solid": {"color": color}}


THEME = {
    "name": "Olist",
    "dataColors": ["#257de0", "#f47230", "#1baf7a", "#8a5cd6"],
    "foreground": "#191919", "foregroundNeutralSecondary": "#666666",
    "background": "#FFFFFF", "tableAccent": "#257de0",
    "textClasses": {
        "title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": "#191919"},
        "label": {"fontFace": "Segoe UI", "fontSize": 9, "color": "#666666"},
        "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 24, "color": "#191919"},
        "header": {"fontFace": "Segoe UI Semibold", "fontSize": 11, "color": "#191919"},
    },
    "visualStyles": {
        "*": {"*": {
            "background": [{"show": True, "color": solid("#FFFFFF"), "transparency": 0}],
            "border": [{"show": True, "color": solid("#E3E7ED"), "radius": 10}],
            "dropShadow": [{"show": False}],
            "padding": [{"top": 10, "bottom": 10, "left": 12, "right": 12}],
            "title": [{"show": True, "fontFamily": "Segoe UI Semibold", "fontSize": 11, "fontColor": solid("#191919")}],
            "categoryAxis": [{"gridlineShow": False, "labelColor": solid("#666666"), "showAxisTitle": False}],
            "valueAxis": [{"gridlineColor": solid("#EEF1F5"), "gridlineStyle": "solid",
                           "labelColor": solid("#666666"), "showAxisTitle": False}],
            "legend": [{"show": True, "position": "Top", "labelColor": solid("#666666"), "fontSize": 9}],
        }},
        "page": {"*": {"background": [{"color": solid("#F4F6F9"), "transparency": 0}],
                       "outspace": [{"color": solid("#F4F6F9")}]}},
        "textbox": {"*": {"background": [{"show": False}], "border": [{"show": False}],
                          "padding": [{"top": 0, "bottom": 0, "left": 0, "right": 0}]}},
        "card": {"*": {"labels": [{"fontSize": 18, "color": solid("#191919")}],
                       "categoryLabels": [{"fontSize": 10, "color": solid("#666666")}]}},
        "pivotTable": {"*": {"grid": [{"gridHorizontal": False, "gridVertical": False, "outlineColor": solid("#FFFFFF")}],
                             "columnHeaders": [{"fontColor": solid("#666666"), "backColor": solid("#FFFFFF")}],
                             "rowHeaders": [{"fontColor": solid("#666666"), "backColor": solid("#FFFFFF")}],
                             "values": [{"fontSize": 9}]}},
    },
}


def build_report():
    write_json(REPORT / "definition.pbir", {
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0", "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}}})
    d = REPORT / "definition"
    write_json(d / "version.json", {"$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json",
                                    "version": "2.0.0"})
    # Theme: blue first, orange second (the project's chart palette)
    write_json(REPORT / "StaticResources" / "RegisteredResources" / "olist_theme.json", THEME)
    write_json(d / "report.json", {
        "$schema": f"{SCHEMA}/item/report/definition/report/1.0.0/schema.json",
        "themeCollection": {"customTheme": {"name": "olist_theme.json", "reportVersionAtImport": "5.55",
                                            "type": "RegisteredResources"}},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources",
                              "items": [{"name": "olist_theme.json", "path": "olist_theme.json", "type": "CustomTheme"}]}],
        "layoutOptimization": "None",
        "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True}})
    write_json(d / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": ["retention"], "activePageName": "retention"})
    p = d / "pages" / "retention"
    write_json(p / "page.json", {"$schema": f"{SCHEMA}/item/report/definition/page/1.0.0/schema.json",
                                 "name": "retention", "displayName": "Customer Retention",
                                 "displayOption": "FitToPage", "height": 720, "width": 1280})
    build_page()
    for v in VISUALS:
        write_json(p / "visuals" / v["name"] / "visual.json", v)


if __name__ == "__main__":
    shutil.rmtree(ROOT, ignore_errors=True)
    build_model()
    build_report()
    write_json(ROOT / f"{NAME}.pbip", {
        "$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0", "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True}})
    print(f"Wrote {ROOT}/ with {len(TABLES) + 1} tables, {len(RELATIONSHIPS)} relationships, "
          f"{sum(len(t[3]) for t in TABLES)} measures, {len(VISUALS)} visuals")
