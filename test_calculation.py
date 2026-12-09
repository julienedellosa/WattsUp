
# Electrical Energy Calculations

def daily_kwh(watts, hours, quantity):
    energy = (watts * hours * quantity) / 1000
    return energy


def monthly_kwh(daily_energy):
    energy = daily_energy * 30
    return energy


def monthly_cost(monthly_energy, rate):
    cost = monthly_energy * rate
    return cost

# Testing the calculations

daily = daily_kwh(75, 12, 2)
monthly = monthly_kwh(daily)
cost = monthly_cost(monthly, 12)

print("Daily Consumption:", daily, "kWh")
print("Monthly Consumption:", monthly, "kWh")
print("Monthly Electricity Cost: PHP", cost)