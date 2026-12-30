
import ee
from datetime import datetime, date
import pandas as pd

# Approximate test area around Jendouba, Tunisia.
# These coordinates are an initial rectangular AOI,
# not an official administrative boundary.
REGION_BOUNDS = {
    "Jendouba": [8.70, 36.40, 9.10, 36.70],
}


def mask_clouds(image):
    """
    Mask clouds, cirrus and cloud shadows using
    the Sentinel-2 Scene Classification Layer (SCL).
    """

    scl = image.select("SCL")

    cloud_mask = (
        scl.neq(3)      # Cloud shadows
        .And(scl.neq(8))    # Medium probability clouds
        .And(scl.neq(9))    # High probability clouds
        .And(scl.neq(10))   # Cirrus
        .And(scl.neq(11))   # Snow / ice
    )

    return image.updateMask(cloud_mask)


def get_sentinel2_ndvi(
    region_name,
    start_date,
    end_date,
    max_cloud_percentage=30
):
    """
    Retrieve Sentinel-2 imagery and calculate NDVI.

    Dates use YYYY-MM-DD format.
    The end date is exclusive in Earth Engine.
    """

    if region_name not in REGION_BOUNDS:
        raise ValueError("Unknown region.")

    if not 0 <= max_cloud_percentage <= 100:
        raise ValueError("Cloud percentage must be between 0 and 100.")

    # Define the area of interest
    bounds = REGION_BOUNDS[region_name]

    region = ee.Geometry.Rectangle(bounds)

    # Load Sentinel-2 Surface Reflectance imagery
    collection = (
        ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
        .filterBounds(region)
        .filterDate(start_date, end_date)
        .filter(
            ee.Filter.lte(
                "CLOUDY_PIXEL_PERCENTAGE",
                max_cloud_percentage
            )
        )
        .map(mask_clouds)
    )

    # Count available images
    image_count = collection.size().getInfo()

    if image_count == 0:
        raise ValueError(
            "No Sentinel-2 images found for these dates and filters. "
            "Try a longer date range or a higher cloud threshold."
        )

    # Create a median satellite composite
    composite = collection.median().clip(region)

    # Calculate NDVI: (NIR - Red) / (NIR + Red)
    ndvi = composite.normalizedDifference(
        ["B8", "B4"]
    ).rename("NDVI")

    # Calculate regional NDVI statistics
    statistics = ndvi.reduceRegion(
        reducer=ee.Reducer.mean()
        .combine(
            reducer2=ee.Reducer.minMax(),
            sharedInputs=True
        ),
        geometry=region,
        scale=10,
        maxPixels=1e9
    ).getInfo()

    # Generate a satellite NDVI map preview
    thumbnail_url = ndvi.getThumbURL({
        "region": region,
        "dimensions": 600,
        "min": -1,
        "max": 1,
        "palette": [
            "8c510a",
            "d8b365",
            "f6e8c3",
            "c7eae5",
            "5ab4ac",
            "01665e"
        ]
    })

    return {
        "image_count": image_count,
        "ndvi_image": ndvi,
        "statistics": statistics,
        "thumbnail_url": thumbnail_url
    }

def get_monthly_ndvi(
    region_name,
    start_date,
    end_date,
    max_cloud_percentage=30
):
    """
    Calculate monthly mean NDVI from Sentinel-2 imagery.

    Each monthly value is calculated from a median
    composite of available cloud-masked observations.
    """

    if region_name not in REGION_BOUNDS:
        raise ValueError("Unknown region.")

    if not 0 <= max_cloud_percentage <= 100:
        raise ValueError(
            "Cloud percentage must be between 0 and 100."
        )

    start = datetime.strptime(start_date, "%Y-%m-%d").date()
    end = datetime.strptime(end_date, "%Y-%m-%d").date()

    if start >= end:
        raise ValueError("End date must be later than start date.")

    region = ee.Geometry.Rectangle(REGION_BOUNDS[region_name])

    results = []

    # Start at the first day of the starting month
    current = start.replace(day=1)

    while current < end:

        # Find the first day of the following month
        if current.month == 12:
            next_month = date(current.year + 1, 1, 1)
        else:
            next_month = date(current.year, current.month + 1, 1)

        # Respect the selected date range
        period_start = max(current, start)
        period_end = min(next_month, end)

        collection = (
            ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterBounds(region)
            .filterDate(
                period_start.strftime("%Y-%m-%d"),
                period_end.strftime("%Y-%m-%d")
            )
            .filter(
                ee.Filter.lte(
                    "CLOUDY_PIXEL_PERCENTAGE",
                    max_cloud_percentage
                )
            )
            .map(mask_clouds)
        )

        image_count = collection.size().getInfo()

        mean_ndvi = float("nan")

        if image_count > 0:

            composite = collection.median().clip(region)

            ndvi = composite.normalizedDifference(
                ["B8", "B4"]
            ).rename("NDVI")

            mean_value = ndvi.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=region,
                scale=10,
                maxPixels=1e9,
                bestEffort=True
            ).getInfo()

            mean_ndvi = mean_value.get("NDVI")

            if mean_ndvi is None:
                mean_ndvi = float("nan")

        results.append({
            "Month": period_start.strftime("%b %Y"),
            "Start Date": period_start.strftime("%Y-%m-%d"),
            "End Date": period_end.strftime("%Y-%m-%d"),
            "Image Count": image_count,
            "Mean NDVI": mean_ndvi
        })

        current = next_month

    return pd.DataFrame(results)
