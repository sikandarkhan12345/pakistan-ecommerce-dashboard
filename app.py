import matplotlib.pyplot as plt
import streamlit as st
import charts
from filters import apply_filters, load_data

st.set_page_config(page_title="Pakistan E-Commerce Dashboard", layout="wide")

@st.cache_resource(show_spinner="Loading data...")
def get_data():
    return load_data()

df = get_data()
st.title("Pakistan E-Commerce Dashboard")
st.write("Explore what sells, how people pay and how orders end, 2016 to 2018. "
         "Revenue is price × quantity − discount for completed items.")

first, last = df["created_at"].min().date(), df["created_at"].max().date()
low, high = float(df["price"].min()), float(df["price"].max())
KEYS = ["dates", "category", "payments", "statuses", "prices", "search"]

def reset():
    for key in KEYS:
        st.session_state.pop(key, None)

with st.sidebar:
    st.header("Filters")
    dates = st.date_input("Date range", (first, last), first, last, key="dates")
    category = st.multiselect("Category", sorted(df["category"].cat.categories), key="category")
    payments = st.multiselect("Payment method", sorted(df["payment_method"].cat.categories), key="payments")
    statuses = st.multiselect("Order status", sorted(df["status_group"].cat.categories), key="statuses")
    prices = st.slider("Price range (PKR)", low, high, (low, high), key="prices")
    search = st.text_input("Search product (SKU)", key="search")
    st.button("Reset filters", on_click=reset)

data = apply_filters(df, dates, category, payments, statuses, prices, search)
if data.empty:
    st.warning("No records match these filters.")
    st.stop()

done = data[data["status_group"] == "Completed"]
monthly = done.resample("MS", on="created_at")["revenue"].sum()
kpis = [("Item records", f"{len(data):,}"),
        ("Completed revenue", f"PKR {done['revenue'].sum()/1e6:,.1f}M"),
        ("Average item price", f"PKR {data['price'].mean():,.0f}"),
        ("Cancelled", f"{(data['status_group'] == 'Cancelled').mean():.1%}"),
        ("Best month", monthly.idxmax().strftime("%b %Y") if len(monthly) else "n/a"),
        ("Weakest month", monthly.idxmin().strftime("%b %Y") if len(monthly) else "n/a")]
for start in (0, 3):
    for col, (label, value) in zip(st.columns(3), kpis[start:start + 3]):
        col.metric(label, value)

def show(*funcs):
    for col, func in zip(st.columns(len(funcs)), funcs):
        frame = done if func in (charts.line, charts.bar, charts.area) else data
        if frame.empty:
            col.info("Needs completed orders.")
            continue
        fig = func(frame)
        col.pyplot(fig)
        plt.close(fig)

st.header("Sales over time")
show(charts.line, charts.area)
st.header("Categories and payments")
show(charts.bar, charts.pie)
show(charts.count, charts.histogram)
st.header("Prices and relationships")
show(charts.box, charts.violin)
show(charts.scatter, charts.heatmap)
