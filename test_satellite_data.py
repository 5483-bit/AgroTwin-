
import ee

from modules.satellite_data import get_sentinel2_ndvi


PROJECT_ID = "agrotwin-519317"

# Initialize Earth Engine
ee.Initialize(project=PROJECT_ID)

print("Testing Sentinel-2 data retrieval...")

try:
    result = get_sentinel2_ndvi(
        region_name="Jendouba",
        start_date="2026-01-01",
        end_date="2026-12-31",
        max_cloud_percentage=30
    )

    print("\nSatellite data retrieved successfully!")

    print("Number of satellite images:", result["image_count"])

    print("\nNDVI statistics:")

    for name, value in result["statistics"].items():
        print(f"{name}: {value}")

    print("\nNDVI thumbnail URL generated successfully!")

except Exception as error:
    print("Satellite data test failed:")
    print(error)
