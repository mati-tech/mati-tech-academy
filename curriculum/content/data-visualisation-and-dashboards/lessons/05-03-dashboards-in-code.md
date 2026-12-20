---
title: Dashboards in code
module: 5
position: 3
minutes: 30
objectives:
  - Build a dashboard app with Streamlit or Dash
  - Add filters and caching
  - Deploy a dashboard
skills: [dashboard-development, charting-with-python]
sources:
  - title: "Streamlit documentation"
    url: https://docs.streamlit.io/
  - title: "Dash documentation"
    url: https://dash.plotly.com/
  - title: "Streamlit: Caching overview"
    url: https://docs.streamlit.io/develop/concepts/architecture/caching
---

## Why this matters

BI tools are great for standard business reporting, but sometimes you need custom logic, Python models (forecasts, machine learning), unusual interactions or a free, version-controlled app. Python frameworks such as **Streamlit** and **Dash** turn scripts into interactive web dashboards with little web development.

## Streamlit in a few lines

Install with `pip install streamlit plotly pandas`, save as `app.py`, run `streamlit run app.py`:

```text
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Shop dashboard", layout="wide")

@st.cache_data(ttl=600)                          # reuse results for 10 minutes
def load_orders():
    return pd.read_csv("orders.csv", parse_dates=["date"])

orders = load_orders()

with st.sidebar:
    regions = st.multiselect("Region", sorted(orders["region"].unique()), default=None)
    start, end = st.date_input("Period", (orders["date"].min(), orders["date"].max()))

df = orders[(orders["date"].dt.date >= start) & (orders["date"].dt.date <= end)]
if regions:
    df = df[df["region"].isin(regions)]

st.title("Orders overview")
st.caption(f"Data as of {orders['date'].max():%d %b %Y}. Source: shop database.")
c1, c2, c3 = st.columns(3)
c1.metric("Revenue", f"{df['amount'].sum():,.0f} ₽")
c2.metric("Orders", f"{len(df):,}")
c3.metric("Average order", f"{df['amount'].mean():,.0f} ₽")

daily = df.groupby(df["date"].dt.date)["amount"].sum().reset_index()
st.plotly_chart(px.line(daily, x="date", y="amount", title="Daily revenue"), use_container_width=True)
st.dataframe(df.sort_values("date", ascending=False).head(50))
```

(Not run here: Streamlit isn't installed in the course environment; the code follows the Streamlit documentation.)

How Streamlit works: the script reruns from top to bottom on every interaction; widgets return their current values; `st.cache_data` stores expensive results (data loading, aggregations) so reruns stay fast; `st.session_state` keeps values between reruns.

## Dash

**Dash** (by Plotly) uses explicit layouts and **callbacks**: functions that run when an input (a dropdown) changes and update outputs (a chart). It's more code than Streamlit but gives finer control over layout and behaviour for larger apps.

## Making it production-ready

- **Data access**: query aggregated data from the database (SQLAlchemy, connection pooling); keep credentials in environment variables or Streamlit secrets, never in the code.
- **Caching** with sensible expiry, and a visible "data as of" time.
- **Authentication**: put the app behind your organisation's login (Streamlit Community Cloud viewer authentication, an identity-aware proxy, or a platform with authentication); add row-level filters in code for sensitive data.
- **Testing**: test data functions separately from the UI.
- **Deploying**: Streamlit Community Cloud (public apps), containers on Render, a cloud service or an internal server; pin dependencies in `requirements.txt`.
- **Performance**: aggregate before plotting, limit table sizes, avoid reloading large files on every rerun.

## Code or BI tool?

| Choose code when | Choose a BI tool when |
| --- | --- |
| Custom calculations, models or interactions | Standard business metrics and reports |
| The team writes Python; Git-based workflow | Analysts and business users build and edit |
| Embedding in your own product | Self-service exploration for many users |
| Free and open source matters | Enterprise sharing, governance and licences exist |

## Common mistakes

- **Loading the full dataset on every interaction** without caching.
- **Credentials in the source code.**
- **No authentication** for internal data.
- **Rebuilding a BI tool** in code when Metabase or Power BI would do.

## Try it

Plan a Streamlit dashboard for monitoring a machine-learning model's predictions in production: inputs, KPIs, charts and caching.

Possible answer: sidebar filters for date range and model version; KPIs: predictions per day, average confidence, share of low-confidence predictions, accuracy on labelled samples; charts: daily accuracy with a threshold line, distribution of a key input feature this week vs training data (drift), confusion matrix; data loaded from the predictions table with `st.cache_data(ttl=3600)` and aggregated in SQL; behind company login.

## Summary

- Streamlit turns Python scripts into interactive dashboards; Dash offers callbacks and finer control.
- Cache data, show freshness, keep credentials out of code, and add authentication and tests.
- Choose code for custom logic and Git workflows, BI tools for standard self-service reporting.

## Key terms

- **Streamlit:** Python framework for data apps that rerun on interaction.
- **Dash:** Plotly's framework for analytical web apps with callbacks.
- **Callback:** A function run when an input changes.
- **Cache:** Stored results reused to save time.
- **Secrets:** Credentials stored outside the code.
