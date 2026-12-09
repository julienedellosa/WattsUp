
from flask import Flask, render_template, request, redirect, url_for, flash
from storage import load_appliances, save_appliances

app = Flask(__name__)
app.secret_key = "household-energy-analyzer"


# GET SAVED APPLIANCES
def get_appliances():
    appliances = load_appliances()
    return appliances if appliances is not None else []


# CALCULATE TOTAL CONSUMPTION
def calculate_totals(appliances):
    total_daily = sum(
        float(a["watts"]) *
        float(a["hours"]) *
        int(a["quantity"]) / 1000
        for a in appliances
    )

    total_monthly = total_daily * 30

    return total_daily, total_monthly


# RANK TOP 5 APPLIANCES
def calculate_top_appliances(appliances):
    ranked = []

    for appliance in appliances:
        daily_kwh = (
            float(appliance["watts"]) *
            float(appliance["hours"]) *
            int(appliance["quantity"]) / 1000
        )

        ranked.append({
            "name": appliance["name"],
            "daily_kwh": daily_kwh
        })

    ranked.sort(
        key=lambda item: item["daily_kwh"],
        reverse=True
    )

    total_daily = sum(
        item["daily_kwh"] for item in ranked
    )

    for item in ranked:
        item["percentage"] = (
            item["daily_kwh"] / total_daily * 100
            if total_daily > 0 else 0
        )

    return ranked[:5]


# DASHBOARD
@app.route("/")
def dashboard():
    appliances = get_appliances()

    total_daily, total_monthly = calculate_totals(appliances)

    top_appliances = calculate_top_appliances(appliances)

    return render_template(
        "dashboard.html",
        appliances=appliances,
        total_daily=total_daily,
        total_monthly=total_monthly,
        top_appliances=top_appliances
    )


# ELECTRICITY CALCULATOR
@app.route("/calculator", methods=["GET", "POST"])
def calculator():
    appliances = get_appliances()

    total_daily, total_monthly = calculate_totals(appliances)

    rate = 12.00
    calculated = False

    if request.method == "POST":
        try:
            rate = float(request.form["rate"])

            if rate <= 0:
                raise ValueError

            calculated = True

        except (ValueError, KeyError):
            flash(
                "Please enter a valid electricity rate.",
                "error"
            )

            rate = 12.00

    daily_cost = total_daily * rate
    monthly_bill = total_monthly * rate

    return render_template(
        "calculator.html",
        appliances=appliances,
        total_daily=total_daily,
        total_monthly=total_monthly,
        rate=rate,
        daily_cost=daily_cost,
        monthly_bill=monthly_bill,
        calculated=calculated
    )


# WHAT-IF SAVINGS ANALYSIS
@app.route("/savings", methods=["GET", "POST"])
def savings():
    appliances = get_appliances()

    rate = 12.00
    selected_index = None
    selected_appliance = None

    old_hours = 0
    new_hours = 0

    original_daily = 0
    reduced_daily = 0

    daily_savings = 0
    monthly_savings = 0
    money_savings = 0

    calculated = False

    if request.method == "POST":
        try:
            selected_index = int(
                request.form["appliance_index"]
            )

            new_hours = float(
                request.form["new_hours"]
            )

            rate = float(
                request.form["rate"]
            )

            if not 0 <= selected_index < len(appliances):
                raise ValueError

            selected_appliance = appliances[selected_index]

            old_hours = float(
                selected_appliance["hours"]
            )

            if (
                new_hours < 0
                or new_hours > old_hours
                or rate <= 0
            ):
                raise ValueError

            watts = float(selected_appliance["watts"])
            quantity = int(selected_appliance["quantity"])

            original_daily = (
                watts * old_hours * quantity / 1000
            )

            reduced_daily = (
                watts * new_hours * quantity / 1000
            )

            daily_savings = (
                original_daily - reduced_daily
            )

            monthly_savings = daily_savings * 30

            money_savings = monthly_savings * rate

            calculated = True

        except (ValueError, KeyError):
            flash(
                "Please select an appliance and enter valid values.",
                "error"
            )

    return render_template(
        "savings.html",
        appliances=appliances,
        rate=rate,
        selected_index=selected_index,
        selected_appliance=selected_appliance,
        old_hours=old_hours,
        new_hours=new_hours,
        original_daily=original_daily,
        reduced_daily=reduced_daily,
        daily_savings=daily_savings,
        monthly_savings=monthly_savings,
        money_savings=money_savings,
        calculated=calculated
    )


# BILL COMPARISON
@app.route("/comparison", methods=["GET", "POST"])
def comparison():
    appliances = get_appliances()

    total_daily, total_monthly = calculate_totals(appliances)

    rate = 12.00
    estimated_bill = total_monthly * rate

    actual_bill = None
    difference = 0
    variance_percentage = 0

    comparison_done = False
    result_status = ""

    if request.method == "POST":
        try:
            rate = float(request.form["rate"])

            actual_bill = float(
                request.form["actual_bill"]
            )

            if rate <= 0 or actual_bill < 0:
                raise ValueError

            estimated_bill = total_monthly * rate

            difference = actual_bill - estimated_bill

            if estimated_bill > 0:
                variance_percentage = (
                    abs(difference) / estimated_bill * 100
                )

            if difference > 0:
                result_status = "higher"

            elif difference < 0:
                result_status = "lower"

            else:
                result_status = "match"

            comparison_done = True

        except (ValueError, KeyError):
            flash(
                "Please enter a valid electricity rate and bill amount.",
                "error"
            )

    return render_template(
        "comparison.html",
        total_daily=total_daily,
        total_monthly=total_monthly,
        rate=rate,
        estimated_bill=estimated_bill,
        actual_bill=actual_bill,
        difference=difference,
        variance_percentage=variance_percentage,
        comparison_done=comparison_done,
        result_status=result_status
    )


# APPLIANCE MANAGEMENT
@app.route("/appliances", methods=["GET", "POST"])
def appliances():
    appliance_list = get_appliances()

    if request.method == "POST":
        try:
            name = request.form["name"].strip()

            watts = float(request.form["watts"])
            hours = float(request.form["hours"])
            quantity = int(request.form["quantity"])

            if (
                not name
                or watts <= 0
                or hours < 0
                or hours > 24
                or quantity <= 0
            ):
                raise ValueError

            appliance_list.append({
                "name": name,
                "watts": watts,
                "hours": hours,
                "quantity": quantity
            })

            save_appliances(appliance_list)

            flash(
                "Appliance added successfully!",
                "success"
            )

        except (ValueError, KeyError):
            flash(
                "Please check your appliance details.",
                "error"
            )

        return redirect(url_for("appliances"))

    return render_template(
        "appliances.html",
        appliances=appliance_list
    )


# DELETE APPLIANCE
@app.route("/appliances/delete/<int:index>", methods=["POST"])
def delete_appliance(index):
    appliance_list = get_appliances()

    if 0 <= index < len(appliance_list):

        appliance_list.pop(index)

        save_appliances(appliance_list)

        flash(
            "Appliance deleted successfully!",
            "success"
        )

    else:
        flash(
            "Appliance not found.",
            "error"
        )

    return redirect(url_for("appliances"))


# EDIT APPLIANCE
@app.route("/appliances/edit/<int:index>", methods=["POST"])
def edit_appliance(index):
    appliance_list = get_appliances()

    if not 0 <= index < len(appliance_list):

        flash(
            "Appliance not found.",
            "error"
        )

        return redirect(url_for("appliances"))

    try:
        name = request.form["name"].strip()

        watts = float(request.form["watts"])
        hours = float(request.form["hours"])
        quantity = int(request.form["quantity"])

        if (
            not name
            or watts <= 0
            or hours < 0
            or hours > 24
            or quantity <= 0
        ):
            raise ValueError

        appliance_list[index] = {
            "name": name,
            "watts": watts,
            "hours": hours,
            "quantity": quantity
        }

        save_appliances(appliance_list)

        flash(
            "Appliance updated successfully!",
            "success"
        )

    except (ValueError, KeyError):
        flash(
            "Please check your appliance details.",
            "error"
        )

    return redirect(url_for("appliances"))


# RUN WEBSITE
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
