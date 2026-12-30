
import ee

from modules.satellite_data import get_monthly_ndvi


PROJECT_ID = "agrotwin-519317"

ee.Initialize(project=PROJECT_ID)

print("Testing monthly Sentinel-2 NDVI analysis...")

results = get_monthly_ndvi(
    region_name="Jendouba",
    start_date="2026-01-01",
    end_date="2026-12-31",
    max_cloud_percentage=30
)

print("\nMonthly NDVI results:")
print(results.to_string(index=False))

# Basic validation
assert len(results) == 12

assert "Mean NDVI" in results.columns

assert "Image Count" in results.columns

valid_values = results["Mean NDVI"].dropna()

assert all(
    -1 <= value <= 1
    for value in valid_values
)

print("\nMonthly NDVI test passed!")
