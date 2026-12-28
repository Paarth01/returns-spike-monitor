"""Build the returns-spike MVP: raw DMC 2016 order lines -> SQLite (logged DQ rules + views) -> Excel monitor.

Usage:  python -I build.py data/raw/orders.zip
Outputs (next to this script): returns.db, Returns_Monitor.xlsx
The workbook stores formulas, not results: Excel recalculates it on open.
"""
import csv
import io
import sqlite3
import sys
import zipfile
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.workbook.properties import CalcProperties

HERE = Path(__file__).resolve().parent
DB, XLSX = HERE / "returns.db", HERE / "Returns_Monitor.xlsx"

COLS = ["order_id", "order_date", "article_id", "color_code", "size_code", "product_group", "quantity",
        "price", "rrp", "voucher_id", "voucher_amount", "customer_id", "device_id", "payment_method", "return_quantity"]
CASTS = {"product_group": int, "quantity": int, "return_quantity": int,
         "price": float, "rrp": float, "voucher_amount": float}


def cast(col, v):
    if v in ("", "NA"):
        return None
    return CASTS.get(col, str)(v)


def load(zip_path, con):
    con.execute("DROP TABLE IF EXISTS orders_raw")
    con.execute("CREATE TABLE orders_raw (%s)" % ", ".join(COLS))
    with zipfile.ZipFile(zip_path) as z, z.open("orders_train.txt") as f:
        rows = csv.reader(io.TextIOWrapper(f, encoding="utf-8"), delimiter=";")
        header = next(rows)
        assert len(header) == len(COLS), header  # fail loudly if the file layout changes
        con.executemany("INSERT INTO orders_raw VALUES (%s)" % ",".join("?" * len(COLS)),
                        (tuple(cast(c, v) for c, v in zip(COLS, r)) for r in rows))
    for script in sorted((HERE / "sql").glob("*.sql")):
        con.executescript(script.read_text(encoding="utf-8"))
    con.commit()


# ---------- Excel ----------
ARIAL, BOLD = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True)
INPUT = Font(name="Arial", size=10, color="0000FF")
TITLE = Font(name="Arial", size=14, bold=True)
NOTE = Font(name="Arial", size=9, italic=True, color="666666")
HEAD_FILL, KEY_FILL = PatternFill("solid", fgColor="DDEBF7"), PatternFill("solid", fgColor="FFFF00")
RED_FILL = PatternFill(bgColor="F8CBAD")  # conditional formats read bgColor, not fgColor
TASKS = [  # keep in sync with README.md "Your work"
    "1. Mix vs rate: split the 2-3 biggest week-on-week platform moves (Weekly) into mix and rate with SUMPRODUCT.",
    "2. Read Params 'Rise caught ~80%': which groups can be monitored daily, and which need weekly or article level?",
    "3. Weekday check: does each big flag survive against the same weekday's baseline? (7 of 18 Laney flags are Sundays.)",
    "4. One worked RCA on the largest flag that survives step 3: group -> article -> size -> payment code -> new vs "
    "repeat. Log it in Anomaly_Log.",
    "5. Build a pivot of flags by group and month yourself.",
    "6. Write the 1-page threshold memo and one evidence page.",
    "7. SQL practice: rewrite v_top_movers from memory; write a new-vs-repeat customer query.",
]
FMT = {"date": "yyyy-mm-dd", "pct": "0.0%", "pp": "+0.0%;-0.0%;0.0%", "int": "#,##0", "dec": "#,##0.0", "z": "0.00"}


def table(ws, headers, rows, formats, widths=None):
    """Write a header row + rows (values or '=formulas'), set fonts, number formats, widths."""
    ws.append(headers)
    for c in ws[1]:
        c.font, c.fill = BOLD, HEAD_FILL
    for r in rows:
        ws.append(r)
    for i, fmt in enumerate(formats, start=1):
        for (cell,) in ws.iter_rows(min_row=2, min_col=i, max_col=i):
            cell.font = ARIAL
            if fmt:
                cell.number_format = FMT[fmt]
    for i, w in enumerate(widths or [14] * len(headers), start=1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    ws.freeze_panes = "A2"


def export(con):
    daily = con.execute("SELECT product_group, order_date, units, returned_units FROM v_daily "
                        "ORDER BY product_group, order_date").fetchall()
    dates = [r[0] for r in con.execute("SELECT DISTINCT order_date FROM v_daily ORDER BY 1")]
    groups = [r[0] for r in con.execute("SELECT DISTINCT product_group FROM v_daily ORDER BY 1")]
    weekly = con.execute("SELECT week_start, product_group, units, returned_units FROM v_weekly "
                         "ORDER BY week_start, product_group").fetchall()
    dq = con.execute("SELECT rule, action, rows_touched FROM dq_log").fetchall()
    d = date.fromisoformat
    N, P, G = len(daily) + 1, len(dates) + 1, len(groups) + 13  # last data rows: Monitor, Platform, Params groups

    wb = Workbook()
    wb.calculation = CalcProperties(fullCalcOnLoad=True)
    readme = wb.active
    readme.title = "README"
    today, mon, params, flags, plat, weekly_ws, log, tracker, dq_ws = (
        wb.create_sheet(n) for n in ["Today", "Monitor_Daily", "Params", "Flag_Counts", "Platform_Daily",
                                     "Weekly", "Anomaly_Log", "Action_Tracker", "DQ_Log"])

    # Monitor_Daily: one row per product group x order date. Columns A-D are data, E-U are formulas.
    M = lambda col: f"Monitor_Daily!${col}$2:${col}${N}"  # noqa: E731
    rng = lambda col: f"${col}$2:${col}${N}"  # noqa: E731
    rows = []
    for i, (g, dt, u, ret) in enumerate(daily, start=2):
        base = f'{rng("A")},A{i},{rng("B")},">="&(B{i}-Params!$B$4),{rng("B")},"<"&B{i}'
        crit = f"C{i}>=Params!$B$6,E{i}>{{ucl}},J{i}>=Params!$B$7"
        rows.append([
            g, d(dt), u, ret,
            f'=IF(C{i}>0,D{i}/C{i},"")',                                           # E return %
            f"=SUMIFS({rng('C')},{base})",                                          # F baseline units
            f"=SUMIFS({rng('D')},{base})",                                          # G baseline returned
            f'=IF(AND(F{i}>0,F{i}>=Params!$B$5,B{i}>=Params!$B$10),G{i}/F{i},"")',  # H baseline %
            f'=IF(ISNUMBER(H{i}),C{i}*H{i},"")',                                    # I expected returns
            f'=IF(ISNUMBER(I{i}),ROUND(D{i}-I{i},2),"")',                           # J excess returns
            f'=IF(AND(ISNUMBER(H{i}),C{i}>0),SQRT(H{i}*(1-H{i})/C{i}),"")',         # K binomial SE
            f'=IF(ISNUMBER(K{i}),H{i}+Params!$B$3*K{i},"")',                        # L p-chart UCL
            f'=IF(AND(ISNUMBER(K{i}),N(K{i})>0),(E{i}-H{i})/K{i},"")',              # M z-score
            f'=IF(AND(A{i}=A{i - 1},ISNUMBER(M{i}),ISNUMBER(M{i - 1})),ABS(M{i}-M{i - 1}),"")',  # N moving range
            f"=INDEX(Params!$E$14:$E${G},MATCH(A{i},Params!$A$14:$A${G},0))",       # O sigma_z
            f'=IF(ISNUMBER(K{i}),H{i}+Params!$B$3*O{i}*K{i},"")',                   # P Laney UCL
            f"=IF(ISNUMBER(L{i}),AND({crit.format(ucl=f'L{i}')}),FALSE)",           # Q p-chart flag
            f"=IF(ISNUMBER(P{i}),AND({crit.format(ucl=f'P{i}')}),FALSE)",           # R Laney flag
            f"=INDEX(Platform_Daily!$G$2:$G${P},MATCH(B{i},Platform_Daily!$A$2:$A${P},0))",  # S platform baseline
            f'=IF(AND(ISNUMBER(E{i}),ISNUMBER(S{i})),E{i}-S{i},"")',                # T gap vs platform
            f'=IF(AND(B{i}=Today!$B$3,ISNUMBER(J{i})),COUNTIFS({rng("B")},B{i},{rng("J")},">"&J{i})'
            f'+COUNTIFS({rng("B")},B{i},{rng("J")},J{i},{rng("A")},"<"&A{i})+1,"")',  # U rank on selected day
        ])
    table(mon, ["Group", "Date", "Units", "Returned units", "Return %", "Base units (window)", "Base returned (window)",
                "Baseline %", "Expected returns", "Excess returns", "Binomial SE", "p-chart UCL", "z-score",
                "Moving range |dz|", "sigma_z", "Laney UCL", "Flag: p-chart", "Flag: Laney", "Platform baseline %",
                "Gap vs platform", "Rank on Today date"],
          rows, [None, "date", "int", "int", "pct", "int", "int", "pct", "dec", "dec", "pct", "pct", "z", "z",
                 "z", "pct", None, None, "pct", "pp", None],
          [8, 11, 9, 10, 9, 11, 11, 10, 10, 10, 9, 10, 8, 10, 8, 10, 9, 9, 11, 10, 10])
    mon.freeze_panes = "C2"
    mon.conditional_formatting.add(f"A2:U{N}", FormulaRule(formula=["$R2=TRUE"], fill=RED_FILL))

    # Platform_Daily: monitored groups combined, one row per date (the JD's "platform nominal return %").
    prow = []
    for i, dt in enumerate(dates, start=2):
        base = f'$A$2:$A${P},">="&(A{i}-Params!$B$4),$A$2:$A${P},"<"&A{i}'
        prow.append([d(dt), f"=SUMIFS({M('C')},{M('B')},A{i})", f"=SUMIFS({M('D')},{M('B')},A{i})",
                     f"=C{i}/B{i}", f"=SUMIFS($B$2:$B${P},{base})", f"=SUMIFS($C$2:$C${P},{base})",
                     f'=IF(AND(E{i}>0,E{i}>=Params!$B$5,A{i}>=Params!$B$10),F{i}/E{i},"")'])
    table(plat, ["Date", "Units", "Returned units", "Return %", "Base units (window)", "Base returned (window)",
                 "Baseline %"], prow, ["date", "int", "int", "pct", "int", "int", "pct"], [11, 11, 13, 10, 14, 16, 11])

    # Params: every threshold is an input cell (blue on yellow) with its reason beside it.
    params["A1"], params["A1"].font = "Parameters  (blue cells are inputs: change them and the whole workbook updates)", TITLE
    inputs = [
        ("Sigma multiplier k", 3, None, "3 = the usual control-chart multiplier. One-sided here (only rises flag), "
         "so ~0.13% chance per group-day under pure binomial noise."),
        ("Baseline window (days)", 56, None, "8 calendar weeks hold 8 of each weekday, so the window's weekday mix "
         "doesn't drift. Days are weighted by units; weekday effects are NOT removed (see README)."),
        ("Minimum baseline units", 500, "int", "Below this the baseline rate is too noisy to judge against."),
        ("Minimum units on the day to flag", 50, "int", "ASSUMPTION. Tiny days cannot show a meaningful spike. Tune it."),
        ("Minimum excess returned units to flag", 10, "int", "ASSUMPTION. Materiality: ignore statistically real but tiny spikes."),
        ("Calibration end date", date(2014, 12, 31), "date", "sigma_z is estimated on dates up to here; flags are counted after it."),
        ("Minimum moving ranges to estimate sigma_z", 20, "int", "ASSUMPTION. With fewer, sigma_z is too unstable; use 1 (plain p-chart)."),
    ]
    for r, (label, val, fmt, why) in enumerate(inputs, start=3):
        params.cell(r, 1, label).font = ARIAL
        c = params.cell(r, 2, val)
        c.font, c.fill = INPUT, KEY_FILL
        if fmt:
            c.number_format = FMT[fmt]
        params.cell(r, 3, why).font = NOTE
    params["A10"] = "First date with a full baseline window"
    params["B10"] = f"=MIN(Platform_Daily!$A$2:$A${P})+$B$4"
    params["C10"] = "Derived. No baseline (and no flag) before this date: the window would hold too little history."
    params["A10"].font, params["B10"].font, params["B10"].number_format, params["C10"].font = ARIAL, ARIAL, FMT["date"], NOTE
    params["A12"], params["A12"].font = "Per-group statistics (formulas)", BOLD
    hdr = ["Group", "Total units", "Days with sales", "Avg units/day", "sigma_z (Laney-style)",
           "Moving ranges used", "Overall return %", "Rise caught ~80% of the time at avg volume"]
    for j, h in enumerate(hdr, start=1):
        c = params.cell(13, j, h)
        c.font, c.fill = BOLD, HEAD_FILL
    cal = f'{M("A")},A{{r}},{M("B")},"<="&$B$8,{M("N")},">=0"'
    for r, g in enumerate(groups, start=14):
        vals = [g, f"=SUMIFS({M('C')},{M('A')},A{r})", f"=COUNTIFS({M('A')},A{r})", f"=B{r}/C{r}",
                f"=IF(F{r}<MAX(1,$B$9),1,MAX(1,SUMIFS({M('N')},{cal.format(r=r)})/F{r}/1.128))",
                f"=COUNTIFS({cal.format(r=r)})",
                f"=SUMIFS({M('D')},{M('A')},A{r})/B{r}",
                f'=IF(D{r}<$B$6,"n/a: average day is below the minimum units",'
                f"($B$3+0.84)*E{r}*SQRT(G{r}*(1-G{r})/D{r}))"]
        for j, (v, fmt) in enumerate(zip(vals, [None, "int", "int", "dec", "z", "int", "pct", "pct"]), start=1):
            c = params.cell(r, j, v)
            c.font = ARIAL
            if fmt:
                c.number_format = FMT[fmt]
    params.cell(G + 2, 1, "sigma_z = average |change in z-score| between consecutive sales days of the group / 1.128, "
                "on calibration dates. Laney-style: z is measured against the rolling baseline, not Laney's fixed "
                "centre line. Floored at 1, so the limit only ever widens; 1 if too few moving ranges.").font = NOTE
    params.cell(G + 3, 1, "Rise caught ~80% of the time = (k + 0.84) x sigma_z x binomial SE at the group's average "
                "daily volume. A rise of only k x sigma_z x SE is caught about half the time.").font = NOTE
    for col, w in zip("ABCDEFGH", [42, 14, 14, 13, 18, 18, 15, 38]):
        params.column_dimensions[col].width = w

    # Flag_Counts: alarm volume per rule after calibration (alarms, not confirmed false alarms).
    frow = []
    for r, g in enumerate(groups, start=2):
        ev = f'{M("A")},A{r},{M("B")},">"&Params!$B$8'
        frow.append([g, f"=COUNTIFS({ev})", f'=COUNTIFS({ev},{M("H")},">=0",{M("C")},">="&Params!$B$6)',
                     f"=COUNTIFS({ev},{M('Q')},TRUE)", f"=COUNTIFS({ev},{M('R')},TRUE)",
                     f'=IF(C{r}>0,E{r}/C{r}*100,"not monitorable daily")'])
    last = len(groups) + 1
    frow.append(["All groups", *[f"=SUM({c}2:{c}{last})" for c in "BCDE"], f'=IF(C{last + 1}>0,E{last + 1}/C{last + 1}*100,"")'])
    table(flags, ["Group", "Evaluation days", "Flaggable days (baseline + min units)", "Flags: p-chart",
                  "Flags: Laney", "Laney flags per 100 flaggable days"],
          frow, [None, "int", "int", "int", "int", "dec"], [12, 16, 34, 14, 13, 32])
    t = last + 1
    for c in flags[t]:
        c.font = BOLD
    extra = [("Evaluation dates", f'=COUNTIFS(Platform_Daily!$A$2:$A${P},">"&Params!$B$8)', "int"),
             ("Alarms expected from pure binomial noise", f"=C{t}*(1-NORMSDIST(Params!$B$3))", "dec"),
             ("Alarms per day: p-chart", f'=IF(B{t + 2}>0,D{t}/B{t + 2},"")', "dec"),
             ("Alarms per day: Laney-style", f'=IF(B{t + 2}>0,E{t}/B{t + 2},"")', "dec")]
    for k, (label, f, fmt) in enumerate(extra, start=t + 2):
        flags.cell(k, 1, label).font = ARIAL
        c = flags.cell(k, 2, f)
        c.font, c.number_format = ARIAL, FMT[fmt]
    flags.cell(t + 7, 1, "These are alarms, not confirmed false alarms: how many are real is unknown until "
               "labelled spikes are injected (Tier B). If the plain p-chart raises far more alarms than pure binomial "
               "noise predicts, and sigma_z > 1 for the high-volume groups, day-to-day noise is wider than the "
               "binomial model assumes. That is the argument for the Laney-style limit. Compare alarm volume with "
               "the team's capacity to investigate.").font = NOTE
    flags.column_dimensions["A"].width = 40

    # Today: the 30-second daily summary for a category manager.
    today["A1"], today["A1"].font = "Daily return-spike summary", TITLE
    today["A3"], today["A3"].font = "Date to review", BOLD
    today["B3"] = d(dates[-1])
    today["B3"].font, today["B3"].fill, today["B3"].number_format = INPUT, KEY_FILL, FMT["date"]
    today["C3"], today["C3"].font = "Type any date between the first and last order date.", NOTE
    dv = DataValidation(type="whole", operator="between", formula1=f"MIN(Platform_Daily!$A$2:$A${P})",
                        formula2=f"MAX(Platform_Daily!$A$2:$A${P})", showErrorMessage=True,
                        errorTitle="Date outside the data", error="Enter a date (no time) between the first and last order date.")
    today.add_data_validation(dv)
    dv.add("B3")
    pm = lambda col: f"=INDEX(Platform_Daily!${col}$2:${col}${P},MATCH($B$3,Platform_Daily!$A$2:$A${P},0))"  # noqa: E731
    block = [("Platform units", pm("B"), "int"), ("Platform returned units", pm("C"), "int"),
             ("Platform return %", pm("D"), "pct"), ("Platform baseline %", pm("G"), "pct"),
             ("Change vs baseline", '=IF(ISNUMBER(B8),B7-B8,"")', "pp"),
             ("Groups flagged (Laney)", f"=COUNTIFS({M('B')},$B$3,{M('R')},TRUE)", "int"),
             ("Groups flagged (plain p-chart)", f"=COUNTIFS({M('B')},$B$3,{M('Q')},TRUE)", "int")]
    for r, (label, f, fmt) in enumerate(block, start=5):
        today.cell(r, 1, label).font = ARIAL
        c = today.cell(r, 2, f)
        c.font, c.number_format = ARIAL, FMT[fmt]
    today["A13"], today["A13"].font = "Summary", BOLD
    today["B13"] = ('="On "&TEXT($B$3,"dd-mmm-yyyy")&" the platform return rate was "&TEXT(B7,"0.0%")'
                    '&IF(ISNUMBER(B8)," against a "&Params!$B$4&"-day baseline of "&TEXT(B8,"0.0%"),'
                    '" (no full baseline yet)")&". "&B10&" product group(s) flagged (above the Laney-style limit '
                    'and material). "&IF(ISNUMBER(F16),IF(F16>0,"Largest excess"&IF(H16,"",", not flagged")&'
                    '": group "&B16&" ("&TEXT(F16,"#,##0")&" returned units above expected; "&TEXT(D16,"0.0%")&'
                    '" vs baseline "&TEXT(E16,"0.0%")&").","No group returned more than expected."),"")')
    today["B13"].font = ARIAL
    heads = ["Rank", "Group", "Units", "Return %", "Baseline %", "Excess returned units", "Laney-style UCL",
             "Flagged?", "(index)"]
    for j, h in enumerate(heads, start=1):
        c = today.cell(15, j, h)
        c.font, c.fill = BOLD, HEAD_FILL
    src = dict(B="A", C="C", D="E", E="H", F="J", G="P", H="R")
    for k in range(1, len(groups) + 1):
        r = 15 + k
        today.cell(r, 1, k).font = ARIAL
        today.cell(r, 9, f'=IFERROR(MATCH(A{r},{M("U")},0),"")').font = NOTE
        for col, mc in src.items():
            c = today[f"{col}{r}"]
            c.value = f'=IF(ISNUMBER($I{r}),INDEX({M(mc)},$I{r}),"")'
            c.font = ARIAL
            c.number_format = {"C": FMT["int"], "D": FMT["pct"], "E": FMT["pct"], "F": FMT["dec"],
                               "G": FMT["pct"]}.get(col, "General")
    today.conditional_formatting.add(f"A16:H{15 + len(groups)}", FormulaRule(formula=["$H16=TRUE"], fill=RED_FILL))
    today.column_dimensions["A"].width = 30
    for col in "BCDEFGH":
        today.column_dimensions[col].width = 14
    today["I15"].font = NOTE

    # Weekly: raw material for YOUR mix-vs-rate analysis (deliberately left to you).
    table(weekly_ws, ["Week start (Mon)", "Group", "Units", "Returned units", "Return %"],
          [[d(w), g, u, ret, f"=D{i}/C{i}"] for i, (w, g, u, ret) in enumerate(weekly, start=2)],
          ["date", None, "int", "int", "pct"], [16, 8, 11, 14, 10])

    # Templates you fill in: one example row each, clearly marked.
    table(log, ["Flag date", "Group", "Return %", "Baseline %", "Excess returns", "Drill-down finding",
                "Likely root cause", "Confidence", "Interim fix", "Structural fix", "Status"],
          [["<date>", "<group>", None, None, None,
            'FORMAT EXAMPLE ONLY: "x% of the excess sits in N articles, one size, single-size orders"',
            "e.g. size chart runs small", "High / Medium / Low", "e.g. 'runs small' note on the product page",
            "e.g. brand re-measures and fixes the size chart", "Open / Fixed / Dropped"]],
          ["date", None, "pct", "pct", "int", None, None, None, None, None, None],
          [11, 7, 9, 10, 12, 50, 24, 11, 24, 34, 9])
    table(tracker, ["Issue ID", "Group / article", "Issue", "Evidence pack link", "Agreed fix", "Owner",
                    "Due date", "Status", "Return % pre", "Return % post", "Comparison group used"],
          [["<ID>", "<group> / <article>", "FORMAT EXAMPLE ONLY: e.g. one size returned at 2x the group's size profile",
            "<path to your evidence page>", "e.g. fix the size chart", "e.g. brand catalogue team (illustrative)",
            None, "Open / In progress / Done", None, None,
            "e.g. flagged-but-not-yet-fixed articles in the same group"]],
          [None, None, None, None, None, None, "date", None, "pct", "pct", None],
          [9, 16, 44, 20, 18, 26, 11, 11, 12, 12, 36])
    for ws in (log, tracker):
        for c in ws[2]:
            c.font = NOTE

    table(dq_ws, ["Rule", "Action", "Rows touched"], [list(r) for r in dq], [None, None, "int"], [52, 66, 14])

    # README sheet
    lines = [
        ("Returns-spike monitor (MVP): DMC 2016 fashion order lines", TITLE),
        ("Data: real order lines from a European online fashion retailer (prices in EUR; country not stated), "
         "Jan 2014 - Sep 2015, about 52% of units returned. No brand, return reason, geography or return date. "
         "It is NOT Myntra data.", ARIAL),
        ("productGroup stands in for Myntra's business type (BT). paymentMethod codes are undocumented: never "
         "call any of them COD.", ARIAL),
        ("", ARIAL),
        ("Sheets", BOLD),
        ("Today - pick a date, read the 30-second summary and the ranked list of groups.", ARIAL),
        ("Monitor_Daily - one row per group x day. Columns A-D are data; E-U are live formulas.", ARIAL),
        ("Params - every threshold, as blue input cells with the reason next to it; per-group sigma_z.", ARIAL),
        ("Flag_Counts - alarm volume per rule after calibration (compare it with the team's capacity).", ARIAL),
        ("Platform_Daily - all monitored groups combined (the JD's 'platform nominal return %').", ARIAL),
        ("Weekly - static weekly totals exported from SQL, for your mix-vs-rate analysis.", ARIAL),
        ("Anomaly_Log, Action_Tracker - templates for you to fill in (row 2 shows the format only; replace it).", ARIAL),
        ("DQ_Log - static export: every data-quality rule and how many rows it touched.", ARIAL),
        ("", ARIAL),
        ("Legend: blue text on yellow = input you may change; black = formula; grey italic = note or example.", ARIAL),
        ("Red rows = flagged by the Laney-style rule.", ARIAL),
        ("", ARIAL),
        ("Your work (not built for you on purpose) - full list in README.md", BOLD),
        *[(t, ARIAL) for t in TASKS],
    ]
    for r, (text, font) in enumerate(lines, start=1):
        readme.cell(r, 1, text).font = font
    readme.column_dimensions["A"].width = 120

    wb.save(XLSX)
    return len(daily), len(dates), len(groups)


if __name__ == "__main__":
    con = sqlite3.connect(DB)
    load(sys.argv[1], con)
    for row in con.execute("SELECT * FROM dq_log"):
        print("DQ  ", row)
    print("Top movers on last day (SQL):")
    for row in con.execute("SELECT * FROM v_top_movers WHERE order_date = (SELECT MAX(order_date) FROM v_daily)"):
        print("    ", row)
    print("Excel rows: %d monitor rows, %d dates, %d groups" % export(con))
    print("Wrote", DB.name, "and", XLSX.name)
