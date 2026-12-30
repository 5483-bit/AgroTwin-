
import numpy as np
import pandas as pd


def calculate_ndvi(nir, red):
    """
    Calculate the Normalized Difference Vegetation Index.

    NDVI = (NIR - Red) / (NIR + Red)
    """

    nir = np.asarray(nir, dtype=float)
    red = np.asarray(red, dtype=float)

    denominator = nir + red

    result = np.full(
        np.broadcast_shapes(nir.shape, red.shape),
        np.nan,
        dtype=float
    )

    np.divide(
        nir - red,
        denominator,
        out=result,
        where=(
            np.isfinite(denominator) &
            (denominator != 0) &
            np.isfinite(nir) &
            np.isfinite(red)
        )
    )

    return float(result) if result.ndim == 0 else result


def classify_vegetation(ndvi):
    """
    Classify vegetation according to illustrative NDVI thresholds.
    """

    if pd.isna(ndvi):
        return "Invalid data"

    if ndvi < 0:
        return "Water or non-vegetated signal"

    elif ndvi < 0.2:
        return "Very low vegetation signal"

    elif ndvi < 0.4:
        return "Low vegetation signal"

    elif ndvi < 0.6:
        return "Moderate vegetation signal"

    else:
        return "High vegetation signal"
