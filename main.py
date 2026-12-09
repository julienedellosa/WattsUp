
# ==================================================
# HOUSEHOLD ELECTRICITY BILL & LOAD ANALYZER
# MAIN PROGRAM
# ==================================================

from storage import save_appliances, load_appliances
import matplotlib.pyplot as plt


# 1. SAMPLE APPLIANCE DATA

default_appliances = [
    {"name": "Electric Fan", "watts": 75, "hours": 12, "quantity": 2},
    {"name": "Refrigerator", "watts": 150, "hours": 24, "quantity": 1},
    {"name": "Television", "watts": 100, "hours": 5, "quantity": 1},
    {"name": "Rice Cooker", "watts": 700, "hours": 1, "quantity": 1},
    {"name": "LED Bulb", "watts": 10, "hours": 8, "quantity": 5}
]


# 2. LOAD OR CREATE APPLIANCE DATA

appliances = load_appliances()

if appliances is None:
    appliances = default_appliances.copy()
    save_appliances(appliances)


# 3. ADD APPLIANCE

def add_appliance():

    print("\n===== ADD APPLIANCE =====")

    try:
        name = input("Enter appliance name: ").strip()
        watts = float(input("Enter rated power (W): "))
        hours = float(input("Enter hours used per day: "))
        quantity = int(input("Enter quantity: "))

        if not name or watts <= 0 or hours < 0 or hours > 24 or quantity <= 0:
            print("\nInvalid values. Please check your inputs.")
            return

        appliance = {
            "name": name,
            "watts": watts,
            "hours": hours,
            "quantity": quantity
        }

        appliances.append(appliance)
        save_appliances(appliances)

        print("\nAppliance added successfully!")

    except ValueError:
        print("\nInvalid input. Please enter the correct values.")


# 4. DISPLAY APPLIANCES

def display_appliances():

    print("\n===== APPLIANCE LIST =====")

    if not appliances:
        print("No appliances recorded.")
        return

    for index, appliance in enumerate(appliances, start=1):

        print(f"\nAppliance #{index}")
        print("Name:", appliance["name"])
        print("Rated Power:", appliance["watts"], "W")
        print("Hours Used:", appliance["hours"], "hours/day")
        print("Quantity:", appliance["quantity"])


# 5. EDIT APPLIANCE

def edit_appliance():

    display_appliances()

    if not appliances:
        return

    try:
        number = int(input("\nEnter appliance number to edit: "))

        if number < 1 or number > len(appliances):
            print("Invalid appliance number.")
            return

        appliance = appliances[number - 1]

        print("\nEnter the new appliance details.")

        name = input("New appliance name: ").strip()
        watts = float(input("New rated power (W): "))
        hours = float(input("New hours used per day: "))
        quantity = int(input("New quantity: "))

        if not name or watts <= 0 or hours < 0 or hours > 24 or quantity <= 0:
            print("Invalid values. Appliance was not updated.")
            return

        appliance["name"] = name
        appliance["watts"] = watts
        appliance["hours"] = hours
        appliance["quantity"] = quantity

        save_appliances(appliances)

        print("\nAppliance updated successfully!")

    except ValueError:
        print("\nInvalid input. Please enter the correct values.")


# 6. DELETE APPLIANCE

def delete_appliance():

    display_appliances()

    if not appliances:
        return

    try:
        number = int(input("\nEnter appliance number to delete: "))

        if number < 1 or number > len(appliances):
            print("Invalid appliance number.")
            return

        removed = appliances.pop(number - 1)

        save_appliances(appliances)

        print(f"\n{removed['name']} has been deleted.")

    except ValueError:
        print("\nPlease enter a valid number.")


# 7. CALCULATE ELECTRICITY CONSUMPTION

def calculate_consumption():

    if not appliances:
        print("\nNo appliances recorded.")
        return

    print("\n===== ELECTRICITY CONSUMPTION ANALYSIS =====")

    try:
        rate = float(input("Enter electricity rate (PHP/kWh): "))

        if rate < 0:
            print("Electricity rate cannot be negative.")
            return

    except ValueError:
        print("Invalid electricity rate.")
        return

    total_daily = 0
    total_monthly = 0

    print("\n{:<18} {:>12} {:>14}".format(
        "APPLIANCE", "DAILY kWh", "MONTHLY kWh"
    ))

    print("-" * 48)

    for appliance in appliances:

        daily = (
            appliance["watts"]
            * appliance["hours"]
            * appliance["quantity"]
        ) / 1000

        monthly = daily * 30

        total_daily += daily
        total_monthly += monthly

        print("{:<18} {:>12.2f} {:>14.2f}".format(
            appliance["name"], daily, monthly
        ))

    total_cost = total_monthly * rate

    print("-" * 48)

    print(f"Total Daily Consumption: {total_daily:.2f} kWh")
    print(f"Total Monthly Consumption: {total_monthly:.2f} kWh")
    print(f"Electricity Rate: PHP {rate:.2f}/kWh")
    print(f"Estimated Monthly Bill: PHP {total_cost:.2f}")


# 8. TOP 5 ENERGY-CONSUMING APPLIANCES

def top_5_appliances():

    print("\n===== TOP 5 ENERGY-CONSUMING APPLIANCES =====")

    if not appliances:
        print("No appliances recorded.")
        return

    ranked_appliances = []

    for appliance in appliances:

        monthly = (
            appliance["watts"]
            * appliance["hours"]
            * appliance["quantity"]
            * 30
        ) / 1000

        ranked_appliances.append({
            "name": appliance["name"],
            "monthly": monthly
        })

    ranked_appliances.sort(
        key=lambda appliance: appliance["monthly"],
        reverse=True
    )

    print("\n{:<8} {:<20} {:>15}".format(
        "RANK", "APPLIANCE", "MONTHLY kWh"
    ))

    print("-" * 45)

    for rank, appliance in enumerate(ranked_appliances[:5], start=1):

        print("{:<8} {:<20} {:>15.2f}".format(
            rank,
            appliance["name"],
            appliance["monthly"]
        ))


# 9. WHAT-IF SAVINGS ANALYSIS

def what_if_analysis():

    print("\n===== WHAT-IF SAVINGS ANALYSIS =====")

    if not appliances:
        print("No appliances recorded.")
        return

    display_appliances()

    try:
        number = int(input("\nSelect appliance number to replace: "))

        if number < 1 or number > len(appliances):
            print("Invalid appliance number.")
            return

        old_appliance = appliances[number - 1]

        print("\n===== REPLACEMENT DETAILS =====")

        new_name = input("Enter replacement appliance name: ").strip()
        new_watts = float(input("Enter replacement rated power (W): "))
        rate = float(input("Enter electricity rate (PHP/kWh): "))

        if not new_name or new_watts <= 0 or rate < 0:
            print("\nInvalid values. Please check your inputs.")
            return

        old_watts = old_appliance["watts"]
        hours = old_appliance["hours"]
        quantity = old_appliance["quantity"]

        old_daily = (old_watts * hours * quantity) / 1000
        old_monthly = old_daily * 30
        old_cost = old_monthly * rate

        new_daily = (new_watts * hours * quantity) / 1000
        new_monthly = new_daily * 30
        new_cost = new_monthly * rate

        energy_saved = old_monthly - new_monthly
        money_saved = old_cost - new_cost

        print("\n===== SAVINGS COMPARISON =====")

        print(f"\nOriginal Appliance: {old_appliance['name']}")
        print(f"Replacement Appliance: {new_name}")
        print(f"\nUsage: {hours} hours/day")
        print(f"Quantity: {quantity}")

        print("\n{:<25} {:>12} {:>12}".format(
            "MEASUREMENT", "ORIGINAL", "REPLACEMENT"
        ))

        print("-" * 52)

        print("{:<25} {:>12.2f} {:>12.2f}".format(
            "Rated Power (W)", old_watts, new_watts
        ))

        print("{:<25} {:>12.2f} {:>12.2f}".format(
            "Daily kWh", old_daily, new_daily
        ))

        print("{:<25} {:>12.2f} {:>12.2f}".format(
            "Monthly kWh", old_monthly, new_monthly
        ))

        print("{:<25} {:>12.2f} {:>12.2f}".format(
            "Monthly Cost (PHP)", old_cost, new_cost
        ))

        print("-" * 52)

        print(f"Monthly Energy Savings: {energy_saved:.2f} kWh")
        print(f"Monthly Money Savings: PHP {money_saved:.2f}")

        if energy_saved > 0:
            print("\nThe replacement appliance consumes less electricity!")

        elif energy_saved == 0:
            print("\nThere is no change in electricity consumption.")

        else:
            print("\nThe replacement appliance consumes more electricity.")

    except ValueError:
        print("\nInvalid input. Please enter numeric values where required.")


# 10. MONTHLY ELECTRICITY CONSUMPTION BAR CHART

def show_consumption_chart():

    print("\n===== MONTHLY CONSUMPTION BAR CHART =====")

    if not appliances:
        print("No appliances recorded.")
        return

    appliance_names = []
    monthly_consumptions = []

    for appliance in appliances:

        monthly = (
            appliance["watts"]
            * appliance["hours"]
            * appliance["quantity"]
            * 30
        ) / 1000

        appliance_names.append(appliance["name"])
        monthly_consumptions.append(monthly)

    plt.figure(figsize=(10, 6))

    bars = plt.bar(
        appliance_names,
        monthly_consumptions
    )

    for bar in bars:

        height = bar.get_height()

        plt.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{height:.2f}",
            ha="center",
            va="bottom"
        )

    plt.title("Monthly Electricity Consumption per Appliance")
    plt.xlabel("Appliances")
    plt.ylabel("Monthly Consumption (kWh)")

    plt.xticks(rotation=30, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.show()


# 11. ESTIMATED BILL VS. ACTUAL BILL COMPARISON

def compare_actual_bill():

    print("\n===== ESTIMATED BILL VS. ACTUAL BILL =====")

    if not appliances:
        print("No appliances recorded.")
        return

    try:
        rate = float(input("Enter electricity rate (PHP/kWh): "))
        actual_bill = float(input("Enter your actual electricity bill (PHP): "))

        if rate < 0 or actual_bill < 0:
            print("\nValues cannot be negative.")
            return

        # Calculate total monthly electricity consumption
        total_monthly = 0

        for appliance in appliances:

            monthly = (
                appliance["watts"]
                * appliance["hours"]
                * appliance["quantity"]
                * 30
            ) / 1000

            total_monthly += monthly

        # Calculate estimated bill
        estimated_bill = total_monthly * rate

        # Calculate difference
        difference = actual_bill - estimated_bill

        print("\n===== BILL COMPARISON RESULTS =====")

        print(f"Estimated Monthly Consumption: {total_monthly:.2f} kWh")
        print(f"Electricity Rate: PHP {rate:.2f}/kWh")
        print(f"Estimated Monthly Bill: PHP {estimated_bill:.2f}")
        print(f"Actual Electricity Bill: PHP {actual_bill:.2f}")

        print("-" * 45)

        if difference > 0:

            print(f"Difference: PHP {difference:.2f} higher than estimated.")

            if estimated_bill > 0:
                percentage = (difference / estimated_bill) * 100
                print(f"Percentage Difference: {percentage:.2f}%")

            print("\nPOSSIBLE REASONS:")
            print("- Additional charges, taxes, or service fees.")
            print("- Actual appliance usage may be higher.")
            print("- Other appliances may not be included.")
            print("- The actual billing period may exceed 30 days.")
            print("- Electricity rates or adjustments may vary.")

        elif difference < 0:

            print(f"Difference: PHP {abs(difference):.2f} lower than estimated.")

            if estimated_bill > 0:
                percentage = (abs(difference) / estimated_bill) * 100
                print(f"Percentage Difference: {percentage:.2f}%")

            print("\nPOSSIBLE REASONS:")
            print("- Appliances may be used for fewer hours.")
            print("- Actual appliance power consumption may be lower.")
            print("- Energy-saving practices may reduce consumption.")
            print("- The actual billing period may be shorter than 30 days.")

        else:

            print("Difference: PHP 0.00")
            print("Your actual bill matches the estimated bill!")

        if estimated_bill == 0:
            print("\nPercentage comparison is unavailable because the estimated bill is zero.")

        print("\nNOTE: The estimated bill does not include other utility")
        print("charges, taxes, or adjustments.")

    except ValueError:
        print("\nInvalid input. Please enter numeric values.")


# 12. MAIN MENU

def main():

    while True:

        print("\n==========================================")
        print(" HOUSEHOLD ELECTRICITY BILL & LOAD ANALYZER")
        print("==========================================")

        print("1. Add Appliance")
        print("2. Display Appliances")
        print("3. Edit Appliance")
        print("4. Delete Appliance")
        print("5. Calculate Electricity Consumption")
        print("6. Top 5 Energy-Consuming Appliances")
        print("7. What-If Savings Analysis")
        print("8. Monthly Consumption Bar Chart")
        print("9. Compare Estimated Bill vs. Actual Bill")
        print("10. Exit")

        choice = input("\nEnter your choice (1-10): ").strip()

        if choice == "1":
            add_appliance()

        elif choice == "2":
            display_appliances()

        elif choice == "3":
            edit_appliance()

        elif choice == "4":
            delete_appliance()

        elif choice == "5":
            calculate_consumption()

        elif choice == "6":
            top_5_appliances()

        elif choice == "7":
            what_if_analysis()

        elif choice == "8":
            show_consumption_chart()

        elif choice == "9":
            compare_actual_bill()

        elif choice == "10":
            print("\nThank you for using the program!")
            break

        else:
            print("\nInvalid choice. Please select from 1 to 10.")


# 13. RUN PROGRAM

if __name__ == "__main__":
    main()
