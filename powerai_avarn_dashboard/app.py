
import streamlit as st
import pandas as pd
import numpy as np
import altair as alt
from datetime import datetime, timedelta
from io import BytesIO

st.set_page_config(page_title="PowerAI × Avarn – Crisis Solutions Dashboard", layout="wide")

# =====================================================
# Simple role selection (placeholder for real auth)
# =====================================================
with st.sidebar:
    st.title("Controls")
    role = st.selectbox("Role (demo)", ["Viewer", "Avarn Staff", "Admin"], index=1,
                        help="Demo roles. Replace with real auth later.")
    st.caption("Adjust assumptions and filters")

# =====================================================
# Load templates (preloaded in repo). User can override by uploading CSVs in sidebar.
# =====================================================
@st.cache_data
def read_csv_safe(path):
    try:
        return pd.read_csv(path)
    except Exception:
        return pd.DataFrame()

media_outlets_tpl = read_csv_safe("media_outlets.csv")
journalists_tpl = read_csv_safe("journalists.csv")
relationships_tpl = read_csv_safe("relationships.csv")
kpi_history_tpl = read_csv_safe("kpi_history.csv")
incidents_tpl = read_csv_safe("incidents_sample.csv")

def load_or_upload(label, template_df, key):
    up = st.sidebar.file_uploader(f"Upload {label} (.csv)", type=["csv"], key=key)
    if up:
        try:
            df = pd.read_csv(up)
            st.sidebar.success(f"{label} loaded")
            return df
        except Exception as e:
            st.sidebar.error(f"Could not read {label}: {e}")
            return template_df.copy()
    return template_df.copy()

media_outlets = load_or_upload("Media Outlets", media_outlets_tpl, "up_outlets")
journalists = load_or_upload("Journalists", journalists_tpl, "up_journos")
relationships = load_or_upload("Relationships", relationships_tpl, "up_rel")
kpi_history = load_or_upload("KPI History", kpi_history_tpl, "up_kpi")
incidents_df = load_or_upload("Incidents", incidents_tpl, "up_inc")

st.sidebar.markdown("---")

# =====================================================
# Global assumptions
# =====================================================
years = st.sidebar.slider("Forecast horizon (years)", 3, 7, 5)
nordic_market_now = st.sidebar.number_input("Nordic multi-incident market (2025, €B)", min_value=1.0, value=9.5, step=0.1)
nordic_cagr = st.sidebar.slider("Nordic market CAGR (%)", 1.0, 15.0, 5.5, 0.1)
global_non_cyber_now = st.sidebar.number_input("Global incident mgmt (non-cyber) 2024 (USD B)", min_value=0.5, value=2.3, step=0.1)
global_non_cyber_target = st.sidebar.number_input("Global incident mgmt 2030 (USD B)", min_value=1.0, value=3.8, step=0.1)

avg_deal_value = st.sidebar.number_input("Avg annual contract value (€k)", min_value=10.0, value=180.0, step=10.0)
win_rate = st.sidebar.slider("Win rate (%)", 5, 80, 30)
sales_cycle_months = st.sidebar.slider("Sales cycle (months)", 1, 18, 6)

impl_weeks = st.sidebar.slider("Implementation time (weeks)", 2, 24, 8)
ops_margin = st.sidebar.slider("Ops gross margin (%)", 30, 90, 65)
price_index = st.sidebar.slider("Price index (relative)", 0.5, 1.5, 1.0, 0.05)

st.sidebar.markdown("---")
st.sidebar.subheader("Show/Hide Sections")
show_market = st.sidebar.checkbox("Market Opportunity", True)
show_comp = st.sidebar.checkbox("Competitive Landscape", True)
show_modules = st.sidebar.checkbox("Product Modules", True)
show_training = st.sidebar.checkbox("Incident Training & Preparedness", True)
show_scenarios = st.sidebar.checkbox("Use Case Scenarios", True)
show_media = st.sidebar.checkbox("Coverage Prediction & Media Profiling", True)
show_relationships = st.sidebar.checkbox("Relationship Intelligence", True)
show_map = st.sidebar.checkbox("Resource Deployment Map", True)
show_roi = st.sidebar.checkbox("Partnership & ROI", True)

# =====================================================
# Helpers
# =====================================================
def growth_series(start_value, cagr, years):
    return [start_value * ((1 + cagr/100) ** i) for i in range(years+1)]

def euros(n): 
    return f"€{n:,.0f}"

def alt_heatmap(df, x, y, color, tooltip):
    return alt.Chart(df).mark_rect().encode(
        x=alt.X(x, sort=None),
        y=alt.Y(y, sort='-x'),
        color=alt.Color(color, scale=alt.Scale(scheme='blues')),
        tooltip=tooltip
    ).properties(height=280)

def df_download_button(df, filename, label="Download CSV"):
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(label=label, data=csv, file_name=filename, mime="text/csv")

def generate_pdf_summary():
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4
        c.setFont("Helvetica-Bold", 12)
        c.drawString(40, height-40, "PowerAI × Avarn – Dashboard Summary")
        c.setFont("Helvetica", 10)
        lines = [
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            f"Role: {role}",
            f"Nordic Market (2025): €{nordic_market_now}B; CAGR {nordic_cagr}%",
            f"Global Non-Cyber: {global_non_cyber_now} → {global_non_cyber_target} (USD B)",
            f"ACV: €{avg_deal_value}k; Win Rate: {win_rate}%"
        ]
        y = height-70
        for ln in lines:
            c.drawString(40, y, ln); y -= 16
        c.showPage(); c.save()
        buffer.seek(0)
        st.download_button("Download PDF Summary", buffer, file_name="dashboard_summary.pdf", mime="application/pdf")
    except Exception:
        txt = f"Summary generated {datetime.now()}\nRole: {role}\nNordic Market: €{nordic_market_now}B (CAGR {nordic_cagr}%)"
        st.download_button("Download Text Summary", txt, file_name="dashboard_summary.txt")

# =====================================================
# Header
# =====================================================
col1, col2 = st.columns([0.7, 0.3])
with col1:
    st.title("PowerAI × Avarn Security – AI-Driven Crisis Solutions")
    st.caption("Interactive dashboard: market, competitors, modules, training, media profiling, relationships, map, and ROI.")
with col2:
    st.metric("Forecast Horizon (years)", years)
    st.metric("Ops Gross Margin", f"{ops_margin}%")
    generate_pdf_summary()

st.markdown("---")

# =====================================================
# Tabs
# =====================================================
tabs = st.tabs([
    "Overview",
    "Market",
    "Competitors",
    "Product Modules",
    "Incident Training",
    "Use Case Scenarios",
    "Coverage & Media",
    "Relationships",
    "Resource Map",
    "Partnership & ROI"
])

# ---------- Overview ----------
with tabs[0]:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Value Proposition")
        st.write("""
- **Faster detection** of physical and operational incidents (environmental, safety, logistics)
- **Coordinated response** with clear comms and resource allocation
- **Regulatory-grade reporting** with automated debriefs
- **Recurring SaaS revenue** layered on Avarn's trusted presence
        """)
    with c2:
        st.subheader("Where AI Helps Now")
        st.write("""
- Early-warning signals from weather, sensors, service tickets, and public feeds  
- Stakeholder & media mapping for **accurate, timely messaging**  
- Dynamic **drill orchestration** and skills-gap analytics  
- Post-incident **lessons learned** recommendations
        """)
    with c3:
        st.subheader("Example Incidents (Non-Cyber)")
        st.write("""
- **Crowd & venue safety:** evacuations, ingress/egress flow
- **Industrial hazards:** chemical spill, machinery failure
- **Transport disruptions:** rail/ferry/airport reroutes
- **Environmental events:** flood, storm, wildfire smoke
        """)

# ---------- Market ----------
with tabs[1]:
    if show_market:
        st.subheader("Market Opportunity – Nordics & Global (Non-Cyber)")
        years_list = list(range(datetime.now().year, datetime.now().year + years + 1))
        nordic_vals = growth_series(nordic_market_now, nordic_cagr, years)
        df_nordic = pd.DataFrame({"Year": years_list, "Nordic (€B)": np.round(nordic_vals, 2)})
        chart_nordic = alt.Chart(df_nordic).mark_line(point=True).encode(
            x="Year:O", y="Nordic (€B):Q", tooltip=["Year", "Nordic (€B)"]
        ).properties(title="Nordic Multi‑Incident Market (adjustable)")
        df_global = pd.DataFrame({
            "Year": [2024, 2030],
            "Global Non‑Cyber (USD B)": [global_non_cyber_now, global_non_cyber_target]
        })
        chart_global = alt.Chart(df_global).mark_line(point=True).encode(
            x="Year:O", y="Global Non‑Cyber (USD B):Q", tooltip=["Year", "Global Non‑Cyber (USD B)"]
        ).properties(title="Global Incident Mgmt (Non‑Cyber)")
        st.altair_chart(chart_nordic, use_container_width=True)
        st.altair_chart(chart_global, use_container_width=True)
        st.info("Replace adjustable assumptions with verified sources for external use.")

# ---------- Competitors ----------
with tabs[2]:
    if show_comp:
        st.subheader("Competitive Landscape (Beyond Cyber)")
        st.caption("Hover to see notes. Scores are illustrative and can be refined.")
        competitors = pd.DataFrame([
            ("Rayvn", 6, 6, 6, 7, 6, "Nordic footprint; ease of use; multi‑sector"),
            ("Cimf24", 5, 5, 5, 5, 6, "Strong facility integration; building security"),
            ("Everbridge", 9, 8, 7, 9, 4, "Enterprise scale; comprehensive but complex"),
            ("AlertMedia", 7, 6, 5, 8, 7, "Strong mobile comms; less on drills"),
            ("Crises Control", 5, 5, 6, 6, 8, "SMB-friendly; limited predictive analytics"),
            ("Proposed PowerAI×Avarn", 7, 8, 8, 8, 6, "Custom AI modules; Nordic domain expertise"),
        ], columns=["Provider","Market Reach","AI Capability","Training Tools","Comms Strength","Cost Index","Notes"])
        df_melt = competitors.melt(id_vars=["Provider","Notes"], var_name="Dimension", value_name="Score")
        heat = alt_heatmap(df_melt, "Dimension:N", "Provider:N", "Score:Q",
                           ["Provider","Dimension","Score","Notes"])
        st.altair_chart(heat, use_container_width=True)
        st.dataframe(competitors, use_container_width=True)
        df_download_button(competitors, "competitors.csv", "Download Competitor Table")

# ---------- Product Modules ----------
with tabs[3]:
    if show_modules:
        st.subheader("Hypothetical AI‑Driven Product Modules")
        mod_cols = st.columns(4)
        tiles = [
            ("Incident Early Warning Monitor",
             "Predicts disruptions from environmental, operational, and human signals. Sources: weather APIs, IoT sensors, ticketing, public feeds."),
            ("Command Center Dashboard",
             "Live incident status, resource allocation, tasking, escalations, and templated messaging."),
            ("Stakeholder Mapping & Messaging AI",
             "Identifies impacted parties (employees, public, regulators, media) and drafts tailored messages."),
            ("Post‑Incident Review Engine",
             "Automated debriefs, root cause analysis, SOP compliance scoring, and action plans.")
        ]
        for col, t in zip(mod_cols, tiles):
            with col:
                st.markdown(f"### {t[0]}")
                st.write(t[1])
        st.markdown("---")
        st.subheader("Signals In & Actions Out")
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Signals In**")
            st.write("- Weather: manual or API (to add)\n- IoT: doors, pumps, HVAC, cameras\n- Tickets & logs: service desk, patrol\n- Public: transport, municipality, civil defense")
        with c2:
            st.write("**Actions Out**")
            st.write("- Tasking & checklists to field teams\n- Evacuation messaging & PA scripts\n- Regulator notifications & media statements\n- Resource mobilization and mutual aid requests")

# ---------- Incident Training ----------
with tabs[4]:
    if show_training:
        st.subheader("Incident Training & Preparedness")
        st.caption("Build drills, orchestrate in real‑time, measure performance, and improve.")
        st.markdown("#### Scenario Builder")
        scenario_type = st.selectbox("Incident type", ["Suspicious Package (mall)", "Chemical Spill (industrial)", "Severe Weather (airport)", "Water Contamination (municipality)"])
        participants = st.multiselect("Participants", ["Security", "Operations", "Comms", "HSE", "Facilities", "Local Authorities"], default=["Security","Comms","Operations"])
        difficulty = st.slider("Difficulty / complexity", 1, 5, 3)
        start = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
        steps = [
            ("Detect & Verify", 15),
            ("Initial Comms & Triage", 20),
            ("Containment Actions", 40),
            ("Stakeholder Messaging", 25),
            ("Debrief & Handover", 20),
        ]
        if difficulty >= 4:
            steps.insert(2, ("Complication Inject (unexpected event)", 15))
        records, t = [], start
        for name, mins in steps:
            records.append({"Task": name, "Start": t, "End": t + timedelta(minutes=mins)})
            t += timedelta(minutes=mins)
        df_timeline = pd.DataFrame(records)
        chart = alt.Chart(df_timeline).mark_bar().encode(
            x=alt.X('Start:T', title='Time'), x2='End:T', y=alt.Y('Task:N', sort=None),
            tooltip=['Task','Start','End']
        ).properties(height=220, title=f"Drill Timeline – {scenario_type}")
        st.altair_chart(chart, use_container_width=True)
        st.markdown("#### Performance Analytics (Simulated)")
        np.random.seed(42)
        perf = pd.DataFrame({
            "Metric": ["Detection Time", "Triage Accuracy", "Comms Clarity", "SOP Compliance", "Overall Score"],
            "Score": np.clip(np.random.normal(80, 8, 5), 55, 98).round(1)
        })
        st.altair_chart(alt.Chart(perf).mark_bar().encode(x="Metric:N", y="Score:Q", tooltip=["Metric","Score"]).properties(height=260),
                        use_container_width=True)
        st.dataframe(perf, use_container_width=True)
        perf["Scenario"] = scenario_type
        perf["Date"] = datetime.now().strftime("%Y-%m-%d")
        # Downloadable KPI history (in-memory only)
        df_download_button(perf, "kpi_history.csv", "Download KPI History (this run)")

# ---------- Use Case Scenarios ----------
with tabs[5]:
    if show_scenarios:
        st.subheader("Use Case Scenarios")
        st.caption("Illustrative flows and playbooks (non-cyber).")
        scenario = st.selectbox("Select scenario", ["Large Event Evacuation", "Rail Disruption", "Flood Response", "Factory Machinery Failure"])
        flows = {
            "Large Event Evacuation": ["Detection →", "Assess →", "Notify →", "Evacuate →", "Account →", "Debrief"],
            "Rail Disruption": ["Alert →", "Identify Impact →", "Passenger Comms →", "Reroute →", "Restore Service →", "Review"],
            "Flood Response": ["Weather Trigger →", "Barrier Deployment →", "Public Alerts →", "Resource Allocation →", "Relief Coordination →", "After‑Action"],
            "Factory Machinery Failure": ["Sensor Alert →", "Shutdown →", "Safety Check →", "Repair Crew →", "Restart →", "Root Cause"]
        }
        st.write("**Playbook:** " + " ".join(flows[scenario]))
        st.write("**KPIs:** time‑to‑detect, time‑to‑notify, time‑to‑contain, safety incidents, compliance score.")
        st.dataframe(incidents_df.head(50), use_container_width=True)
        df_download_button(incidents_df, "incidents_sample.csv", "Download Incidents Template")

# ---------- Coverage & Media (from PDF modules) ----------
with tabs[6]:
    if show_media:
        st.subheader("Coverage Prediction System (Demo)")
        st.caption("Inspired by 'Coverage Prediction' & 'Media Outlet Profiling' modules in your PDF.")
        outlet = st.selectbox("Outlet", sorted(media_outlets["Outlet"].unique()))
        severity = st.slider("Incident severity", 1, 10, 6)
        reputation = st.slider("Org reputation (higher is better)", 1, 10, 7)
        bias = float(media_outlets.loc[media_outlets["Outlet"]==outlet, "BiasIndex"].iloc[0])
        prob = np.clip((0.05*severity + 0.04*(10-reputation) + 0.06*abs(bias)) * 10, 0, 100)
        tone = "Negative" if bias < -0.5 else "Positive" if bias > 0.5 else "Neutral/Mixed"
        st.metric("Predicted Coverage Probability", f"{prob:.1f}%")
        st.metric("Likely Tone", tone)

        st.markdown("#### Media Outlet Profiling")
        filt_region = st.multiselect("Region filter", sorted(media_outlets["Region"].unique()))
        view = media_outlets.copy()
        if filt_region:
            view = view[view["Region"].isin(filt_region)]
        st.dataframe(view, use_container_width=True)
        df_download_button(view, "media_outlets_filtered.csv", "Download Media Outlets (Filtered)")

        st.markdown("#### Journalist Analytics (Demo)")
        journo_region = st.selectbox("Journalist region", ["All"] + sorted(journalists["Region"].unique()))
        jv = journalists.copy()
        if journo_region != "All":
            jv = jv[jv["Region"]==journo_region]
        chart_j = alt.Chart(jv).mark_bar().encode(x="Topic:N", y="Articles:Q", color="Sentiment:N",
                                                  tooltip=["Name","Outlet","Topic","Articles","Sentiment"]).properties(height=260)
        st.altair_chart(chart_j, use_container_width=True)
        st.dataframe(jv, use_container_width=True)
        df_download_button(jv, "journalists_filtered.csv", "Download Journalist View")

# ---------- Relationships ----------
with tabs[7]:
    if show_relationships:
        st.subheader("Relationship Intelligence Database (Demo)")
        st.caption("Track corporate–media relationships & outcomes.")
        st.dataframe(relationships, use_container_width=True)
        score = relationships.groupby("Relationship")["OutcomeScore"].mean().reset_index().rename(columns={"OutcomeScore":"AvgScore"})
        st.altair_chart(alt.Chart(score).mark_bar().encode(x="Relationship:N", y="AvgScore:Q", tooltip=["Relationship","AvgScore"]).properties(height=260),
                        use_container_width=True)
        df_download_button(relationships, "relationships.csv", "Download Relationships")

# ---------- Resource Map ----------
with tabs[8]:
    if show_map:
        st.subheader("Resource Deployment Map (Demo)")
        incidents_df["lat"] = incidents_df["lat"].astype(float)
        incidents_df["lon"] = incidents_df["lon"].astype(float)
        res_type = st.multiselect("Resource type", sorted(incidents_df["type"].unique()), default=list(sorted(incidents_df["type"].unique())))
        mview = incidents_df[incidents_df["type"].isin(res_type)][["lat","lon"]]
        st.map(mview, use_container_width=True)

# ---------- ROI ----------
with tabs[9]:
    if show_roi:
        st.subheader("PowerAI × Avarn – Partnership & ROI")
        st.markdown("**Model:** Co‑branded SaaS + services. Avarn leads client relationship; PowerAI builds & operates AI modules.")
        st.markdown("- Tiered subscriptions (Core / Pro / Enterprise)\n- Optional training & simulation packages\n- Integration & onboarding services")
        leads = st.number_input("Qualified leads per quarter", min_value=1, value=12, step=1)
        acv = avg_deal_value * 1000 * price_index
        closes_per_q = int(leads * (win_rate/100))
        annual_revenue = closes_per_q * acv * 4
        gross_profit = annual_revenue * (ops_margin/100)
        c1, c2, c3 = st.columns(3)
        c1.metric("Closes per Quarter", f"{closes_per_q}")
        c2.metric("Annual Recurring Revenue", euros(annual_revenue))
        c3.metric("Gross Profit (est.)", euros(gross_profit))
        start_year = datetime.now().year
        df_rev = pd.DataFrame({
            "Year": [start_year + i for i in range(years)],
            "ARR (€)": [annual_revenue * ((1 + 0.25) ** i) for i in range(years)]
        })
        st.altair_chart(alt.Chart(df_rev).mark_line(point=True).encode(x="Year:O", y="ARR (€):Q", tooltip=["Year","ARR (€)"]).properties(title="Projected ARR"),
                        use_container_width=True)
        st.markdown("#### Commercial Split (example)")
        st.write("""
- **ARR split:** Avarn 55% / PowerAI 45%  
- **Services:** Implementation & training billed T&M, target margin 35–45%  
- **Data/Insights:** Joint ownership for service improvement (client-consented)
        """)

st.markdown("---")
st.caption("Draft. Replace templates with real data and plug in live APIs for production.")
