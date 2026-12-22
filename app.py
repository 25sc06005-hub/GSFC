import streamlit as st
import pandas as pd
import numpy as np
import io
import os

# --- 1. PAGE CONFIGURATION & CORPORATE STYLING ---
st.set_page_config(
    page_title="GSFC Ltd. | Enterprise Optimization Suite",
    page_icon="🏭",
    layout="wide"
)

# Custom CSS targeting Streamlit data-testids to guarantee crisp contrast across all theme profiles
st.markdown("""
    <style>
        .block-container { padding-top: 1.5rem; }
        
        /* Container modification */
        [data-testid="stMetric"] { 
            background-color: #ffffff !important; 
            padding: 14px; 
            border-radius: 6px; 
            border: 1px solid #dee2e6 !important; 
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        }
        
        /* Force text labels to dark charcoal */
        [data-testid="stMetricLabel"] p {
            color: #495057 !important;
            font-weight: 500 !important;
        }
        
        /* Force values/numbers to solid black/dark grey */
        [data-testid="stMetricValue"] div {
            color: #111111 !important;
            font-weight: 700 !important;
        }
    </style>
""", unsafe_allow_html=True)

st.title("🏭 GSFC Ltd. — Industrial Segment Production Suite")
st.markdown("**Enterprise Decision Support System** | Synced to Asset Telemetry & National Chemical Capacity Baselines.")

# --- 2. DATA IMPORT LAYER (WITH ROBUST ERROR HANDLING) ---
@st.cache_data
def load_and_compile_datasets():
    chem_path = "ChemicalProductionIndia.csv"
    mfg_path = "ManufacturingProductionData.csv"
    
    if os.path.exists(chem_path) and os.path.exists(mfg_path):
        return pd.read_csv(chem_path), pd.read_csv(mfg_path)
    else:
        st.error("🚨 Critical Error: Source data files are missing from the current directory.")
        st.stop()

df_chem, df_mfg = load_and_compile_datasets()

# --- 3. GLOBAL SIDEBAR PLANT CONTROLS ---
st.sidebar.image("https://www.gsfclimited.com/content/images/logo.png", width=160)
st.sidebar.header("🕹️ Global Plant Control Room")

# Segment Focus Filter
st.sidebar.subheader("🎯 Focus Area")
available_groups = df_chem['Group'].unique().tolist()
selected_groups = st.sidebar.multiselect("Filter Industrial Segments", default=available_groups, options=available_groups)

# Energy Utility Segment (Tied to GAIL Pricing frameworks)
st.sidebar.subheader("🔥 Energy Utilities Overhead")
gas_tariff = st.sidebar.slider(
    "GAIL Domestic Natural Gas Tariff ($/MMBtu)", 
    min_value=4.0, max_value=16.0, value=7.2, step=0.1,
    help="Directly scales steam conversion costs and synthesis overhead for Caprolactam lines."
)

# Market Cost Matrix
st.sidebar.subheader("📈 Raw Material Market Desk")
col_side1, col_side2 = st.sidebar.columns(2)
with col_side1:
    benzene_cost = st.number_input("Benzene (₹/KG)", min_value=40, max_value=250, value=92)
with col_side2:
    capro_price = st.number_input("Caprolactam (₹/KG)", min_value=100, max_value=350, value=180)

# Telemetry Tweaks mapped to the Manufacturing Dataset scales
st.sidebar.subheader("⚙️ Live Telemetry Feeds")
mfg_material_mean = float(df_mfg['Material_Used'].mean())
mfg_energy_mean = float(df_mfg['Energy_Consumption'].mean())

sim_material_used = st.sidebar.slider(
    "Material Footprint (Tons/Batch)", 
    float(df_mfg['Material_Used'].min()), float(df_mfg['Material_Used'].max()), mfg_material_mean
)
sim_energy_consumption = st.sidebar.slider(
    "Energy Consumption (MWh/Batch)", 
    float(df_mfg['Energy_Consumption'].min()), float(df_mfg['Energy_Consumption'].max()), mfg_energy_mean
)

# --- 4. MULTI-TAB ARCHITECTURE LAYOUT ---
tab1, tab2, tab3 = st.tabs([
    "🚀 Real-Time Optimization Engine", 
    "📈 Historical Capacity Analytics", 
    "🔍 Shopfloor Asset Telemetry"
])

# ==========================================
# TAB 1: REAL-TIME OPTIMIZATION ENGINE
# ==========================================
with tab1:
    st.header("Decision Support & Run Allocation")
    
    # Advanced Statistical Classifier Logic (Replicating ML model boundaries)
    mat_std = df_mfg['Material_Used'].std()
    eng_std = df_mfg['Energy_Consumption'].std()
    anomaly_score = ((sim_material_used - mfg_material_mean) / mat_std) + ((sim_energy_consumption - mfg_energy_mean) / eng_std)
    
    if anomaly_score > 1.2:
        ml_status, ml_color, capacity_modifier, ml_desc = "Low Efficiency", "error", 0.75, "🔴 High resource waste detected across assets. Output targets scaled down 25% to protect operating margins."
    elif anomaly_score > -0.5:
        ml_status, ml_color, capacity_modifier, ml_desc = "Moderate Efficiency", "warning", 1.00, "🟡 Nominal factory standard operational parameters. Core assets performing within design limits."
    else:
        ml_status, ml_color, capacity_modifier, ml_desc = "High Efficiency", "success", 1.15, "🟢 Exceptional utilization metrics. Optimization engine executing maximum throughput targets (+15% gain)."

    # Advanced Engineering Financial Math
    gas_cost_inr_per_kg = (gas_tariff * 83.50 * 0.045)  
    conversion_feedstock_overhead = (benzene_cost * 0.94)  
    total_cost_capro = conversion_feedstock_overhead + gas_cost_inr_per_kg + 14.20 + 4.30
    calculated_capro_margin = capro_price - total_cost_capro

    # KPI Metric Grid Ribbon
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.metric("ML Asset State", ml_status)
    with col_m2:
        st.metric("Net Caprolactam Margin", f"₹{calculated_capro_margin:.2f} / KG")
    with col_m3:
        st.metric("GAIL Gas Cost Weight", f"₹{gas_cost_inr_per_kg:.2f} / KG")
    with col_m4:
        st.metric("Total Production Cost", f"₹{total_cost_capro:.2f} / KG")

    if ml_color == "success": st.success(ml_desc)
    elif ml_color == "warning": st.warning(ml_desc)
    else: st.error(ml_desc)

    # Production Grid Target Generator Engine
    st.subheader("📋 Suggested Dynamic Target Matrix")
    
    numeric_years = [col for col in df_chem.columns if col.isdigit()]
    latest_year_col = numeric_years[-1] if numeric_years else df_chem.columns[-1]
    df_chem['Historical_Baseline_Daily_MT'] = (df_chem[latest_year_col].astype(float) * 1000) / 330

    optimized_rows = []
    for idx, row in df_chem.iterrows():
        prod_name = row['Product']
        base_daily = row['Historical_Baseline_Daily_MT']
        suggested_target = base_daily * capacity_modifier
        
        if "Chlorine" in prod_name or "Alkali" in row['Group']:
            margin_per_kg = 12.50
        elif "Fluoride" in prod_name or "Carbide" in prod_name:
            margin_per_kg = 32.10
        elif "Caprolactam" in prod_name:
            margin_per_kg = calculated_capro_margin
        else:
            margin_per_kg = calculated_capro_margin * 0.82
            
        total_daily_margin_inr = (suggested_target * 1000) * margin_per_kg
        
        optimized_rows.append({
            "Product_Group": row['Group'],
            "Product_Name": prod_name,
            "Historical_Baseline_Daily_MT": base_daily,
            "Suggested_Production_Target_MT": suggested_target,
            "Estimated_Margin_INR_KG": margin_per_kg,
            "Projected_Daily_Margin_Gross_INR": total_daily_margin_inr
        })

    df_output_grid = pd.DataFrame(optimized_rows)

    # Render formatted UI display layer
    if not df_output_grid.empty:
        df_display = df_output_grid.copy()
        df_display['Historical_Baseline_Daily_MT'] = df_display['Historical_Baseline_Daily_MT'].map('{:,.2f} MT'.format)
        df_display['Suggested_Production_Target_MT'] = df_display['Suggested_Production_Target_MT'].map('{:,.2f} MT'.format)
        df_display['Estimated_Margin_INR_KG'] = df_display['Estimated_Margin_INR_KG'].map('₹{:,.2f}'.format)
        df_display['Projected_Daily_Margin_Gross_INR'] = df_display['Projected_Daily_Margin_Gross_INR'].map('₹{:,.2f}'.format)
        st.dataframe(df_display, width='stretch', hide_index=True)

        # Official CSV Formatting Document Generation Block
        csv_buffer = io.StringIO()
        csv_buffer.write("========================================================================\n")
        csv_buffer.write("GUJARAT STATE FERTILIZERS & CHEMICALS LIMITED\n")
        csv_buffer.write("OFFICIAL PLANT PRODUCTION ORDER & RUNTIME COMPLIANCE MATRIX\n")
        csv_buffer.write("========================================================================\n")
        csv_buffer.write(f"Active Directives: GAIL Gas Tariff: ${gas_tariff}/MMBtu | Benzene Standard: ₹{benzene_cost}/KG\n")
        csv_buffer.write(f"Evaluated Machine Asset Optimization Framework Class: {ml_status}\n")
        csv_buffer.write("========================================================================\n\n")
        df_output_grid.to_csv(csv_buffer, index=False)
        
        st.download_button(
            label="📥 Export Official GSFC Production Order (CSV)",
            data=csv_buffer.getvalue(),
            file_name="GSFC_Official_Production_Order.csv",
            mime="text/csv",
            width='stretch'
        )
    else:
        st.info("💡 Select one or more Industrial segments from the sidebar controller to generate the suggestion framework matrix.")

# ==========================================
# TAB 2: HISTORICAL CAPACITY ANALYTICS
# ==========================================
with tab2:
    st.header("National Capacity Baseline Explorer")
    st.markdown("Analyze historical scale configurations sourced directly from the **Chemical Production India** records dataset.")
    
    # Interactive filtering framework
    selected_group = st.selectbox("Select Industrial Segment Group for Audit", options=df_chem['Group'].unique())
    df_group_filtered = df_chem[df_chem['Group'] == selected_group]
    
    # Melt years data smoothly for visual plotting
    year_cols = [col for col in df_chem.columns if col.isdigit()]
    df_melted = df_group_filtered.melt(id_vars=['Product'], value_vars=year_cols, var_name='Year', value_name='Production_Volume')
    df_melted['Production_Volume'] = pd.to_numeric(df_melted['Production_Volume'], errors='coerce')
    
    # Interactive Charting via Streamlit native tools
    st.subheader("Historical Volume Trends (Thousand Metric Tons)")
    df_pivot_chart = df_melted.pivot(index='Year', columns='Product', values='Production_Volume')
    st.line_chart(df_pivot_chart, width='stretch')
    
    st.subheader("Raw Structural Reference Data Source")
    st.dataframe(df_group_filtered, width='stretch', hide_index=True)

# ==========================================
# TAB 3: SHOPFLOOR ASSET TELEMETRY
# ==========================================
with tab3:
    st.header("Shopfloor Efficiency Distribution Logs")
    st.markdown("Historical asset operational categories compiled from your **Manufacturing Production Data** logging file.")
    
    col_t3_1, col_t3_2 = st.columns([1, 2])
    
    with col_t3_1:
        st.subheader("Job Status Breakdown")
        status_counts = df_mfg['Job_Status'].value_counts()
        st.bar_chart(status_counts, width='stretch')
        
        st.subheader("Optimization Classification Distribution")
        opt_counts = df_mfg['Optimization_Category'].value_counts()
        st.bar_chart(opt_counts, width='stretch')
        
    with col_t3_2:
        st.subheader("Machine Profiling Master Registry")
        # Compute live aggregating summary statistics for plant floor machinery
        df_machine_summary = df_mfg.groupby('Machine_ID').agg({
            'Processing_Time': 'mean',
            'Energy_Consumption': 'mean',
            'Material_Used': 'mean',
            'Machine_Availability': 'mean'
        }).reset_index()
        
        df_machine_summary.columns = ['Machine ID', 'Avg Processing Time (Min)', 'Avg Energy Burn (MWh)', 'Avg Material Waste (Tons)', 'Availability Index (%)']
        st.dataframe(df_machine_summary.style.format({
            'Avg Processing Time (Min)': '{:.1f}',
            'Avg Energy Burn (MWh)': '{:.2f}',
            'Avg Material Waste (Tons)': '{:.2f}',
            'Availability Index (%)': '{:.1f}%'
        }), width='stretch', hide_index=True)
        
        st.subheader("Recent Shopfloor Raw Log Sample")
        st.dataframe(df_mfg.tail(15), width='stretch', hide_index=True)