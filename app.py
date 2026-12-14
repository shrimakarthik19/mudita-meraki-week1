"""Mudita Meraki Sales Dashboard."""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


TITLE = "Mudita Meraki Sales Dashboard"
SAMPLE = Path(__file__).with_name("mudita_meraki_sample_sales.csv")
COLUMNS = [
    "date", "order_id", "product", "fragrance",
    "channel", "quantity", "unit_price", "discount_amount",
]


def prepare_sales(records):
    """Keep the original table intact and build a numeric copy for analysis."""
    data = records.apply(lambda column: column.str.strip())
    data["date"] = pd.to_datetime(data["date"], format="%Y-%m-%d", errors="coerce")
    for name in ["quantity", "unit_price", "discount_amount"]:
        numbers = pd.to_numeric(data[name], errors="coerce")
        data[name] = numbers.where((numbers >= 0) & (numbers < float("inf")))

    invalid = data.isna()
    invalid["quantity"] |= (data["quantity"] % 1 != 0) | (data["quantity"] == 0)
    for name in ["unit_price", "discount_amount"]:
        invalid[name] |= data[name].round(2) != data[name]

    if invalid.any().any():
        st.error("Check the following fields in your CSV before viewing sales metrics.")
        for name in invalid.columns[invalid.any()]:
            rows = invalid.index[invalid[name]] + 2  # The first CSV row is the header.
            st.text(f"{name} — CSV rows " + ", ".join(map(str, rows[:10])))
        st.caption("Fill in all fields. Use YYYY-MM-DD dates, positive whole quantities "
                   "and nonnegative prices and discounts with up to two decimal places.")
        st.stop()

    # Work in cents so that two equal sales totals always tie.
    data["quantity"] = data["quantity"].map(int).astype(object)
    price = (data["unit_price"] * 100).round().map(int).astype(object)
    data["discount"] = (data["discount_amount"] * 100).round().map(int).astype(object)
    gross = data["quantity"] * price
    if (data["discount"] > gross).any():
        st.error("A discount exceeds the row's quantity times its unit price. Check the CSV.")
        st.stop()
    data["net"] = gross - data["discount"]
    return data


def reset_filters():
    for key in ["dates", "channel", "product", "fragrance"]:
        st.session_state.pop(key, None)


def filter_sales(data):
    first, last = data["date"].min().date(), data["date"].max().date()
    with st.container(horizontal=True, vertical_alignment="bottom"):
        dates = st.date_input("Date range", (first, last), min_value=first, max_value=last,
                              format="MM/DD/YYYY", key="dates")
        choices = {}
        for field in ["channel", "product", "fragrance"]:
            choices[field] = st.multiselect(
                field.title(), sorted(data[field].unique()), key=field,
                placeholder=f"All {field}s",
            )
        st.button("Reset", icon=":material/restart_alt:", on_click=reset_filters)

    if dates and len(dates) == 1:
        st.info("Choose an end date. Select the same day twice to see just one day.")
        st.stop()
    if dates:
        data = data[data["date"].dt.date.between(*dates)]
    for field, selected in choices.items():
        if selected:
            data = data[data[field].isin(selected)]
    if data.empty:
        st.info("No sales match these filters. Try a wider date range or select Reset.")
        st.stop()
    return data


def show_metrics(data):
    net = data["net"].sum() / 100
    orders = data["order_id"].nunique()
    cards = st.columns(5)
    cards[0].metric("Net sales", f"${net:,.2f}", border=True, icon=":material/payments:",
                    help="Quantity × unit price, minus the discount on each row.")
    cards[1].metric("Orders", f"{orders:,}", border=True, icon=":material/receipt_long:",
                    help="Each order ID counts once, even when it has multiple items.")
    cards[2].metric("Units sold", f"{data['quantity'].sum():,}", border=True,
                    icon=":material/inventory_2:")
    cards[3].metric("Avg. order value", f"${net / orders:,.2f}", border=True,
                    icon=":material/shopping_bag:", help="Filtered net sales divided by matching orders.")
    cards[4].metric("Discounts", f"${data['discount'].sum() / 100:,.2f}", border=True,
                    icon=":material/sell:")


def sales_trend(data):
    st.subheader("Net sales over time", anchor=False)
    st.caption("Daily totals on dates with sales")
    daily = data.groupby("date", as_index=False)["net"].sum()
    daily["sales"] = daily["net"].astype(float) / 100
    base = alt.Chart(daily).encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %d", tickCount=5, labelOverlap=True)),
        y=alt.Y("sales:Q", title=None, axis=alt.Axis(format="$,.2~f", tickCount=5)),
        tooltip=[alt.Tooltip("date:T", title="Date", format="%b %d, %Y"),
                 alt.Tooltip("sales:Q", title="Net sales", format="$,.2f")],
    )
    area = base.mark_area(color=alt.Gradient(
        gradient="linear", x1=0, y1=0, x2=0, y2=1,
        stops=[alt.GradientStop(offset=0, color="#91cbb5"),
               alt.GradientStop(offset=1, color="#fcfbf7")],
    ))
    line = base.mark_line(color="#206151", strokeWidth=3,
                          point=alt.OverlayMarkDef(size=65, fill="#fcfbf7", stroke="#206151"))
    chart = (area + line).properties(height=220).configure_view(stroke=None)
    st.altair_chart(chart, width="stretch", theme=None)
    peak = daily["sales"].max()
    days = daily.loc[daily["sales"] == peak, "date"].dt.strftime("%b %d, %Y")
    st.caption(f"Peak daily sales of ${peak:,.2f} on " + ", ".join(days))


def fragrance_chart(data):
    with st.container(horizontal=True, vertical_alignment="center"):
        st.subheader("Top fragrances", anchor=False)
        metric = st.segmented_control("Rank fragrances by", ["Net sales", "Units"],
                                      default="Net sales", required=True, label_visibility="collapsed")
    totals = data.groupby("fragrance", as_index=False)[["net", "quantity"]].sum()
    totals["sales"] = totals["net"].astype(float) / 100
    totals["quantity"] = pd.to_numeric(totals["quantity"])
    field = "sales" if metric == "Net sales" else "quantity"
    totals = totals.sort_values([field, "fragrance"], ascending=[False, True])
    best = totals[field].max()
    leaders = totals.loc[totals[field] == best, "fragrance"].tolist()
    st.caption("Ranked by " + metric.lower() + (" · Top 10" if len(totals) > 10 else ""))
    # Include all joint leaders, even when there are more than ten.
    visible = totals.head(max(10, len(leaders)))
    base = alt.Chart(visible).encode(
        y=alt.Y("fragrance:N", sort=visible["fragrance"].tolist(), title=None,
                axis=alt.Axis(domain=False, ticks=False, labelPadding=10, labelFontSize=13)),
        x=alt.X(f"{field}:Q", axis=None, scale=alt.Scale(domain=[0, best * 1.35 or 1])),
        tooltip=[alt.Tooltip("fragrance:N", title="Fragrance"),
                 alt.Tooltip("sales:Q", title="Net sales", format="$,.2f"),
                 alt.Tooltip("quantity:Q", title="Units")],
    )
    bars = base.mark_bar(size=25, cornerRadiusEnd=5).encode(
        color=alt.condition(alt.datum[field] == best, alt.value("#b66438"), alt.value("#408474"))
    )
    labels = base.mark_text(align="left", dx=7, fontSize=13, color="#193c34").encode(
        text=alt.Text(f"{field}:Q", format="$,.2f" if field == "sales" else ",d")
    )
    chart = (bars + labels).properties(height=max(220, len(visible) * 34)).configure_view(stroke=None)
    st.altair_chart(chart, width="stretch", theme=None)
    label = "Leader" if len(leaders) == 1 else "Tied for first"
    value = f"${best:,.2f}" if field == "sales" else f"{best:,} units"
    st.text(f"{label} by {metric.lower()} — {', '.join(leaders)} ({value})")


st.set_page_config(page_title=TITLE, page_icon="🕯️", layout="wide")

with st.container(horizontal=True, vertical_alignment="center"):
    st.title(TITLE, anchor=False)
    with st.popover("Upload CSV", icon=":material/upload:", type="primary"):
        uploaded = st.file_uploader("Choose a sales CSV", type="csv", on_change=reset_filters)
        st.write("Use these column names in any order.")
        st.caption(", ".join(COLUMNS))
        st.caption("Remove the upload to return to the fictional sample.")

# Keep the original sample on disk. An upload only changes the current view.
source = SAMPLE if uploaded is None else uploaded
with st.container(horizontal=True, vertical_alignment="center"):
    if uploaded is None:
        st.badge("Fictional sample data", color="orange", icon=":material/info:")
    else:
        st.badge("Uploaded CSV", color="primary", icon=":material/upload_file:")
    st.text(source.name)

try:
    # Keep the original spelling, leading zeros and decimal places in the table.
    sales = pd.read_csv(source, dtype=str, keep_default_na=False)
except pd.errors.EmptyDataError:
    st.error("This CSV is empty. Include a header row and at least one sales record.")
    st.stop()
except (pd.errors.ParserError, UnicodeDecodeError):
    st.error("Unable to read this file. Save it as a comma-separated UTF-8 CSV and try again.")
    st.stop()
except OSError:
    st.error(f"Could not open {SAMPLE.name}. Place it next to app.py or upload a CSV.")
    st.stop()

missing = [name for name in COLUMNS if name not in sales.columns]
extra = [name for name in sales.columns if name not in COLUMNS]
if missing or extra:
    st.error("The CSV must have the same eight columns as the sample.")
    if missing:
        st.text("Missing required columns: " + ", ".join(missing))
    if extra:
        st.text("Unexpected columns: " + ", ".join(extra))
    st.stop()

# Treat rows of empty cells as blank, even when the CSV contains commas.
sales = sales.replace(r"^\s*$", pd.NA, regex=True).dropna(how="all")
if sales.empty:
    st.error("This CSV has column names but no sales records. Add at least one data row.")
    st.stop()

filtered = filter_sales(prepare_sales(sales))
show_metrics(filtered)

trend, scents = st.columns(2, border=True)
with trend:
    sales_trend(filtered)
with scents:
    fragrance_chart(filtered)

# Show only the original records that match the current filters.
sales = sales.loc[filtered.index]
with st.container(horizontal=True, vertical_alignment="center"):
    st.subheader("Sales records", anchor=False, width="content")
    row_count = len(sales)
    row_label = "row" if row_count == 1 else "rows"
    st.markdown(f"**{row_count:,} {row_label}** · {len(sales.columns)} columns", width="content")

st.dataframe(sales[COLUMNS], hide_index=True, width="stretch", height=515)
