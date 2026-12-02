# 📊 Egypt Retail Executive BI Dashboard (BIDM – Assignment 3)

An interactive Business Intelligence & OLAP Analytics web application built with **Streamlit**, **Plotly**, **Pandas**, and **Statsmodels**. Designed for executive decision-making across 5 Egyptian retail branches (`Cairo`, `Alexandria`, `Giza`, `New Capital`, and `Mansoura`) from 2025 to 2026.

🔗 **Live Dashboard URL:** https://egypt-retail-bi-3zygollyxk7vkt7w8vyutt.streamlit.app

---

## ✨ Key Features & OLAP Capabilities

* **Interactive OLAP Slice & Dice Sidebar:** Cross-filter across **Year**, **Branch**, **Product Category**, and **Sales Channel** (`Online` vs. `In-Store`) with automatic empty-state protection.
* **Executive KPI Cards with Period Context:** Real-time **Total Revenue**, **Net Profit**, **Profit Margin %** (vs. 24.0% target), and **Customer CSAT** (vs. 4.20 benchmark).
* **Automated Business Insight & Alert Engine:** Dynamically highlights the top-performing branch and triggers operational warnings when branch CSAT or margins dip below target.
* **4 Interactive Plotly Visualizations:**
  1. **Dual-Axis Combo Chart:** Monthly Revenue (bars) paired with Profit Margin % (line) using unified hover tooltips.
  2. **Ranked Horizontal Bar Chart:** Product categories ranked by revenue and color-encoded by profit margin %.
  3. **4D Marketing ROAS Bubble Scatter:** Marketing Spend vs. Revenue with bubble size encoding Net Profit and an **OLS Regression Trendline**.
  4. **Interactive OLAP Sunburst Drill-Down:** Click-to-drill hierarchy (`Branch → Category → Channel`).
* **Executive Sparkline Scorecard & CSV Export:** Inline progress bars (`ProgressColumn`), monthly sparklines (`LineChartColumn`), and 1-click filtered CSV download.

---

## 💡 Top 3 Actionable Business Recommendations

1. **Audit Giza Electronics Fulfillment & Warranty Claims (Q1 Anomaly):** Giza Electronics experienced margin compression (~14.8%) and a CSAT dip (< 3.8/5.0) in Q1 2026. Reviewing supplier pricing and post-sale warranty handling will recover ~2+ margin points.
2. **Reallocate Marketing Spend Toward High-Margin Categories:** **Beauty & Care (42% margin)** and **Fashion (36% margin)** deliver the highest return on ad spend (ROAS). Shifting Q3/Q4 ad budget from low-margin Groceries (13%) into Beauty & Fashion will boost net profit.
3. **Pre-Stock Alexandria Ahead of Summer & Scale Digital in New Capital:** Alexandria surges **+22%** during June–August coastal demand, while **New Capital** leads YoY growth (**+28%**) with >55% online orders—justifying dedicated digital campaigns and seasonal inventory buffers.

---

## 🗂️ Repository Structure

```text
assignment3_bi_dashboard/
├── .streamlit/
│   └── config.toml               # Custom dark executive theme
├── data/
│   └── egypt_retail_sales.csv    # Clean retail dataset (relative path)
├── app.py                        # Main Streamlit BI dashboard application
├── requirements.txt              # Python dependencies for cloud deployment
├── .gitignore                    # Excludes .venv, __pycache__, and .env
└── README.md                     # Project documentation & business insights
```

---

## 🚀 Run Locally

```bash
# 1. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1   # On macOS/Linux: source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the BI dashboard
streamlit run app.py
```

---

## ☁️ Deploy Free on Streamlit Community Cloud

1. Push this folder to a public **GitHub** repository.
2. Sign in to [share.streamlit.io](https://share.streamlit.io) with your GitHub account.
3. Click **Create app**, select your repository, branch `main`, and main file path `app.py`, then click **Deploy**.
