
import streamlit as st
import pandas as pd
import plotly.express as px
import ee
# ==========================================
# GOOGLE EARTH ENGINE INITIALIZATION
# ==========================================

PROJECT_ID = "agrotwin-519317"

try:
    ee.Initialize(project=PROJECT_ID)
    earth_engine_ready = True

except Exception as error:
    earth_engine_ready = False
    print(f"Earth Engine initialization failed: {error}")
from modules.plant_health import (
    calculate_ndvi,
    classify_vegetation
)

from modules.water_management import (
    calculate_etc,
    calculate_irrigation_requirement,
    calculate_water_balance
)
from modules.simulation import simulate_irrigation_scenarios
from modules.satellite_data import (
    get_sentinel2_ndvi,
    get_monthly_ndvi
)
# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AgroTwin",
    page_icon="🌱",
    layout="wide"
)

# ==========================================
# 2. HEADER
# ==========================================

st.title("🌱 AgroTwin")

st.subheader(
    "A Plant-Centered Digital Twin for Crop Health Monitoring"
)

st.write(
    """
    AgroTwin is a digital platform designed to monitor plant health,
    understand environmental conditions and support sustainable
    agricultural water management.
    """
)

st.divider()

# ==========================================
# 3. FIELD CONFIGURATION
# ==========================================

st.sidebar.header("🌍 Field Configuration")

region = st.sidebar.selectbox(
    "Select agricultural region",
    ["Jendouba", "Béja", "Kairouan", "Sidi Bouzid"]
)

crop = st.sidebar.selectbox(
    "Select crop",
    ["Wheat", "Olive", "Tomato", "Citrus"]
)

area = st.sidebar.number_input(
    "Field area (hectares)",
    min_value=0.1,
    value=5.0,
    step=0.5
)

st.header("🌾 Agricultural Field Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Region", region)
col2.metric("Crop", crop)
col3.metric("Field area", f"{area:.1f} ha")

st.divider()

# ==========================================
# 4. PLANT HEALTH MONITORING
# ==========================================

st.header("🌿 Plant Health Monitoring")

st.write(
    "Explore vegetation conditions using the "
    "Normalized Difference Vegetation Index (NDVI)."
)

# Demonstration dataset
demo_data = pd.DataFrame({
    "Date": pd.date_range(
        start="2026-01-01",
        periods=6,
        freq="MS"
    ),
    "Red": [0.30, 0.28, 0.25, 0.20, 0.15, 0.12],
    "NIR": [0.35, 0.40, 0.48, 0.55, 0.65, 0.70]
})

st.caption(
    "You can use the demonstration dataset or upload your own CSV."
)

uploaded_file = st.file_uploader(
    "Upload vegetation data (CSV)",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        data = pd.read_csv(uploaded_file)

        required_columns = ["Date", "Red", "NIR"]

        if not all(col in data.columns for col in required_columns):
            st.error(
                "Your CSV must contain these columns: Date, Red, NIR."
            )
            st.stop()

        data = data[required_columns].copy()

        data["Date"] = pd.to_datetime(
            data["Date"],
            errors="coerce"
        )

        data["Red"] = pd.to_numeric(
            data["Red"],
            errors="coerce"
        )

        data["NIR"] = pd.to_numeric(
            data["NIR"],
            errors="coerce"
        )

        data = data.dropna(
            subset=["Date", "Red", "NIR"]
        )

        if data.empty:
            st.error("No valid observations were found in the CSV.")
            st.stop()

        if (
            (data["Red"] < 0).any()
            or (data["NIR"] < 0).any()
        ):
            st.error("Red and NIR values must be non-negative.")
            st.stop()

        if ((data["Red"] + data["NIR"]) == 0).any():
            st.error(
                "Some observations have Red + NIR = 0. "
                "Please correct these values."
            )
            st.stop()

    except Exception as e:
        st.error(f"Could not read the CSV file: {e}")
        st.stop()

else:
    data = demo_data.copy()

# Calculate NDVI
data["NDVI"] = calculate_ndvi(
    data["NIR"],
    data["Red"]
)

# Classify vegetation
data["Vegetation Condition"] = (
    data["NDVI"].apply(classify_vegetation)
)

# Sort observations by date
data = data.sort_values("Date")

# ==========================================
# NDVI INDICATORS
# ==========================================

st.subheader("📊 Vegetation Indicators")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Average NDVI",
    f"{data['NDVI'].mean():.2f}"
)

col2.metric(
    "Latest NDVI",
    f"{data['NDVI'].iloc[-1]:.2f}"
)

col3.metric(
    "Highest NDVI",
    f"{data['NDVI'].max():.2f}"
)

# ==========================================
# NDVI CHART
# ==========================================

st.subheader("📈 Vegetation Index Evolution")

fig = px.line(
    data,
    x="Date",
    y="NDVI",
    markers=True,
    title="NDVI Evolution Over Time"
)

fig.update_layout(
    yaxis_title="NDVI",
    xaxis_title="Date",
    yaxis_range=[-1, 1]
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# ==========================================
# VEGETATION CONDITION TABLE
# ==========================================

st.subheader("🌱 Vegetation Condition Analysis")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "NDVI is an indicator of vegetation greenness, "
    "not a standalone diagnosis of plant health."
)

st.divider()


# ==========================================
# SATELLITE MONITORING - SENTINEL-2
# ==========================================

st.divider()

st.header("🛰️ Sentinel-2 Satellite Monitoring")

st.write(
    """
    Retrieve real satellite observations and monitor
    vegetation greenness using the Normalized Difference
    Vegetation Index (NDVI).
    """
)

if not earth_engine_ready:

    st.error(
        "Google Earth Engine is not initialized. "
        "Check your authentication and project configuration."
    )

else:

    st.subheader("Select your satellite observation parameters")

    col1, col2 = st.columns(2)

    with col1:
        satellite_region = st.selectbox(
            "Select region",
            ["Jendouba"],
            key="satellite_region"
        )

        start_date = st.date_input(
            "Start date",
            value=pd.Timestamp("2026-01-01").date(),
            key="satellite_start_date"
        )

    with col2:
        max_cloud = st.slider(
            "Maximum scene cloud coverage (%)",
            min_value=0,
            max_value=100,
            value=30,
            key="satellite_cloud_filter"
        )

        end_date = st.date_input(
            "End date",
            value=pd.Timestamp("2026-12-30").date(),
            key="satellite_end_date"
        )

    if st.button(
        "Retrieve Sentinel-2 Data",
        key="retrieve_sentinel2"
    ):

        if start_date >= end_date:

            st.error(
                "The end date must be later than the start date."
            )

        else:

            with st.spinner(
                "Retrieving and processing satellite imagery..."
            ):

                try:

                    result = get_sentinel2_ndvi(
                        region_name=satellite_region,
                        start_date=start_date.strftime("%Y-%m-%d"),
                        end_date=end_date.strftime("%Y-%m-%d"),
                        max_cloud_percentage=max_cloud
                    )

                    st.session_state["satellite_result"] = result

                    st.success(
                        "Satellite imagery retrieved successfully!"
                    )

                except Exception as error:

                    st.session_state["satellite_result"] = None

                    st.error(
                        f"Satellite data retrieval failed: {error}"
                    )

    # Display previously retrieved results
    if st.session_state.get("satellite_result") is not None:

        satellite_result = st.session_state["satellite_result"]

        statistics = satellite_result["statistics"]

        st.subheader("🌿 Satellite NDVI Results")

        metric1, metric2, metric3, metric4 = st.columns(4)

        metric1.metric(
            "Mean NDVI",
            f"{statistics['NDVI_mean']:.3f}"
        )

        metric2.metric(
            "Maximum NDVI",
            f"{statistics['NDVI_max']:.3f}"
        )

        metric3.metric(
            "Minimum NDVI",
            f"{statistics['NDVI_min']:.3f}"
        )

        metric4.metric(
            "Satellite images",
            satellite_result["image_count"]
        )

        st.subheader("🗺️ Vegetation Greenness Map")

        st.image(
            satellite_result["thumbnail_url"],
            caption="Sentinel-2 NDVI composite — Jendouba"
        )

        st.caption(
            """
            NDVI ranges from -1 to +1. Higher positive values
            generally indicate stronger vegetation greenness.
            Results are based on a median satellite composite.
            """
        )

# ==========================================
# MONTHLY NDVI TEMPORAL MONITORING
# ==========================================

st.divider()

st.header("📈 Monthly Vegetation Monitoring")

st.write(
    """
    Analyze seasonal vegetation dynamics using monthly
    Sentinel-2 NDVI composites.
    """
)

if earth_engine_ready:

    st.subheader("Configure temporal analysis")

    col1, col2 = st.columns(2)

    with col1:
        temporal_region = st.selectbox(
            "Monitoring region",
            ["Jendouba"],
            key="temporal_region"
        )

        temporal_start = st.date_input(
            "Analysis start date",
            value=pd.Timestamp("2026-01-01").date(),
            key="temporal_start"
        )

    with col2:
        temporal_end = st.date_input(
            "Analysis end date",
            value=pd.Timestamp("2026-12-30").date(),
            key="temporal_end"
        )

        temporal_cloud = st.slider(
            "Maximum scene cloud coverage (%)",
            min_value=0,
            max_value=100,
            value=30,
            key="temporal_cloud"
        )

    if st.button(
        "Analyze Monthly NDVI",
        key="analyze_monthly_ndvi"
    ):

        if temporal_start >= temporal_end:

            st.error(
                "The end date must be later than the start date."
            )

        else:

            with st.spinner(
                "Analyzing monthly satellite observations..."
            ):

                try:

                    monthly_results = get_monthly_ndvi(
                        region_name=temporal_region,
                        start_date=temporal_start.strftime("%Y-%m-%d"),
                        end_date=temporal_end.strftime("%Y-%m-%d"),
                        max_cloud_percentage=temporal_cloud
                    )

                    st.session_state["monthly_ndvi_results"] = (
                        monthly_results
                    )

                    st.success(
                        "Monthly NDVI analysis completed!"
                    )

                except Exception as error:

                    st.session_state["monthly_ndvi_results"] = None

                    st.error(
                        f"Monthly analysis failed: {error}"
                    )

    # Display results after analysis
    if st.session_state.get("monthly_ndvi_results") is not None:

        monthly_results = st.session_state[
            "monthly_ndvi_results"
        ]

        st.subheader("🌿 Monthly NDVI Results")

        # Keep months with valid NDVI measurements
        valid_results = monthly_results.dropna(
            subset=["Mean NDVI"]
        )

        if valid_results.empty:

            st.warning(
                "No valid monthly NDVI measurements were found."
            )

        else:

            # Calculate summary statistics
            average_ndvi = valid_results["Mean NDVI"].mean()

            highest_month = valid_results.loc[
                valid_results["Mean NDVI"].idxmax()
            ]

            lowest_month = valid_results.loc[
                valid_results["Mean NDVI"].idxmin()
            ]

            # Summary metrics
            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Average NDVI",
                f"{average_ndvi:.3f}"
            )

            metric2.metric(
                "Highest NDVI",
                f"{highest_month['Mean NDVI']:.3f}",
                help=f"Observed in {highest_month['Month']}"
            )

            metric3.metric(
                "Lowest NDVI",
                f"{lowest_month['Mean NDVI']:.3f}",
                help=f"Observed in {lowest_month['Month']}"
            )

            # Monthly NDVI chart
            st.subheader("Monthly NDVI Evolution")

            fig_monthly = px.line(
                valid_results,
                x="Month",
                y="Mean NDVI",
                markers=True,
                title="Monthly Vegetation Greenness Evolution"
            )

            fig_monthly.update_layout(
                xaxis_title="Month",
                yaxis_title="Mean NDVI",
                yaxis_range=[-1, 1],
                hovermode="x unified"
            )

            st.plotly_chart(
                fig_monthly,
                use_container_width=True
            )

            # Satellite observation counts
            st.subheader("Satellite Observation Availability")

            fig_images = px.bar(
                monthly_results,
                x="Month",
                y="Image Count",
                title="Available Sentinel-2 Images per Month",
                text_auto=True
            )

            fig_images.update_layout(
                xaxis_title="Month",
                yaxis_title="Number of satellite images"
            )

            st.plotly_chart(
                fig_images,
                use_container_width=True
            )

            # Detailed monthly table
            st.subheader("Monthly Data Table")

            st.dataframe(
                monthly_results,
                use_container_width=True,
                hide_index=True
            )

            # Download results
            csv_data = monthly_results.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="📥 Download Monthly NDVI CSV",
                data=csv_data,
                file_name="agrotwin_monthly_ndvi.csv",
                mime="text/csv",
                key="download_monthly_ndvi"
            )

            st.caption(
                """
                Each monthly value represents the spatial mean NDVI
                of a monthly median composite over the selected area.
                Image counts represent scenes passing the initial
                scene-level cloud filter. NDVI is a vegetation
                greenness indicator, not a standalone crop-health
                diagnosis.
                """
            )

else:

    st.warning(
        "Earth Engine is unavailable. Monthly monitoring cannot run."
    )

# ==========================================
# 5. WATER MANAGEMENT
# ==========================================

st.header("💧 Water Management")

col1, col2 = st.columns(2)

with col1:
    rainfall = st.number_input(
        "Effective rainfall (mm)",
        min_value=0.0,
        value=20.0
    )

with col2:
    et0 = st.number_input(
        "Reference evapotranspiration ET0 (mm)",
        min_value=0.0,
        value=5.0
    )

kc = st.number_input(
    "Crop coefficient (Kc)",
    min_value=0.0,
    max_value=2.0,
    value=1.0
)

# Calculate crop water consumption
etc = calculate_etc(et0, kc)

# Estimate additional irrigation requirement
irrigation_requirement = calculate_irrigation_requirement(
    etc,
    rainfall
)

col1, col2 = st.columns(2)

col1.metric(
    "Crop evapotranspiration (ETc)",
    f"{etc:.2f} mm"
)

col2.metric(
    "Estimated irrigation requirement",
    f"{irrigation_requirement:.2f} mm"
)

st.caption(
    "ETc = Kc × ET0. Irrigation requirement = max(0, ETc - effective rainfall)."
)

st.divider()



# ==========================================
# 6. DIGITAL TWIN SIMULATION
# ==========================================

st.header("🔬 Digital Twin Simulation")

st.write(
    """
    Explore how different irrigation strategies influence
    the estimated water balance of your agricultural field.
    """
)

st.subheader("💧 Configure Irrigation Scenarios")

col1, col2, col3 = st.columns(3)

with col1:
    low_irrigation = st.slider(
        "Low irrigation (mm)",
        min_value=0,
        max_value=100,
        value=10,
        key="low_irrigation"
    )

with col2:
    moderate_irrigation = st.slider(
        "Moderate irrigation (mm)",
        min_value=0,
        max_value=100,
        value=30,
        key="moderate_irrigation"
    )

with col3:
    high_irrigation = st.slider(
        "High irrigation (mm)",
        min_value=0,
        max_value=100,
        value=50,
        key="high_irrigation"
    )

# Generate scenarios
irrigation_scenarios = {
    "Low irrigation": low_irrigation,
    "Moderate irrigation": moderate_irrigation,
    "High irrigation": high_irrigation
}

# Run simulation
simulation_results = simulate_irrigation_scenarios(
    rainfall=rainfall,
    etc=etc,
    irrigation_scenarios=irrigation_scenarios
)

# ==========================================
# SCENARIO COMPARISON
# ==========================================

st.subheader("📊 Scenario Comparison")

st.dataframe(
    simulation_results,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# WATER BALANCE VISUALIZATION
# ==========================================

st.subheader("📈 Estimated Water Balance")

fig_simulation = px.bar(
    simulation_results,
    x="Scenario",
    y="Water Balance (mm)",
    color="Scenario",
    title="Water Balance Under Different Irrigation Scenarios",
    text_auto=".2f"
)

fig_simulation.add_hline(
    y=0,
    line_dash="dash",
    annotation_text="Zero water balance"
)

fig_simulation.update_layout(
    xaxis_title="Irrigation scenario",
    yaxis_title="Estimated water balance (mm)",
    showlegend=False
)

st.plotly_chart(
    fig_simulation,
    use_container_width=True
)

# ==========================================
# SIMULATION INTERPRETATION
# ==========================================

st.subheader("🌱 Simulation Interpretation")

for _, scenario in simulation_results.iterrows():

    balance = scenario["Water Balance (mm)"]
    name = scenario["Scenario"]

    if balance < 0:
        st.warning(
            f"{name}: The estimated water balance is negative "
            f"({balance:.2f} mm). Water inputs are lower than ETc."
        )

    elif balance == 0:
        st.info(
            f"{name}: Estimated water inputs equal crop "
            "evapotranspiration."
        )

    else:
        st.success(
            f"{name}: The estimated water balance is positive "
            f"({balance:.2f} mm)."
        )

st.caption(
    "These are simplified scenario estimates, not predictions "
    "of actual soil moisture or plant responses. Soil storage, "
    "runoff and drainage are not included."
)

# ==========================================
# 7. FOOTER
# ==========================================

st.divider()

st.caption(
    "AgroTwin | Plant Science • Data Science • Sustainable Agriculture"
)
