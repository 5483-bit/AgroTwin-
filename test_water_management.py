
from modules.water_management import (
    calculate_etc,
    calculate_irrigation_requirement,
    calculate_water_balance
)

# Test 1: Crop evapotranspiration

et0 = 5.0
kc = 1.2

etc = calculate_etc(et0, kc)

assert etc == 6.0

print("Test 1 passed: ETc calculation =", etc, "mm")


# Test 2: Irrigation requirement

rainfall = 2.0

requirement = calculate_irrigation_requirement(
    etc,
    rainfall
)

assert requirement == 4.0

print(
    "Test 2 passed: Irrigation requirement =",
    requirement,
    "mm"
)


# Test 3: Water balance

irrigation = 5.0

balance = calculate_water_balance(
    irrigation,
    rainfall,
    etc
)

assert balance == 1.0

print("Test 3 passed: Water balance =", balance, "mm")


# Test 4: No irrigation needed

requirement = calculate_irrigation_requirement(
    4.0,
    6.0
)

assert requirement == 0.0

print("Test 4 passed: No additional irrigation required.")


print("\nAll water management tests passed!")
