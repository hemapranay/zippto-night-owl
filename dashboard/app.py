from pathlib import Path
import pandas as pd, plotly.express as px, streamlit as st

st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl")

@st.cache_data
def load():
    return pd.read_parquet(Path(__file__).parent / "orders.parquet")

df = load()
for col, label in [("city","City"), ("hour_band","Hour band (IST)"),
                   ("week_start","Week"), ("experiment_group","Experiment group")]:
    pick = st.sidebar.multiselect(label, sorted(df[col].dropna().unique()))
    if pick:
        df = df[df[col].isin(pick)]
if df.empty:
    st.warning("No orders match these filters.")
    st.stop()

repeat = (df.groupby("customer_id").size() >= 2).mean() * 100
k = st.columns(6)
k[0].metric("Orders", f"{len(df):,}")
k[1].metric("GMV", f"₹{df.gmv.sum()/1e7:.2f} Cr")
k[2].metric("AOV", f"₹{df.gmv.mean():.0f}")
k[3].metric("Margin / order", f"₹{df.margin.mean():.2f}")
k[4].metric("Repeat rate", f"{repeat:.1f}%")
k[5].metric("On-time", f"{df.on_time.mean()*100:.1f}%")

def summary(by):
    return df.groupby(by).agg(orders=("order_id","size"), gmv=("gmv","sum"),
        aov=("gmv","mean"), margin_per_order=("margin","mean"),
        on_time=("on_time","mean")).reset_index()

weekly = summary(["week_start","hour_band"])
metric = st.selectbox("Weekly trend", ["orders","gmv","aov","margin_per_order","on_time"])
st.plotly_chart(px.line(weekly, x="week_start", y=metric, color="hour_band", markers=True))

st.subheader("Drill down: city → store → orders")
st.dataframe(summary("city"), hide_index=True)
city = st.selectbox("City", sorted(df.city.unique()))
df = df[df.city == city]
st.dataframe(summary("store_id"), hide_index=True)
store = st.selectbox("Store", sorted(df.store_id.unique()))
st.dataframe(df[df.store_id == store].sort_values("created_ist", ascending=False)
    [["order_id","created_ist","gmv","refund_amount","margin","on_time"]].head(500), hide_index=True)
st.caption("Night store cost is spread over night orders by city and week. Repeat rate = customers with 2+ orders in the selection.")
