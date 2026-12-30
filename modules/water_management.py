
import numpy as np


def calculate_etc(et0, kc):
    """
    Calculate crop evapotranspiration.

    ETc = ET0 × Kc

    ET0: Reference evapotranspiration (mm)
    Kc: Crop coefficient
    """

    if et0 < 0 or kc < 0:
        raise ValueError("ET0 and Kc must be non-negative.")

    return et0 * kc


def calculate_irrigation_requirement(etc, effective_rainfall):
    """
    Estimate the simplified net irrigation requirement.

    Irrigation requirement = max(0, ETc - effective rainfall)
    """

    if etc < 0 or effective_rainfall < 0:
        raise ValueError("Water values must be non-negative.")

    return max(0, etc - effective_rainfall)


def calculate_water_balance(irrigation, effective_rainfall, etc):
    """
    Calculate a simplified water balance.

    Balance = irrigation + effective rainfall - ETc
    """

    if min(irrigation, effective_rainfall, etc) < 0:
        raise ValueError("Water values must be non-negative.")

    return irrigation + effective_rainfall - etc
