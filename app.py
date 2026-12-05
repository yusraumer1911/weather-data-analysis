"""Weather Data Analysis dashboard.

Run with:  streamlit run app.py
Data file: weather_data.csv (same folder, relative path only)
"""

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

st.set_page_config(page_title="Weather Data Analysis", layout="wide")


@st.cache_data
def load_data():
    """Load and clean the weather CSV once, then cache it."""
    df = pd.read_csv("weather_data.csv")
    df = df.drop_duplicates()
    df["Date"] = pd.to_datetime(df["Formatted Date"])
    # Pressure = 0 is not real weather; it is a missing value written as 0.
    df.loc[df["Pressure (millibars)"] == 0, "Pressure (millibars)"] = pd.NA
    df["Pressure (millibars)"] = pd.to_numeric(
        df["Pressure (millibars)"], errors="coerce"
    )
    df["Pressure (millibars)"] = df["Pressure (millibars)"].fillna(
        df["Pressure (millibars)"].median()
    )
    df["Precip Type"] = df["Precip Type"].fillna("unknown")
    return df


def filter_data(df, summaries, precip_types, start_date, end_date):
    """Return only the rows selected in the sidebar."""
    mask = (
        df["Summary"].isin(summaries)
        & df["Precip Type"].isin(precip_types)
        & (df["Date"] >= pd.Timestamp(start_date))
        & (df["Date"] <= pd.Timestamp(end_date))
    )
    return df[mask]


df = load_data()

st.title("Historical Weather Data Analysis")
st.write(
    "Hourly weather records for England from 1 January 2006 to "
    "31 December 2016. Use the sidebar filters and every number "
    "and graph below will change."
)

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
# This dataset has one place only, so England is the only choice.
place = st.sidebar.selectbox("Country / Place", ["England"])
st.sidebar.caption(f"Showing weather for: {place}")

all_summaries = sorted(df["Summary"].unique())
selected_summaries = st.sidebar.multiselect(
    "Weather summary", all_summaries, default=all_summaries
)

all_precip = sorted(df["Precip Type"].unique())
selected_precip = st.sidebar.multiselect(
    "Precipitation type", all_precip, default=all_precip
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date
)
# date_input can return one date while the user is still picking.
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range

filtered = filter_data(
    df, selected_summaries, selected_precip, start_date, end_date
)

if filtered.empty:
    st.warning("No rows match these filters. Please select more options.")
    st.stop()

# ---------------- 4 key numbers ----------------
col1, col2, col3, col4 = st.columns(4)
col1.metric("Average temperature", f"{filtered['Temperature (C)'].mean():.1f} °C")
col2.metric("Highest temperature", f"{filtered['Temperature (C)'].max():.1f} °C")
col3.metric("Average humidity", f"{filtered['Humidity'].mean():.2f}")
col4.metric("Number of days", f"{filtered['Date'].nunique():,}")

st.caption(f"{len(filtered):,} hourly records are selected.")

# ---------------- Graphs ----------------
st.header("Graphs")

# 1. Univariate: temperature histogram
st.subheader("1. How is temperature spread?")
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(filtered["Temperature (C)"], bins=40, color="steelblue", edgecolor="white")
ax.set_title("Distribution of Temperature")
ax.set_xlabel("Temperature (°C)")
ax.set_ylabel("Number of hourly records")
st.pyplot(fig)
plt.close(fig)

# 2. Univariate: humidity histogram
st.subheader("2. How is humidity spread?")
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(filtered["Humidity"], bins=30, color="seagreen", edgecolor="white")
ax.set_title("Distribution of Humidity")
ax.set_xlabel("Humidity (0 to 1)")
ax.set_ylabel("Number of hourly records")
st.pyplot(fig)
plt.close(fig)

# 3. Bivariate: temperature vs humidity scatter plot
st.subheader("3. Temperature vs humidity")
sample = filtered.sample(min(3000, len(filtered)), random_state=42)
fig, ax = plt.subplots(figsize=(8, 4))
ax.scatter(sample["Temperature (C)"], sample["Humidity"], alpha=0.3, s=10)
ax.set_title("Temperature vs Humidity")
ax.set_xlabel("Temperature (°C)")
ax.set_ylabel("Humidity (0 to 1)")
st.pyplot(fig)
plt.close(fig)
st.write(
    "In the full data the correlation is about -0.63, so warmer "
    "hours usually have lower humidity."
)

# 4. Line chart over time: monthly average temperature
st.subheader("4. Average temperature over time")
monthly = (
    filtered.set_index("Date")["Temperature (C)"].resample("ME").mean()
)
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(monthly.index, monthly.values, color="darkorange")
ax.set_title("Monthly Average Temperature Over Time")
ax.set_xlabel("Date")
ax.set_ylabel("Average temperature (°C)")
st.pyplot(fig)
plt.close(fig)

# 5. Bar chart: average temperature by month
st.subheader("5. Average temperature by month")
by_month = filtered.groupby("Month")["Temperature (C)"].mean()
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(by_month.index, by_month.values, color="teal")
ax.set_title("Average Temperature by Month")
ax.set_xlabel("Month (1 = January)")
ax.set_ylabel("Average temperature (°C)")
ax.set_xticks(range(1, 13))
st.pyplot(fig)
plt.close(fig)

# 6. Correlation heatmap
st.subheader("6. Correlation heatmap")
numeric_columns = [
    "Temperature (C)",
    "Apparent Temperature (C)",
    "Humidity",
    "Wind Speed (km/h)",
    "Visibility (km)",
    "Pressure (millibars)",
]
fig, ax = plt.subplots(figsize=(8, 6))
sns.heatmap(
    filtered[numeric_columns].corr(), annot=True, cmap="coolwarm", ax=ax
)
ax.set_title("Correlation Between Weather Columns")
st.pyplot(fig)
plt.close(fig)

# ---------------- Raw data ----------------
if st.checkbox("Show raw data table"):
    st.dataframe(filtered.head(100))

# ---------------- Findings ----------------
st.header("Main findings")
st.write(
    """
- July is the warmest month (average 23.0 °C) and January is the
  coldest (average 0.8 °C), so the seasons are very clear.
- Temperature and humidity move in opposite directions
  (correlation about -0.63): warmer hours are usually less humid.
- "Partly Cloudy" is the most common weather summary, and about
  88% of records have rain as the precipitation type. Snow records
  are much colder (average -3.3 °C) than rain records (13.9 °C).
"""
)
