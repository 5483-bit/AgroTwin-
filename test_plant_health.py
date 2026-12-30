
import numpy as np

from modules.plant_health import (
    calculate_ndvi,
    classify_vegetation
)

# Test 1: NDVI calculation

nir = np.array([0.35, 0.40, 0.48])
red = np.array([0.30, 0.28, 0.25])

ndvi = calculate_ndvi(nir, red)

print("Test 1: NDVI calculation")
print(ndvi)

# Test 2: Vegetation classification

print("\nTest 2: Vegetation classification")

for value in ndvi:
    print(
        f"NDVI = {value:.2f} -> "
        f"{classify_vegetation(value)}"
    )

# Test 3: Zero denominator

print("\nTest 3: Zero denominator")

result = calculate_ndvi([0], [0])

assert np.isnan(result[0])

print("Passed: zero denominator handled correctly.")

# Test 4: NDVI range

print("\nTest 4: NDVI range")

assert np.all(ndvi >= -1)
assert np.all(ndvi <= 1)

print("Passed: NDVI values are within the expected range.")

print("\nAll tests completed!")

