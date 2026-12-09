
# ==================================================
# HOUSEHOLD ELECTRICITY ANALYZER
# AUTOMATED CALCULATION TESTS
# ==================================================

TOLERANCE = 0.01  # 1% allowable error


def calculate_daily_consumption(watts, hours, quantity):
    return (watts * hours * quantity) / 1000


def calculate_monthly_consumption(daily_kwh):
    return daily_kwh * 30


def calculate_monthly_bill(monthly_kwh, rate):
    return monthly_kwh * rate


def is_within_one_percent(actual, expected):

    if expected == 0:
        return actual == 0

    percentage_error = abs(actual - expected) / abs(expected)

    return percentage_error <= TOLERANCE


# ==================================================
# TEST 1: ELECTRIC FAN
# ==================================================

def test_electric_fan():

    daily = calculate_daily_consumption(75, 12, 2)
    monthly = calculate_monthly_consumption(daily)
    bill = calculate_monthly_bill(monthly, 12)

    assert is_within_one_percent(daily, 1.80)
    assert is_within_one_percent(monthly, 54.00)
    assert is_within_one_percent(bill, 648.00)

    print("TEST 1 PASSED: Electric Fan")


# ==================================================
# TEST 2: REFRIGERATOR
# ==================================================

def test_refrigerator():

    daily = calculate_daily_consumption(150, 24, 1)
    monthly = calculate_monthly_consumption(daily)
    bill = calculate_monthly_bill(monthly, 12)

    assert is_within_one_percent(daily, 3.60)
    assert is_within_one_percent(monthly, 108.00)
    assert is_within_one_percent(bill, 1296.00)

    print("TEST 2 PASSED: Refrigerator")


# ==================================================
# TEST 3: RICE COOKER
# ==================================================

def test_rice_cooker():

    daily = calculate_daily_consumption(700, 1, 1)
    monthly = calculate_monthly_consumption(daily)
    bill = calculate_monthly_bill(monthly, 12)

    assert is_within_one_percent(daily, 0.70)
    assert is_within_one_percent(monthly, 21.00)
    assert is_within_one_percent(bill, 252.00)

    print("TEST 3 PASSED: Rice Cooker")


# ==================================================
# RUN ALL TESTS
# ==================================================

if __name__ == "__main__":

    print("\n===== AUTOMATED CALCULATION TESTS =====")
    print("Allowed Error: +/- 1%\n")

    test_electric_fan()
    test_refrigerator()
    test_rice_cooker()

    print("\nALL TESTS PASSED SUCCESSFULLY!")
