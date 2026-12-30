
from modules.simulation import simulate_irrigation_scenarios

# Test 1: Default irrigation scenarios

results = simulate_irrigation_scenarios(
    rainfall=20,
    etc=40
)

assert len(results) == 3

print("Test 1 passed: Three scenarios generated.")

# Test 2: Verify water balance

expected_balances = [-10, 10, 30]

actual_balances = results["Water Balance (mm)"].tolist()

assert actual_balances == expected_balances

print("Test 2 passed: Water balances calculated correctly.")

# Test 3: Custom irrigation scenarios

custom_results = simulate_irrigation_scenarios(
    rainfall=10,
    etc=30,
    irrigation_scenarios={
        "Scenario A": 5,
        "Scenario B": 20
    }
)

assert len(custom_results) == 2

print("Test 3 passed: Custom scenarios work.")

# Test 4: Negative rainfall must raise an error

try:
    simulate_irrigation_scenarios(
        rainfall=-5,
        etc=30
    )
    raise AssertionError("Negative rainfall was not rejected.")

except ValueError:
    print("Test 4 passed: Negative rainfall rejected.")

print("\nAll simulation tests passed!")
