# Palmer Penguins Dashboard

An interactive Streamlit dashboard for exploring the Palmer Penguins dataset.
It complements the TP3 notebook and uses the same general preparation logic:
- Preserve the original dataset.
- Remove exact duplicate rows from a working copy.
- Exclude incomplete physical-measurement/species records from measurement analysis.
- Exclude missing sex only from sex-specific comparisons.
- Do not automatically remove potential outliers.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app downloads the Palmer Penguins CSV from the official project GitHub repository when it starts.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository and upload `app.py`, `requirements.txt`, and `README.md`.
2. Open Streamlit Community Cloud and connect your GitHub account.
3. Select this repository and the `app.py` file.
4. Deploy the app.

## Data source

Palmer Penguins project: https://allisonhorst.github.io/palmerpenguins/

This dashboard is an educational descriptive-analysis project. Correlation and group differences are descriptive and do not establish causation.
