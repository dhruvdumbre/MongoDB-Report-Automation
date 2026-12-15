#Streamlit dashboard
from datetime import date, timedelta

import plotly.express as px
import streamlit as st
from pymongo.errors import PyMongoError
import config

from queries import REPORTS, run_report

st.set_page_config(page_title = "Insurance Reports", layout = "wide")
st.title("📊 Insurance Report Dashboard")
st.caption("Predefined, read-only reports. Fake demo data.")
if config.DEMO_MODE:
    st.warning("DEMO MODE: using an in-memory fake database."
               "Data is not saved and no real MongoDB is involved.")

# sidebar: choose report + dates
with st.sidebar:
    st.header("Report settings")
    report_key = st.selectbox(
        "Report",
        options = list(REPORTS),
        format_func=lambda key: REPORTS[key]["title"],   # show nice names
    )
    today = date.today()
    date_range = st.date_input("Date range",
                               value=(today - timedelta(days=30), today))
    run_clicked = st.button("Run report", type="primary")

st.info(REPORTS[report_key]["description"])

# ---------------- Run the report when the button is clicked ----------------
if run_clicked:
    if len(date_range) != 2:
        st.warning("Please select both a start and an end date.")
    else:
        start, end = date_range
        try:
            df = run_report(report_key, start, end)
            # session_state remembers the result, so the page doesn't go blank
            # when the user clicks Download (Streamlit re-runs the script).
            st.session_state["result"] = {"df": df, "key": report_key,
                                          "start": start, "end": end}
        except ValueError as err:
            st.error(f"Invalid input: {err}")
        except PyMongoError:
            st.error("Could not reach the database. Is Docker/MongoDB running?")

# ---------------- Show the saved result ----------------
result = st.session_state.get("result")
if result is None:
    st.write("👈 Pick a report and dates, then click **Run report**.")
elif result["df"].empty:
    st.warning("No data found for this date range. Try a wider range.")
else:
    df, key = result["df"], result["key"]
    report = REPORTS[key]
    missing = [c for c in report["columns"] if c not in df.columns]
    if missing:
        st.error(f"Result is missing columns {missing}. Check REPORTS['{key}'] in queries.py.")
        st.stop()
    label_col, value_col = report["label"], report["value"]
    report = REPORTS[key]
    problems = [c for c in report["columns"] if c not in df.columns or df[c].isna().all()]
    if problems:
        st.error(f"Columns {problems} are empty. Check REPORTS['{key}'] and its pipeline in queries.py.")
        st.stop()

    st.subheader(f"{report['title']}  ({result['start']} → {result['end']})")

    # KPI cards
    top_row = df.loc[df[value_col].idxmax()]
    c1, c2, c3 = st.columns(3)
    c1.metric(f"Total {value_col}", f"{df[value_col].sum():,.0f}")
    c2.metric("Rows returned", len(df))
    c3.metric(f"Highest ({label_col})", f"{top_row[label_col]}",
              f"{top_row[value_col]:,.0f}", delta_color="off")

    # Chart
    if report["chart"] == "line":
        fig = px.line(df, x=label_col, y=value_col, markers=True)
    else:
        fig = px.bar(df, x=label_col, y=value_col, text_auto=True)
    st.plotly_chart(fig)

    # Table + CSV download
    st.dataframe(df, hide_index=True)
    st.download_button(
        "⬇️ Download CSV",
        data=df.to_csv(index=False),
        file_name=f"{key}_{result['start']}_to_{result['end']}.csv",
        mime="text/csv",
    )