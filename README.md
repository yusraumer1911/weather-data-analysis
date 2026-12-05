# Weather Data Analysis

Analyze and visualize historical weather data using Python, a Jupyter
notebook, and a Streamlit dashboard.

**Student:** BSAI A2, Roll No. 26F-AI-094

**Live app:** PASTE YOUR STREAMLIT LINK HERE

## Dataset

- Source: Kaggle — *Climate of England _ Professional Reforms.csv*
  (https://www.kaggle.com/code/ariohakhamanesh/analysis-of-uk-weather-dataset)
- This is the fallback dataset from the assignment. The first-choice
  dataset could not be downloaded without Kaggle account permission.
- The downloaded CSV is renamed to `weather_data.csv`.
- Size: 96,453 hourly records, 14 columns, England,
  1 January 2006 to 31 December 2016.

## 3 Key Findings

1. **Seasons are very clear:** July is the warmest month
   (average 23.0 °C) and January is the coldest (average 0.8 °C).
2. **Warmer hours are less humid:** temperature and humidity have a
   correlation of about -0.63.
3. **Cloudy and rainy weather is most common:** "Partly Cloudy" is the
   most common summary (about 33% of hours), rain is the precipitation
   type in about 88% of records, and snow records are much colder
   (average -3.3 °C) than rain records (average 13.9 °C).

## Files

- `analysis.ipynb` — full notebook analysis with questions, cleaning,
  graphs, answers and conclusion.
- `app.py` — Streamlit dashboard with sidebar filters, 4 key numbers
  and 6 graphs.
- `weather_data.csv` — the dataset used by both files.
- `requirements.txt` — Python packages needed to run the app.

## How to Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local link shown in the terminal.
