# Marketing Campaign Dashboard (Prototype)

This is a web-based interactive dashboard designed for business users to explore customer segments and campaign conversion rates.

## Prerequisites

- Python 3.8+

## How to Run Locally

1. **Clone the repository / Extract the folder**
   Make sure you are in the project root directory.

2. **Install the required dependencies**
   It is recommended to use a virtual environment.

   ```bash
   pip install -r requirements.txt

   ```

3. **Run the dashboard**
   ```bash
   streamlit run app.py
   ```

The app reads `data/datascience-full.csv` (same bank-marketing dataset used in `Problem_1_Analysis.ipynb`), so keep the `data/` folder next to `app.py`.

## What's in the dashboard

- **Filters** (sidebar): job, education, month, previous campaign outcome, age range.
- **KPIs**: total customers reached, conversions, conversion rate, average call duration — all recalculated live from the current filter selection.
- **Charts**: conversion rate by job / education / month, and a duration-vs-balance scatter split by outcome — the same views explored in Problem 1's EDA section.
- **Compare Two Segments**: pick a column (job, education, marital, age group, poutcome, month) and two values to see their conversion rates side by side.
- **Drill-down table**: the filtered rows, with a CSV download button.
- **Model insight callout**: a static summary of the Problem 1 finding that the top-scored 25% of customers convert at ~41.6% vs. an ~11.7% baseline.

## Architecture, data flow & tech-stack notes

**Stack**: Streamlit + pandas + Plotly, single `app.py` file, no backend/API layer.

- **Why Streamlit**: this is a prototype for internal business users, not a public product. Streamlit turns a pandas script into a browser dashboard with filters/widgets without writing any HTML/JS, which keeps it fast to build and easy for anyone with the analysis notebook's skillset to maintain later.
- **Data flow**: `datascience-full.csv` (the cleaned dataset from Problem 1) → loaded and cached with `@st.cache_data` → sidebar widgets filter the in-memory DataFrame → KPIs/charts/table all recompute from that filtered DataFrame on every widget interaction. There's no database and no write-back; it's a read-only exploration tool.
- **Why no trained model in the app**: the dashboard surfaces the *findings* from Problem 1 (which segments convert best) rather than re-running the classifier live. This keeps the app simple and avoids shipping a pickled model / retraining pipeline for a prototype. The "Model Insight" box is the one place model output is referenced, as a static text summary.

**Trade-offs / what I'd improve with more time**:
- Data is loaded from a local CSV; in a real deployment this would come from a data warehouse table refreshed on a schedule, with the model score joined in per customer instead of hardcoded as a text callout.
- No automated tests — for a throwaway prototype this seemed like reasonable scope, but a real version would want at least a smoke test that the app loads and filters don't crash on edge cases (e.g., empty filter selection).
- Segment comparison is limited to two segments and one grouping column at a time; a more mature version might let users pick multiple columns or save/share a filtered view.
- Everything lives in one file for simplicity; if this grew past a prototype I'd split data loading, chart building, and layout into separate modules.
