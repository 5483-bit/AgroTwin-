
import pandas as pd

from modules.water_management import calculate_water_balance


def simulate_irrigation_scenarios(
    rainfall,
    etc,
    irrigation_scenarios=None
):
    """
    Compare different irrigation scenarios.

    All water inputs and ETc must use the same time period.

    Returns a DataFrame containing irrigation and estimated
    simplified water balance for each scenario.
    """

    if irrigation_scenarios is None:
        irrigation_scenarios = {
            "Low irrigation": 10,
            "Moderate irrigation": 30,
            "High irrigation": 50
        }

    if rainfall < 0 or etc < 0:
        raise ValueError(
            "Rainfall and ETc must be non-negative."
        )

    results = []

    for scenario, irrigation in irrigation_scenarios.items():

        if irrigation < 0:
            raise ValueError(
                "Irrigation values must be non-negative."
            )

        balance = calculate_water_balance(
            irrigation,
            rainfall,
            etc
        )

        results.append({
            "Scenario": scenario,
            "Irrigation (mm)": irrigation,
            "Effective Rainfall (mm)": rainfall,
            "Crop ETc (mm)": etc,
            "Water Balance (mm)": balance
        })

    return pd.DataFrame(results)
