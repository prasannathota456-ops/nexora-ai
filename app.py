from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from groq import Groq
from dotenv import load_dotenv
import os


# =========================
# LOAD ENV
# =========================
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "nexora-secret")

# =========================
# DATABASE
# =========================
DATABASE_URL = os.getenv("DATABASE_URL")

if DATABASE_URL:
    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
else:
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# =========================
# GROQ
# =========================
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = None

if GROQ_API_KEY:
    client = Groq(api_key=GROQ_API_KEY)

# =========================
# USER MODEL
# =========================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(100),
        nullable=False
    )

# =========================
# LEAD MODEL
# =========================
class Lead(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    company = db.Column(
        db.String(100),
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(100),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="New"
    )
# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("index.html")

# =========================
# SIGNUP
# =========================
@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            return "Email and Password Required"

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            return "User already exists"

        user = User(
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("signup.html")

# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()

        user = User.query.filter_by(email=email).first()

        if user is None:
            return "User not found"

        # Password check remove chesam
        session["user"] = user.email

        return redirect("/crm")

    return render_template("login.html")
# =========================
# CRM DASHBOARD
# =========================
@app.route("/crm", methods=["GET", "POST"])
def crm():

    if "user" not in session:
        return redirect("/login")

    ai_reply = ""

    if request.method == "POST":

        prompt = request.form.get("prompt")

        if prompt:

            if client is None:
                ai_reply = "Groq API Key not configured."

            else:
                try:

                    response = client.chat.completions.create(
                        model="llama-3.3-70b-versatile",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ]
                    )

                    ai_reply = (
                        response
                        .choices[0]
                        .message
                        .content
                    )

                except Exception as e:
                    ai_reply = str(e)

    leads = Lead.query.order_by(Lead.id.desc()).all()

    total_leads = Lead.query.count()

    converted = Lead.query.filter_by(
        status="Converted"
    ).count()

    customers = converted

    revenue = customers * 1000
    active_users = User.query.count()

    conversion_rate = 0

    if total_leads > 0:
        conversion_rate = round(
            (converted / total_leads) * 100
        )

    return render_template(
        "crm.html",
        user=session["user"],
        leads=leads,
        total_leads=total_leads,
        customers=customers,
        revenue=revenue,
        active_users=total_leads,
        conversion_rate=conversion_rate,
        ai_reply=ai_reply
    )

# =========================
# ADD LEAD
# =========================
@app.route("/add-lead", methods=["POST"])
def add_lead():

    if "user" not in session:
        return redirect("/login")

    company = request.form.get("company")
    name = request.form.get("name")
    email = request.form.get("email")

    if not company or not name or not email:
        return redirect("/crm")

    lead = Lead(
        company=company,
        name=name,
        email=email,
        status="New"
    )

    db.session.add(lead)
    db.session.commit()

    return redirect("/leads")

@app.route("/leads")
def leads():

    if "user" not in session:
        return redirect("/login")

    leads = Lead.query.order_by(
        Lead.id.desc()
    ).all()

    total_leads = Lead.query.count()

    customers = Lead.query.filter_by(
        status="Converted"
    ).count()

    conversion_rate = 0

    if total_leads > 0:
        conversion_rate = round(
            (customers / total_leads) * 100
        )

    return render_template(
        "leads.html",
        leads=leads,
        total_leads=total_leads,
        customers=customers,
        conversion_rate=conversion_rate
    )
# =========================
# CONVERT LEAD
# =========================
@app.route("/convert/<int:lead_id>")
def convert_lead(lead_id):

    if "user" not in session:
        return redirect("/login")

    lead = Lead.query.get_or_404(lead_id)

    lead.status = "Converted"

    db.session.commit()

    return redirect("/crm")

# =========================
# DELETE LEAD
# =========================
@app.route("/delete-lead/<int:lead_id>")
def delete_lead(lead_id):

    if "user" not in session:
        return redirect("/login")

    lead = Lead.query.get_or_404(lead_id)

    db.session.delete(lead)
    db.session.commit()

    return redirect("/crm")

# =========================
# ANALYTICS
# =========================
@app.route("/analytics")
def analytics():

    if "user" not in session:
        return redirect("/login")

    total_leads = Lead.query.count()

    converted = Lead.query.filter_by(
        status="Converted"
    ).count()

    customers = converted

    revenue = customers * 500

    conversion_rate = 0

    if total_leads > 0:
        conversion_rate = round(
            (converted / total_leads) * 100
        )

    customer_growth = [
        round(customers * 0.10),
        round(customers * 0.15),
        round(customers * 0.20),
        round(customers * 0.30),
        round(customers * 0.40),
        round(customers * 0.50),
        round(customers * 0.60),
        round(customers * 0.70),
        round(customers * 0.80),
        round(customers * 0.90),
        round(customers * 0.95),
        customers
    ]

    revenue_growth = [
        round(revenue * 0.10),
        round(revenue * 0.15),
        round(revenue * 0.20),
        round(revenue * 0.30),
        round(revenue * 0.40),
        round(revenue * 0.50),
        round(revenue * 0.60),
        round(revenue * 0.70),
        round(revenue * 0.80),
        round(revenue * 0.90),
        round(revenue * 0.95),
        revenue
    ]

    return render_template(
        "analytics.html",
        user=session["user"],
        total_leads=total_leads,
        converted=converted,
        customers=customers,
        revenue=revenue,
        conversion_rate=conversion_rate,
        customer_growth=customer_growth,
        revenue_growth=revenue_growth
    )

# =========================
# AI CHAT PAGE
# =========================
@app.route("/ai-chat", methods=["GET", "POST"])
def ai_chat():

    if "user" not in session:
        return redirect("/login")

    reply = ""

    if request.method == "POST":

        prompt = request.form.get("prompt")

        if client is None:
            reply = "Groq API Key not configured."

        else:
            try:

                chat = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                reply = (
                    chat
                    .choices[0]
                    .message
                    .content
                )

            except Exception as e:
                reply = str(e)

    return render_template(
        "ai-chat.html",
        reply=reply
    )

# =========================
# USERS PAGE
# =========================
@app.route("/users")
def users():
    users = User.query.all()

    html = "<h2>Registered Users</h2><hr>"

    for user in users:
        html += f"""
        <p>Email: {user.email}</p>
        <p>Password: {user.password}</p>
        <hr>
        """

    return html

# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():

    session.pop("user", None)

    return redirect("/")

# =========================
# CREATE DB + RUN
# =========================
@app.route("/ai-assistant", methods=["GET", "POST"])
def ai_assistant():

    if "user" not in session:
        return redirect("/login")

    ai_reply = ""
    prompt = ""

    if request.method == "POST":

        prompt = request.form.get("prompt")

        if client is None:
            ai_reply = "Groq API Key not configured."

        else:
            try:
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                ai_reply = response.choices[0].message.content

            except Exception as e:
                ai_reply = str(e)

    return render_template(
        "ai-chat.html",
        ai_reply=ai_reply,
        prompt=prompt
    )
@app.route("/reports")
def reports():

    if "user" not in session:
        return redirect("/login")

    # =====================
    # BASIC STATS
    # =====================
    total_leads = Lead.query.count()

    converted = Lead.query.filter_by(status="Converted").count()

    customers = converted

    revenue = customers * 1000   # you can change multiplier

    # =====================
    # SAFETY CHECKS
    # =====================
    if total_leads == 0:
        conversion_rate = 0
    else:
        conversion_rate = round((converted / total_leads) * 100)

    # =====================
    # GROWTH DATA (CHART)
    # =====================
    customer_growth = [
        round(customers * i)
        for i in [0.10, 0.15, 0.20, 0.30, 0.40, 0.50,
                  0.60, 0.70, 0.80, 0.90, 0.95, 1.0]
    ]

    revenue_growth = [
        round(revenue * i)
        for i in [0.10, 0.15, 0.20, 0.30, 0.40, 0.50,
                  0.60, 0.70, 0.80, 0.90, 0.95, 1.0]
    ]

    # =====================
    # RETURN TEMPLATE
    # =====================
    return render_template(
        "reports.html",
        total_leads=total_leads,
        converted=converted,
        customers=customers,
        revenue=revenue,
        conversion_rate=conversion_rate,
        customer_growth=customer_growth,
        revenue_growth=revenue_growth
    )


if __name__ == "__main__":

    with app.app_context():
        db.create_all()

    app.run(debug=True)