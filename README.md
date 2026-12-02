# 📊 Executive BI Dashboard – Superstore Sales

**🔗 Live app:** `https://bi-executive-dashboard-g7hksttsdfhytldnxuadat.streamlit.app/`

An interactive Streamlit + Plotly dashboard for executives to monitor sales, profit and margin across regions, segments, categories and shipping modes.

## Dataset
- **Superstore Sales** (Tableau sample retail data, Canadian version) – **8,399 real order lines, 2009–2012, 21 columns**.
- Public dataset widely distributed on Kaggle; this copy comes from the open GitHub mirror `curran/data` (`superstoreSales/superstoreSales.csv`).
- Stored in `data/superstore_sales.csv` and loaded through a relative path with `@st.cache_data`.

## Features
| Requirement | Implementation |
|---|---|
| ≥3 sidebar filters + empty-state | Year slider, Region, Segment, Category, Ship Mode; warning + `st.stop()` when no rows match |
| 3–5 KPI cards with deltas | Sales & Profit (YoY), Margin (vs overall), Orders, Avg Order Value |
| 3+ interactive Plotly visuals | Trend line, Comparison bar (switchable dimension), Discount-vs-Profit scatter with OLS trendline, Region→Province→Category sunburst drilldown |
| Automated insight callout | Text generated from the *currently filtered* data |
| Filtered CSV download | `st.download_button` |

## Run locally (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Screenshots
![Overview](screenshots/overview.png)
![Drilldown](screenshots/drilldown.png)

## 3 Actionable Business Recommendations
1. **Fix or reprice Furniture.** It generates $5.18M in sales (35% of revenue) but only $117K profit (2.3% margin), versus 14.8% for Technology. Tables (−$99K) and Bookcases (−$34K) are loss-making; renegotiate supplier cost, raise prices or cap discounts on them.
2. **Cap discounts at ~5%.** Average profit per order line falls from $231 (0–2% discount) to $124 (9–10%) – a 46% drop – so deep discounts erode margin without clear volume benefit.
3. **Move bulky freight off Delivery Truck.** Truck shipments carry $6.2M sales but only a 4.3% margin, versus 14.7% for Regular Air. Review shipping-cost pass-through, minimum order values for truck delivery and carrier contracts; also review Nunavut (2.4% margin) and West (8.3%), the weakest regions.

*(Figures computed from the full 2009–2012 dataset.)*

## Project structure
```
app.py  requirements.txt  .gitignore  README.md
.streamlit/config.toml    data/superstore_sales.csv
```
