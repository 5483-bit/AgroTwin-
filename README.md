# 🌱 AgroTwin
### A Plant-Centered Digital Twin for Crop Health Monitoring and Water Sustainability

**Understanding plants. Predicting their needs. Protecting their growth.**

AgroTwin is a software-based agricultural digital twin prototype designed to support vegetation monitoring and sustainable water management using satellite remote sensing, environmental data and simulation.

The application combines Sentinel-2 satellite observations, vegetation indices and simplified irrigation models in an interactive dashboard built with Python and Streamlit.

## 🎯 Project Objectives

- Monitor vegetation conditions using satellite-derived NDVI.
- Analyze seasonal vegetation dynamics through monthly observations.
- Estimate crop evapotranspiration and simplified irrigation requirements.
- Simulate different irrigation scenarios.
- Support data-informed and sustainable agricultural water management.

## 🚀 Main Features

### 1. Plant Health Monitoring
- Calculate NDVI from red and near-infrared data.
- Upload vegetation datasets in CSV format.
- Visualize vegetation index evolution.
- Display vegetation greenness classifications.

### 2. Satellite Remote Sensing
- Retrieve Sentinel-2 surface reflectance imagery.
- Connect to Google Earth Engine.
- Apply cloud and shadow masking using the Scene Classification Layer.
- Generate NDVI composites and spatial statistics.
- Display satellite-derived NDVI imagery.

### 3. Monthly Vegetation Monitoring
- Analyze monthly Sentinel-2 observations.
- Calculate monthly mean NDVI.
- Visualize seasonal vegetation dynamics.
- Monitor satellite image availability.
- Export monthly results as CSV.

### 4. Water Management
Calculate crop evapotranspiration:

ETc = ET0 × Kc

Estimate simplified net irrigation requirements:

IR = max(0, ETc - Peff)

Where:
- ETc: Crop evapotranspiration.
- ET0: Reference evapotranspiration.
- Kc: Crop coefficient.
- Peff: Effective rainfall.

### 5. Digital Twin Simulation
- Explore different irrigation scenarios.
- Calculate simplified water balance.
- Compare the estimated water balance under different irrigation inputs.

Simplified water balance:

B = I + Peff - ETc

Where:
- B: Simplified water balance.
- I: Irrigation.
- Peff: Effective rainfall.
- ETc: Crop evapotranspiration.

## 🛰️ Satellite Data

AgroTwin uses the **Sentinel-2 Surface Reflectance Harmonized** collection available through Google Earth Engine:

COPERNICUS/S2_SR_HARMONIZED

NDVI is calculated using:

NDVI = (NIR - Red) / (NIR + Red)

For Sentinel-2:
- Red: Band B4.
- Near-infrared: Band B8.

The current satellite demonstration uses an approximate rectangular area around Jendouba, Tunisia. It is not an official administrative boundary or a specific agricultural parcel.

## 🛠️ Technologies

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive dashboard |
| Pandas | Data processing |
| NumPy | Numerical calculations |
| Plotly | Interactive visualizations |
| Google Earth Engine | Satellite data processing |
| Sentinel-2 | Earth observation |
| Git & GitHub | Version control |

## 📁 Project Structure

`	ext
AgroTwin/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── modules/
│   ├── plant_health.py
│   ├── satellite_data.py
│   ├── water_management.py
│   └── simulation.py
│
├── test_earth_engine.py
├── test_monthly_ndvi.py
├── test_plant_health.py
├── test_satellite_data.py
├── test_simulation.py
└── test_water_management.py
`

## ⚙️ Installation and Setup

### 1. Clone the repository

`ash
git clone https://github.com/5483-bit/AgroTwin-.git
cd AgroTwin-
`

### 2. Create a virtual environment

`ash
python -m venv .venv
`

Activate it on Windows PowerShell:

`powershell
.venv\Scripts\Activate.ps1
`

### 3. Install dependencies

`ash
pip install -r requirements.txt
`

### 4. Configure Google Earth Engine

You need access to Google Earth Engine and an associated Google Cloud project.

Authenticate:

`ash
earthengine authenticate
`

Initialize Earth Engine using your own registered Google Cloud project ID in the application configuration.

### 5. Run AgroTwin

`ash
streamlit run app.py
`

The application will open in your browser.

## 🧪 Testing

The project includes tests for:

- NDVI calculation and vegetation classification.
- Crop evapotranspiration and irrigation requirements.
- Water balance calculations.
- Irrigation scenario simulations.
- Earth Engine connectivity.
- Sentinel-2 data retrieval.
- Monthly NDVI analysis.

Run individual tests:

`ash
python test_plant_health.py
python test_water_management.py
python test_simulation.py
python test_earth_engine.py
python test_satellite_data.py
python test_monthly_ndvi.py
`

## ⚠️ Scientific Scope and Limitations

AgroTwin is an academic prototype and decision-support demonstration.

- NDVI measures vegetation greenness and is not, by itself, a definitive crop-health diagnosis.
- Satellite analysis currently uses an approximate regional bounding box rather than field-level boundaries.
- Satellite observations can be affected by cloud cover, spatial resolution and missing data.
- Water balance and irrigation calculations are simplified estimates and do not include every soil-water process, such as runoff, drainage or changes in soil-water storage.
- Irrigation scenarios are simulations, not validated field recommendations.
- The current prototype does not use physical sensors or real-time hardware synchronization.
- Crop yield prediction and field validation are not currently implemented.

## 🌍 Potential Applications

AgroTwin could support future work in:

- Precision agriculture.
- Sustainable irrigation management.
- Vegetation monitoring.
- Climate-resilient agriculture.
- Environmental data analysis.
- Agricultural decision-support systems.

## 🔮 Future Development

Potential future improvements include:
- Monitoring additional Tunisian agricultural regions.
- Integrating field-specific geographic boundaries.
- Adding soil moisture and meteorological datasets.
- Improving crop-specific water requirement estimates.
- Developing more advanced predictive models.
- Integrating validated field observations.

## 👩‍💻 Project

**AgroTwin – A Plant-Centered Digital Twin for Crop Health Monitoring and Water Sustainability**

Developed as an academic project combining ecological engineering, remote sensing, data science and sustainable water management.

**Repository:** https://github.com/5483-bit/AgroTwin-

---

*Understanding plants. Predicting their needs. Protecting their growth.* 🌱
