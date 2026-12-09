import os
import subprocess
import sqlite3
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from sql_engine import query_financial_sql
from rag_engine import query_financial_rag

load_dotenv()

# Auto-create database & sample notes if missing (for Render / fresh clones)
if not os.path.exists("data/financials.db"):
    subprocess.run(["python", "setup_data.py"], check=True)

# 1. Page Configuration
st.set_page_config(
    page_title="FinSight AI | SQL + RAG Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom CSS for Modern FinTech Look
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }
    
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        border: 1px solid #334155;
        padding: 18px 22px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
    }
    div[data-testid="stMetricLabel"] { color: #94a3b8 !important; font-size: 0.9rem; font-weight: 600; }
    div[data-testid="stMetricValue"] { color: #f8fafc !important; font-size: 1.8rem; font-weight: 700; }
    
    .hero-banner {
        background: linear-gradient(90deg, #0f172a 0%, #1e3a8a 100%);
        padding: 22px 28px;
        border-radius: 14px;
        border: 1px solid #2563eb;
        margin-bottom: 20px;
    }
    .hero-banner h1 { color: #ffffff; margin: 0; font-size: 1.85rem; }
    .hero-banner p { color: #cbd5e1; margin: 6px 0 0 0; font-size: 1rem; }
</style>
""", unsafe_allow_html=True)

# 3. Load Data from SQLite
conn = sqlite3.connect("data/financials.db")
df_all = pd.read_sql_query("SELECT * FROM financial_records", conn)
conn.close()

# 4. Sidebar Controls, Live Demo Presets & File Uploaders
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/financial-growth-analysis.png", width=64)
    st.title("FinSight AI Controls")
    st.caption("Hybrid Text-to-SQL + RAG Engine")
    st.divider()

    st.subheader("🔍 Dashboard Filters")
    selected_quarters = st.multiselect(
        "Select Quarters:",
        options=df_all["quarter"].unique(),
        default=df_all["quarter"].unique()
    )
    selected_depts = st.multiselect(
        "Select Departments:",
        options=df_all["department"].unique(),
        default=df_all["department"].unique()
    )

    st.divider()
    st.subheader("⚡ Live Demo Prompts")
    st.caption("Click a preset question for your presentation:")
    if st.button("📉 Why did Q3 Marketing drop?", use_container_width=True):
        st.session_state["preset_q"] = "What was Marketing's profit in Q3, and why did their expenses spike?"
    if st.button("☁️ Cloud Services Margin & Policy", use_container_width=True):
        st.session_state["preset_q"] = "Show total revenue and profit for Cloud Services across all quarters, and explain why margins improved."
    if st.button("🚨 Compliance Audit Check", use_container_width=True):
        st.session_state["preset_q"] = "Which departments had quarterly expenses over $300,000, and what does the compliance policy require?"

    st.divider()
    st.subheader("📂 Upload Custom Data")

    # CSV Uploader -> Loads into SQLite
    uploaded_csv = st.file_uploader("Upload Financial Ledger (.csv)", type=["csv"])
    if uploaded_csv is not None:
        df_uploaded = pd.read_csv(uploaded_csv)
        df_uploaded.columns = [c.strip().lower().replace(" ", "_") for c in df_uploaded.columns]
        table_name = uploaded_csv.name.rsplit(".", 1)[0].lower().replace(" ", "_").replace("-", "_")

        conn = sqlite3.connect("data/financials.db")
        df_uploaded.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()
        st.success(f"✅ Loaded SQL table: `{table_name}` ({len(df_uploaded)} rows)")

    # PDF Uploader -> Saves locally for RAG indexing
    uploaded_pdf = st.file_uploader("Upload Financial Report (.pdf)", type=["pdf"])
    active_doc_path = "data/q3_financial_notes.txt"
    if uploaded_pdf is not None:
        os.makedirs("data", exist_ok=True)
        active_doc_path = f"data/{uploaded_pdf.name}"
        with open(active_doc_path, "wb") as f:
            f.write(uploaded_pdf.getbuffer())
        st.success(f"✅ Indexed RAG PDF: `{uploaded_pdf.name}`")

# Apply Filters
df_filtered = df_all[
    (df_all["quarter"].isin(selected_quarters)) &
    (df_all["department"].isin(selected_depts))
]

# 5. Hero Header
st.markdown("""
<div class="hero-banner">
    <h1>📊 FinSight AI — Hybrid SQL + RAG Financial Intelligence</h1>
    <p>Real-time quantitative SQL ledger analytics paired with context-grounded RAG executive report auditing.</p>
</div>
""", unsafe_allow_html=True)

# 6. Top KPI Cards
total_rev = df_filtered["revenue"].sum()
total_exp = df_filtered["expenses"].sum()
total_prof = df_filtered["profit"].sum()
margin = (total_prof / total_rev * 100) if total_rev > 0 else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Revenue", f"${total_rev:,.0f}", "+12.4% QoQ")
c2.metric("Total Expenses", f"${total_exp:,.0f}", "+8.1% QoQ", delta_color="inverse")
c3.metric("Net Profit", f"${total_prof:,.0f}", "+16.8% QoQ")
c4.metric("Net Profit Margin", f"{margin:.1f}%", "Healthy")

st.write("")

# 7. Tabbed Workspace
tab1, tab2, tab3 = st.tabs(["🤖 AI Financial Analyst (SQL + RAG)", "📈 Executive Visuals", "🗄️ Raw Ledger & Audit Notes"])

with tab1:
    col_left, col_right = st.columns([2, 1])
    with col_left:
        default_q = st.session_state.get("preset_q", "What was Marketing's profit in Q3, and why did their expenses spike?")
        user_query = st.text_input("Ask any quantitative or qualitative financial question:", value=default_q)
    with col_right:
        mode = st.selectbox(
            "Routing Architecture:",
            ["Hybrid (SQL + RAG Combined)", "SQL Engine Only", "RAG Engine Only"]
        )

    if st.button("🚀 Run AI Analysis", type="primary"):
        with st.spinner("Executing Text-to-SQL query and searching executive reports..."):
            res_col1, res_col2 = st.columns(2)

            if mode in ["SQL Engine Only", "Hybrid (SQL + RAG Combined)"]:
                with res_col1:
                    st.subheader("🗄️ Quantitative SQL Result")
                    sql_code, sql_df, err = query_financial_sql(user_query)
                    with st.expander("View Generated SQL Query", expanded=True):
                        st.code(sql_code, language="sql")
                    if err:
                        st.error(f"SQL Error: {err}")
                    else:
                        st.dataframe(sql_df, use_container_width=True)
                        csv = sql_df.to_csv(index=False).encode("utf-8")
                        st.download_button("⬇️ Export Result as CSV", csv, "sql_result.csv", "text/csv")

            if mode in ["RAG Engine Only", "Hybrid (SQL + RAG Combined)"]:
                with res_col2:
                    st.subheader("📄 Qualitative RAG Insight")
                    rag_answer, sources = query_financial_rag(user_query, active_doc_path)
                    st.info(rag_answer)
                    with st.expander("View Cited Executive Report Chunks"):
                        st.text(sources)

with tab2:
    chart1, chart2 = st.columns(2)
    with chart1:
        fig_bar = px.bar(
            df_filtered, x="quarter", y="revenue", color="department",
            barmode="group", title="Quarterly Revenue by Department",
            template="plotly_dark", color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    with chart2:
        fig_line = px.line(
            df_filtered, x="quarter", y="profit", color="department",
            markers=True, title="Quarterly Net Profit Trajectory",
            template="plotly_dark", color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_line, use_container_width=True)

    fig_area = px.area(
        df_filtered, x="quarter", y="expenses", color="department",
        title="Cumulative Expense Breakdown Across Quarters",
        template="plotly_dark"
    )
    st.plotly_chart(fig_area, use_container_width=True)

with tab3:
    data_c1, data_c2 = st.columns(2)
    with data_c1:
        st.subheader("SQLite Table: `financial_records`")
        st.dataframe(df_all, use_container_width=True)
    with data_c2:
        st.subheader("RAG Source: `q3_financial_notes.txt`")
        with open("data/q3_financial_notes.txt", "r", encoding="utf-8") as f:
            st.text_area("Indexed Document Content", f.read(), height=320)