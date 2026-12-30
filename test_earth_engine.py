
import ee

PROJECT_ID = "agrotwin-519317"

# Initialize Earth Engine
ee.Initialize(project=PROJECT_ID)

print("Google Earth Engine connected successfully!")

# Load Sentinel-2 Surface Reflectance collection
sentinel_collection = ee.ImageCollection(
    "COPERNICUS/S2_SR_HARMONIZED"
)

# Get collection information
image_count = sentinel_collection.limit(1).size().getInfo()

print("Sentinel-2 collection loaded successfully!")
print("Collection ID: COPERNICUS/S2_SR_HARMONIZED")
print("Test image count:", image_count)

