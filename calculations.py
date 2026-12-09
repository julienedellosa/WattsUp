
# ==========================================
# HOUSEHOLD ELECTRICITY BILL & LOAD ANALYZER
# Electrical Calculation Functions
# ==========================================

def daily_kwh(watts, hours, quantity):
    """Calculate daily energy consumption."""
    energy = (watts * hours * quantity) / 1000
    return energy


def monthly_kwh(daily_energy):
    """Calculate monthly energy consumption."""
    energy = daily_energy * 30
    return energy


def monthly_cost(monthly_energy, rate):
    """Calculate monthly electricity cost."""
    cost = monthly_energy * rate
    return cost


# ==========================================
# TESTING THE FUNCTIONS
# ==========================================

daily = daily_kwh(75, 12, 2)
monthly = monthly_kwh(daily)
cost = monthly_cost(monthly, 12)

print("DAILY CONSUMPTION:", daily, "kWh")
print("MONTHLY CONSUMPTION:", monthly, "kWh")
print("MONTHLY ELECTRICITY COST: PHP", cost)
