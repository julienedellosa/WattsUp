
import os
import re
import secrets

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager,
    UserMixin,
    login_user,
    logout_user,
    login_required,
    current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from dotenv import load_dotenv
from authlib.integrations.flask_client import OAuth


# ==========================================
# ENVIRONMENT CONFIGURATION
# ==========================================

load_dotenv()

app = Flask(__name__)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

if not app.config["SECRET_KEY"]:
    raise RuntimeError("SECRET_KEY is not configured.")

database_url = os.getenv("DATABASE_URL")

if not database_url:
    raise RuntimeError("DATABASE_URL is not configured.")

if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://",
        "postgresql+psycopg2://",
        1
    )
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg2://",
        1
    )

app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "connect_args": {"sslmode": "require"}
}

db = SQLAlchemy(app)


# ==========================================
# GOOGLE OAUTH CONFIGURATION
# ==========================================

oauth = OAuth(app)

oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url=(
        "https://accounts.google.com/.well-known/openid-configuration"
    ),
    client_kwargs={"scope": "openid email profile"}
)


# ==========================================
# LOGIN CONFIGURATION
# ==========================================

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Please log in to access WattsUp."
login_manager.login_message_category = "error"


# ==========================================
# DATABASE MODELS
# ==========================================

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(60), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    appliances = db.relationship(
        "Appliance",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Appliance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    watts = db.Column(db.Float, nullable=False)
    hours = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

with app.app_context():
    db.create_all()


# ==========================================
# APPLIANCE DATA
# ==========================================

def get_appliances():
    appliances = Appliance.query.filter_by(
        user_id=current_user.id
    ).all()

    return [
        {
            "id": appliance.id,
            "name": appliance.name,
            "watts": appliance.watts,
            "hours": appliance.hours,
            "quantity": appliance.quantity
        }
        for appliance in appliances
    ]


# ==========================================
# ELECTRICITY CALCULATIONS
# ==========================================

def calculate_appliance_usage(appliance):
    daily_kwh = (
        appliance["watts"]
        * appliance["hours"]
        * appliance["quantity"]
    ) / 1000

    monthly_kwh = daily_kwh * 30

    return daily_kwh, monthly_kwh


def calculate_total_usage(appliances):
    total_daily = 0
    total_monthly = 0

    for appliance in appliances:
        daily, monthly = calculate_appliance_usage(appliance)
        total_daily += daily
        total_monthly += monthly

    return total_daily, total_monthly


# ==========================================
# TOP CONSUMERS
# ==========================================

def get_top_appliances(appliances, limit=5):

    total_daily, _ = calculate_total_usage(appliances)

    top_appliances = []

    for appliance in appliances:

        daily_kwh, monthly_kwh = calculate_appliance_usage(appliance)

        percentage = (
            (daily_kwh / total_daily) * 100
            if total_daily > 0
            else 0
        )

        top_appliances.append({
            **appliance,
            "daily_kwh": daily_kwh,
            "monthly_kwh": monthly_kwh,
            "percentage": percentage
        })

    return sorted(
        top_appliances,
        key=lambda appliance: appliance["daily_kwh"],
        reverse=True
    )[:limit]


# ==========================================
# GOOGLE USERNAME HELPER
# ==========================================

def create_unique_username(name, email):
    base_name = re.sub(
        r"[^a-zA-Z0-9_.-]",
        "",
        name or ""
    ).strip("._-")

    if not base_name:
        base_name = email.split("@")[0]

    base_name = base_name[:45]
    username = base_name
    counter = 1

    while User.query.filter_by(username=username).first():
        suffix = str(counter)
        username = base_name[:60 - len(suffix)] + suffix
        counter += 1

    return username


# ==========================================
# REGISTRATION
# ==========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password:
            flash("Please complete all required fields.", "error")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for("register"))

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing_user:
            flash("Username or email is already registered.", "error")
            return redirect(url_for("register"))

        new_user = User(username=username, email=email)
        new_user.set_password(password)

        try:
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)

            flash(
                "Your WattsUp account has been created successfully!",
                "success"
            )

            return redirect(url_for("dashboard"))

        except IntegrityError:
            db.session.rollback()
            flash("That username or email is already taken.", "error")

        except Exception:
            db.session.rollback()
            app.logger.exception("Registration failed.")
            flash("Unable to create your account. Please try again.", "error")

        return redirect(url_for("register"))

    return render_template("register.html")


# ==========================================
# GOOGLE SIGN-IN
# ==========================================

@app.route("/login/google")
def google_login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if not os.getenv("GOOGLE_CLIENT_ID") or not os.getenv("GOOGLE_CLIENT_SECRET"):
        flash("Google sign-in is not configured yet.", "error")
        return redirect(url_for("login"))

    redirect_uri = url_for("google_callback", _external=True)

    return oauth.google.authorize_redirect(redirect_uri)


@app.route("/login/google/callback")
def google_callback():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get("userinfo")

        if not user_info:
            user_info = oauth.google.get("userinfo").json()

        email = (user_info.get("email") or "").strip().lower()
        email_verified = user_info.get("email_verified", False)

        if not email or email_verified is not True:
            flash(
                "Google sign-in requires a verified email address.",
                "error"
            )
            return redirect(url_for("login"))

        user = User.query.filter_by(email=email).first()

        if user:
            login_user(user)
            flash("Welcome back to WattsUp!", "success")
            return redirect(url_for("dashboard"))

        username = create_unique_username(
            user_info.get("name", ""),
            email
        )

        new_user = User(username=username, email=email)
        new_user.set_password(secrets.token_urlsafe(32))

        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)

        flash(
            "Your WattsUp account was created using Google!",
            "success"
        )

        return redirect(url_for("dashboard"))

    except IntegrityError:
        db.session.rollback()
        flash(
            "This account may already exist. Please try signing in again.",
            "error"
        )
        return redirect(url_for("login"))

    except Exception:
        db.session.rollback()
        app.logger.exception("Google sign-in failed.")
        flash(
            "Google sign-in was unsuccessful. Please try again.",
            "error"
        )
        return redirect(url_for("login"))


# ==========================================
# LOGIN
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash("Welcome back to WattsUp!", "success")
            return redirect(url_for("dashboard"))

        flash("Invalid email address or password.", "error")

    return render_template("login.html")


# ==========================================
# LOGOUT
# ==========================================

@app.route("/logout")
@login_required
def logout():

    logout_user()
    flash("You have successfully logged out.", "success")

    return redirect(url_for("login"))


# ==========================================
# DASHBOARD
# ==========================================

@app.route("/")
@app.route("/dashboard")
@login_required
def dashboard():

    appliances = get_appliances()

    total_daily, total_monthly = calculate_total_usage(appliances)

    top_appliances = get_top_appliances(appliances)

    return render_template(
        "dashboard.html",
        appliances=appliances,
        total_daily=total_daily,
        total_monthly=total_monthly,
        top_appliances=top_appliances
    )


# ==========================================
# ELECTRICITY CALCULATOR
# ==========================================

@app.route("/calculator", methods=["GET", "POST"])
@login_required
def calculator():

    appliances = get_appliances()
    total_daily, total_monthly = calculate_total_usage(appliances)

    rate = 12.00

    if request.method == "POST":
        try:
            rate = float(request.form.get("rate", 12.00))

            if rate <= 0:
                raise ValueError

        except (ValueError, TypeError):
            flash("Please enter a valid electricity rate.", "error")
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
        monthly_bill=monthly_bill
    )


# ==========================================
# SAVINGS ANALYSIS
# ==========================================

@app.route("/savings", methods=["GET", "POST"])
@login_required
def savings():

    appliances = get_appliances()

    calculated = False
    selected_appliance = None
    selected_index = None

    new_hours = 0
    rate = 12.00

    original_daily = 0
    reduced_daily = 0
    daily_savings = 0
    monthly_savings = 0
    money_savings = 0
    old_hours = 0

    if request.method == "POST":

        try:
            selected_index = int(
                request.form.get("appliance_index", "")
            )

            new_hours = float(
                request.form.get("new_hours", "")
            )

            rate = float(
                request.form.get("rate", 12.00)
            )

            if selected_index < 0 or selected_index >= len(appliances):
                raise ValueError

            selected_appliance = appliances[selected_index]

            old_hours = float(selected_appliance["hours"])

            if (
                new_hours < 0
                or new_hours > old_hours
                or rate <= 0
            ):
                raise ValueError

            original_daily = (
                selected_appliance["watts"]
                * old_hours
                * selected_appliance["quantity"]
            ) / 1000

            reduced_daily = (
                selected_appliance["watts"]
                * new_hours
                * selected_appliance["quantity"]
            ) / 1000

            daily_savings = original_daily - reduced_daily

            monthly_savings = daily_savings * 30

            money_savings = monthly_savings * rate

            calculated = True

        except (ValueError, TypeError):
            flash(
                "Please select a valid appliance and enter valid operating hours and electricity rate. Reduced hours cannot exceed original hours.",
                "error"
            )

            selected_index = None
            selected_appliance = None
            new_hours = 0
            rate = 12.00

        except Exception:
            app.logger.exception("Savings analysis failed.")
            flash(
                "Unable to calculate savings. Please try again.",
                "error"
            )

    return render_template(
        "savings.html",
        appliances=appliances,
        calculated=calculated,
        selected_appliance=selected_appliance,
        selected_index=selected_index,
        new_hours=new_hours,
        rate=rate,
        old_hours=old_hours,
        original_daily=original_daily,
        reduced_daily=reduced_daily,
        daily_savings=daily_savings,
        monthly_savings=monthly_savings,
        money_savings=money_savings
    )


# ==========================================
# BILL COMPARISON
# ==========================================

@app.route("/comparison", methods=["GET", "POST"])
@login_required
def comparison():

    appliances = get_appliances()
    total_daily, total_monthly = calculate_total_usage(appliances)

    rate = 12.00
    actual_bill = None
    estimated_bill = total_monthly * rate
    comparison_done = False
    difference = 0
    variance_percentage = 0
    result_status = "equal"

    if request.method == "POST":
        try:
            rate = float(request.form.get("rate", 12.00))
            actual_bill = float(request.form.get("actual_bill", 0))

            if rate <= 0 or actual_bill < 0:
                raise ValueError

            estimated_bill = total_monthly * rate
            difference = actual_bill - estimated_bill

            if difference > 0:
                result_status = "higher"
            elif difference < 0:
                result_status = "lower"
            else:
                result_status = "equal"

            if estimated_bill > 0:
                variance_percentage = (
                    abs(difference) / estimated_bill
                ) * 100

            comparison_done = True

        except (ValueError, TypeError):
            flash(
                "Please enter a valid electricity rate and actual bill.",
                "error"
            )

            rate = 12.00
            actual_bill = None
            estimated_bill = total_monthly * rate
            comparison_done = False
            difference = 0
            variance_percentage = 0
            result_status = "equal"

    return render_template(
        "comparison.html",
        appliances=appliances,
        total_daily=total_daily,
        total_monthly=total_monthly,
        rate=rate,
        estimated_bill=estimated_bill,
        actual_bill=actual_bill,
        comparison_done=comparison_done,
        difference=difference,
        variance_percentage=variance_percentage,
        result_status=result_status
    )


# ==========================================
# APPLIANCE MANAGER
# ==========================================

@app.route("/appliances", methods=["GET", "POST"])
@login_required
def appliances():

    if request.method == "POST":

        name = request.form.get("name", "").strip()

        try:
            watts = float(request.form.get("watts", 0))
            hours = float(request.form.get("hours", 0))
            quantity = int(request.form.get("quantity", 1))

            if (
                not name
                or watts <= 0
                or hours < 0
                or hours > 24
                or quantity <= 0
            ):
                raise ValueError

            new_appliance = Appliance(
                user_id=current_user.id,
                name=name,
                watts=watts,
                hours=hours,
                quantity=quantity
            )

            db.session.add(new_appliance)
            db.session.commit()

            flash("Appliance added successfully!", "success")

        except ValueError:
            flash("Please enter valid appliance information.", "error")

        except Exception:
            db.session.rollback()
            app.logger.exception("Adding appliance failed.")
            flash("Unable to add appliance. Please try again.", "error")

        return redirect(url_for("appliances"))

    appliance_list = get_appliances()

    return render_template(
        "appliances.html",
        appliances=appliance_list
    )


# ==========================================
# EDIT APPLIANCE
# ==========================================

@app.route("/appliances/edit/<int:index>", methods=["POST"])
@login_required
def edit_appliance(index):

    appliances = get_appliances()

    if index < 0 or index >= len(appliances):
        flash("Appliance not found.", "error")
        return redirect(url_for("appliances"))

    appliance_id = appliances[index]["id"]

    appliance = Appliance.query.filter_by(
        id=appliance_id,
        user_id=current_user.id
    ).first()

    if not appliance:
        flash("Appliance not found.", "error")
        return redirect(url_for("appliances"))

    try:
        appliance.name = request.form.get("name", "").strip()
        appliance.watts = float(request.form.get("watts", 0))
        appliance.hours = float(request.form.get("hours", 0))
        appliance.quantity = int(request.form.get("quantity", 1))

        if (
            not appliance.name
            or appliance.watts <= 0
            or appliance.hours < 0
            or appliance.hours > 24
            or appliance.quantity <= 0
        ):
            raise ValueError

        db.session.commit()
        flash("Appliance updated successfully!", "success")

    except ValueError:
        db.session.rollback()
        flash("Please enter valid appliance information.", "error")

    except Exception:
        db.session.rollback()
        app.logger.exception("Updating appliance failed.")
        flash("Unable to update appliance.", "error")

    return redirect(url_for("appliances"))


# ==========================================
# DELETE APPLIANCE
# ==========================================

@app.route("/delete_appliance/<int:index>", methods=["POST"])
@login_required
def delete_appliance(index):

    appliances = get_appliances()

    if index < 0 or index >= len(appliances):
        flash("Appliance not found.", "error")
        return redirect(url_for("appliances"))

    appliance_id = appliances[index]["id"]

    appliance = Appliance.query.filter_by(
        id=appliance_id,
        user_id=current_user.id
    ).first()

    if not appliance:
        flash("Appliance not found.", "error")
        return redirect(url_for("appliances"))

    try:
        db.session.delete(appliance)
        db.session.commit()
        flash("Appliance deleted successfully.", "success")

    except Exception:
        db.session.rollback()
        app.logger.exception("Deleting appliance failed.")
        flash("Unable to delete appliance.", "error")

    return redirect(url_for("appliances"))


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)
