
# PowerAI × Avarn – Crisis Solutions Dashboard (Streamlit)

An interactive dashboard for multi-incident management: market sizing, competitors, AI product modules, incident training, media coverage profiling, relationship intelligence, resource map, and ROI.

## Quickstart
```bash
python -m venv .venv
./.venv/Scripts/activate   # Windows
# or: source .venv/bin/activate  # macOS/Linux

python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

The app ships with **sample CSV templates** and supports **uploading your own** via the sidebar.

## CSV Templates
- `media_outlets.csv` – outlet, region, bias index, topic focus
- `journalists.csv` – journalist profiles and stats
- `relationships.csv` – corporate-media relationship logs
- `kpi_history.csv` – historical KPI scores
- `incidents_sample.csv` – sample lat/lon resources for the map

## Notes
- Coverage Prediction, Media Profiling, Journalist Analytics, and Relationship Intelligence are demo modules based on the Beredskap 360 concept. Replace scoring with real models as needed.
- For production, connect real data sources (APIs) and add authentication.
