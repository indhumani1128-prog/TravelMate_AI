
from flask import Flask, render_template, request, jsonify, session, redirect
import csv
import os
from dotenv import load_dotenv
from google import genai
import markdown
import bleach
from google.genai import types
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from agent_tools import (
    calculate_trip_cost,
    search_packages,
    get_agent_packages
)
load_dotenv()

app = Flask(
    __name__,
    template_folder="app/templates",
    static_folder="app/static"
)
app.secret_key = os.environ["SECRET_KEY"]

@app.route("/")
def home():
    packages = []

    with open("data/travel_packages.csv", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        packages = list(reader)

    budget = request.args.get("budget", type=int)

    if budget is not None:
        packages = [
            p for p in packages
            if int(p["price"]) <= budget
        ]

    return render_template(
        "index.html",
        packages=packages
    )

@app.route("/results")
def results():

    budget = request.args.get("budget", type=int)
    destination = request.args.get("destination", "").strip().lower()
    days = request.args.get("days", type=int)

    packages = []

    with open("data/travel_packages.csv", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        for p in reader:
            if (
                (budget is None or int(p["price"]) <= budget)
                and (not destination or destination in p["destination"].lower())
                and (days is None or int(p["days"]) <= days)
            ):
                packages.append(p)

    return render_template(
        "results.html",
        packages=packages,
        budget=budget
    )
@app.route("/booking/<destination>", methods=["GET", "POST"])
def booking(destination):
 
    import csv
    import uuid

    with open("data/travel_packages.csv", encoding="utf-8-sig") as file:
        packages = list(csv.DictReader(file))

    package = next(
        (p for p in packages
         if p["destination"].lower() == destination.lower()),
        None
    )

    if package is None:
        return "Destination not found", 404

    if request.method == "POST":
        name = request.form.get("name")
        travel_date = request.form.get("travel_date")
        travellers = int(request.form.get("travellers", 1))

        if travellers < 1:
            return "Invalid number of travellers", 400

        price = int(package["price"])
        total_amount = price * travellers

        booking_id = "TM-" + uuid.uuid4().hex[:8].upper()

        # Save demo booking to CSV
        import os

        file_path = "data/bookings.csv"
        file_exists = os.path.exists(file_path)

        with open(file_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            if not file_exists:
                writer.writerow([
                    "Booking ID", "Name", "Destination",
                    "Travel Date", "Travellers",
                    "Price", "Total Amount"
                ])

            writer.writerow([
                booking_id, name, destination,
                travel_date, travellers,
                price, total_amount
            ])

        return render_template(
            "confirmation.html",
            name=name,
            destination=destination,
            travel_date=travel_date,
            travellers=travellers,
            price=price,
            total_amount=total_amount,
            booking_id=booking_id
        )

    return render_template("booking.html", destination=destination)

@app.route("/history")
def history():
    import csv
    import os

    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != "user":
        return "Access denied", 403

    bookings = []
    user_id = str(session["user_id"])

    if os.path.exists("data/bookings.csv"):
        with open("data/bookings.csv",
                  encoding="utf-8-sig") as file:
            for row in csv.DictReader(file):
                if row.get("User ID") == user_id:
                    bookings.append(row)

    return render_template(
        "history.html",
        bookings=bookings
    )

@app.route("/international")
def international():
    import csv

    with open("data/international_packages.csv",
              encoding="utf-8-sig") as file:
        packages = list(csv.DictReader(file))

    country = request.args.get("country", "").strip().lower()

    if country:
        packages = [
            p for p in packages
            if country in p["country"].lower()
            or country in p["destination"].lower()
        ]

    return render_template(
        "international.html",
        packages=packages,
        searched=bool(country)
    )


@app.route("/international/booking/<destination>", methods=["GET", "POST"])
def international_booking(destination):
    import csv
    import uuid
    import os
    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != "user":
        return "Access denied", 403
    with open("data/international_packages.csv", encoding="utf-8-sig") as file:
        packages = list(csv.DictReader(file))

    package = next(
        (p for p in packages
         if p["destination"].lower() == destination.lower()),
        None
    )

    if package is None:
        return "International package not found", 404

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        travel_date = request.form.get("travel_date", "")
        travellers = request.form.get("travellers", "1")

        if not name or not travel_date or not travellers.isdigit():
            return "Please enter valid booking details", 400

        travellers = int(travellers)

        if travellers < 1:
            return "Travellers must be at least 1", 400

        price = int(package["price"])
        total_amount = price * travellers
        booking_id = "INT-" + uuid.uuid4().hex[:8].upper()

        file_path = "data/bookings.csv"
        file_exists = os.path.exists(file_path) and os.path.getsize(file_path) > 0

        with open(file_path, "a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            if not file_exists:
                writer.writerow([
                    "Booking ID", "Name", "Destination",
                    "Travel Date", "Travellers",
                    "Price", "Total Amount", "User ID"
                ])

            writer.writerow([
                booking_id, name, destination,
                travel_date, travellers,
                price, total_amount, session["user_id"]
            ])

        return render_template(
            "confirmation.html",
            name=name,
            destination=destination,
            travel_date=travel_date,
            travellers=travellers,
            price=price,
            total_amount=total_amount,
            booking_id=booking_id
        )

    return render_template(
        "international_booking.html",
        package=package
    )



@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():
    answer = ""
    answer_html = ""

    if request.method == "POST":
        question = request.form.get("question", "").strip()

        if question:
            try:
                client = genai.Client(
                    api_key=os.getenv("GEMINI_API_KEY")
                )

                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=question
                )

                answer = response.text or "No response received."

            except Exception as e:
                print("Gemini Error:", e)
                answer = "AI connection error. Check terminal."

            answer_html = bleach.clean(
                markdown.markdown(answer),
                tags=[
                    "h1", "h2", "h3", "h4",
                    "p", "strong", "em",
                    "ul", "ol", "li",
                    "br", "blockquote", "code", "pre"
                ],
                strip=True
            )

    return render_template(
        "chatbot.html",
        answer_html=answer_html
    )
def search_packages(destination="", max_budget=None):
    results = []

    files = [
        "travel_packages.csv",
        "international_packages.csv"
    ]

    for filename in files:
        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data",
            filename
        )

        if not os.path.exists(file_path):
            continue

        with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)

            for package in reader:
                location = (
                    package.get("destination")
                    or package.get("country")
                    or ""
                )

                price_text = str(package.get("price", "0"))
                price_text = price_text.replace(",", "").replace("₹", "")

                try:
                    price = float(price_text)
                except ValueError:
                    continue

                if destination and destination.lower() not in location.lower():
                    continue

                if max_budget is not None and price > max_budget:
                    continue

                package["category"] = filename
                results.append(package)

    return results
@app.route("/chat-api", methods=["POST"])
def chat_api():
    print("CHAT API REQUEST RECEIVED", flush=True)
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()

           # TravelMate AI Customer Support
    q = question.lower()

    if "website" in q or "webpage" in q or "url" in q:
        return jsonify({
            "answer": "Our local website: http://127.0.0.1:5000"
        })

    elif "address" in q or "office location" in q:
        return jsonify({
            "answer": (
                "## TravelMate AI - Contact Details\n\n"
                "📍 **Office Address:**\n\n"
                "Thanjavur, Tamil Nadu, India (Demo)\n\n"
                "📞 **Mobile Number:** +91 XXXXX XXXXX (Demo)\n\n"
                "📧 **Email:** support@example.com\n\n"
                "🕒 **Working Hours:**\n\n"
                "- Monday to Saturday: 9 AM to 6 PM\n"
                "- Sunday: Holiday\n\n"
                "### Customer Support\n\n"
                "- Travel Package Enquiries\n"
                "- Booking Assistance\n"
                "- Cancellation and Refund Assistance\n"
                "- Travel Planning Assistance\n\n"
                "Thank you for choosing TravelMate AI!"
            )
        })

    elif "phone" in q or "mobile" in q or "helpline" in q:
        return jsonify({
            "answer": "📞 Customer Care: +91 XXXXX XXXXX (Demo)"
        })

    elif "email" in q or "mail id" in q:
        return jsonify({
            "answer": "📧 Email: support@example.com (Demo)"
        })

    elif "working hours" in q or "office time" in q:
        return jsonify({
            "answer": (
                "**Working Hours**\n\n"
                "- Monday to Saturday: 9 AM to 6 PM\n"
                "- Sunday: Holiday"
            )
        })

    elif "customer support" in q or "customer care" in q or "contact" in q:
        return jsonify({
            "answer": (
                "**Customer Support**\n\n"
                "- Booking Assistance\n"
                "- Cancellation and Refund\n"
                "- Travel Enquiries\n\n"
                "Contact details are available in our website footer."
            )
        })
    # Load TravelMate AI datasets
    package_details = ""

    files = [
        ("Indian Packages", "travel_packages.csv"),
        ("International Packages", "international_packages.csv")
    ]

    
    for category, filename in files:
        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "data",
            filename
        )

        print("CSV PATH:", file_path, flush=True)
        print("FILE EXISTS:", os.path.exists(file_path), flush=True)

        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)

                package_details += f"\n{category}:\n"

                for package in reader:
                    package_details += str(package) + "\n"

    print("LOADED TRAVEL DATA:", package_details[:1000], flush=True)
    prompt = f"""
You are TravelMate AI, a helpful AI assistant.

You can answer both travel-related and general
knowledge questions.

Follow these rules:

1. Answer general questions using your knowledge.
2. Answer questions about Python, AI, education,
   technology, science and general knowledge.
3. If the user asks about a destination generally,
   explain its culture, attractions and location.
4. Give package details only when the user asks
   about travel packages, prices or booking.
5. Use the dataset for official package details.
6. Never invent package prices or booking confirmations.
7. Give simple, clear and friendly answers.
8. Use headings and bullet points when helpful.
9. Reply in the language used by the customer.
10. If information is uncertain, say so.

TRAVEL PACKAGE DATA:
{package_details}

USER QUESTION:
{question}
"""
    try:
        client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY"),
            http_options=types.HttpOptions(timeout=20000)
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        answer = response.text or "No response received."
        return jsonify({"answer": answer})

    except Exception as e:
        import traceback
        print("Chat API Error:", type(e).__name__, flush=True)
        traceback.print_exc()

        if "503" in str(e):
            return jsonify({
                "answer": "AI is busy. Please try again later."
            })

        return jsonify({
            "answer": "AI connection error. Please try again."
        }), 500

    

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role", "")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = sqlite3.connect("travelmate.db")
        conn.row_factory = sqlite3.Row

        user = conn.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        ).fetchone()

        conn.close()

        if user and check_password_hash(
            user["password_hash"], password
        ) and user["role"] == role:

            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]

           

            
            if role == "admin":
                return redirect("/admin-dashboard")

            elif role == "agent":
                return redirect("/agent-dashboard")

            else:
                return redirect("/user-dashboard")

        return render_template(
            "login.html",
            error="Invalid username, password or role."
        )

    return render_template("login.html")



@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "")

        if not name or not username or len(password) < 8:
            return render_template(
                "register.html",
                error="Please enter valid details and an 8-character password."
            )

        if role not in ["user", "agent"]:
            return render_template(
                "register.html",
                error="Invalid role selected."
            )

        password_hash = generate_password_hash(password)

        conn = sqlite3.connect("travelmate.db")

        try:
            conn.execute(
                """INSERT INTO users
                (name, username, password_hash, role)
                VALUES (?, ?, ?, ?)""",
                (name, username, password_hash, role)
            )
            conn.commit()

        except sqlite3.IntegrityError:
            return render_template(
                "register.html",
                error="Username already exists."
            )

        finally:
            conn.close()

        return redirect("/login")

    return render_template("register.html")
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/user-dashboard")
def user_dashboard():
    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != "user":
        return redirect("/")

    return render_template("user_dashboard.html")

@app.route("/agent-dashboard")
def agent_dashboard():

    if session.get("role") != "agent":
        return redirect("/login")

    return render_template("agent_dashboard.html")

@app.route("/agent-packages")

@app.route("/agent-packages")
def agent_packages():
    if session.get("role") != "agent":
        return redirect("/login")

    import sqlite3

    conn = sqlite3.connect("travelmate.db")
    conn.row_factory = sqlite3.Row

    packages = conn.execute(
        """
        SELECT * FROM travel_packages
        WHERE agent_id = ?
        ORDER BY id DESC
        """,
        (session.get("user_id"),)
    ).fetchall()

    conn.close()

    return render_template(
        "agent_packages.html",
        packages=packages
    )

@app.route("/agent-bookings")
def agent_bookings():

    if session.get("role") != "agent":
        return redirect("/login")

    import csv
    import os

    bookings = []

    if os.path.exists("data/bookings.csv"):
        with open("data/bookings.csv", "r", encoding="utf-8-sig") as file:
            bookings = list(csv.DictReader(file))

    return render_template(
        "agent_bookings.html",
        bookings=bookings
    )

@app.route("/agent-customers")
def agent_customers():

    if session.get("role") != "agent":
        return redirect("/login")

    import csv
    import os

    customers = {}

    if os.path.exists("data/bookings.csv"):
        with open("data/bookings.csv", "r", encoding="utf-8-sig") as file:
            bookings = csv.DictReader(file)

            for booking in bookings:
                name = booking["Name"].strip()
                destination = booking["Destination"].strip()
                amount = float(booking["Total Amount"])

                if name not in customers:
                    customers[name] = {
                        "name": name,
                        "total_bookings": 0,
                        "destinations": set(),
                        "total_spent": 0
                    }

                customers[name]["total_bookings"] += 1
                customers[name]["destinations"].add(destination)
                customers[name]["total_spent"] += amount

    customer_list = []

    for customer in customers.values():
        customer["destinations"] = ", ".join(
            sorted(customer["destinations"])
        )
        customer_list.append(customer)

    return render_template(
        "agent_customers.html",
        customers=customer_list
    )

@app.route("/add-package", methods=["GET", "POST"])
def add_package():

    if session.get("role") != "agent":
        return redirect("/login")

    if request.method == "POST":

        package_name = request.form.get("package_name", "").strip()
        destination = request.form.get("destination", "").strip()
        duration = request.form.get("duration", "").strip()
        description = request.form.get("description", "").strip()

        try:
            price = float(request.form.get("price", ""))
        except ValueError:
            return "Invalid price", 400

        if not package_name or not destination or not duration or price < 0:
            return "Please enter valid package details", 400

        conn = sqlite3.connect("travelmate.db")

        try:
            conn.execute("""
                INSERT INTO travel_packages
                (package_name, destination, price,
                 duration, description, agent_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                package_name,
                destination,
                price,
                duration,
                description,
                session["user_id"]
            ))

            conn.commit()

        finally:
            conn.close()

        return redirect("/agent-packages")

    return render_template("add_package.html")



@app.route("/admin-dashboard")
def admin_dashboard():

    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != "admin":
        return "Access denied", 403

    conn = sqlite3.connect("travelmate.db")

    total_users = conn.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'user'"
    ).fetchone()[0]

    total_agents = conn.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'agent'"
    ).fetchone()[0]

    total_packages = conn.execute(
        "SELECT COUNT(*) FROM travel_packages"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_agents=total_agents,
        total_packages=total_packages
    )

@app.route("/admin-users")
def admin_users():

    if session.get("role") != "admin":
        return "Access denied", 403

    conn = sqlite3.connect("travelmate.db")
    conn.row_factory = sqlite3.Row

    records = conn.execute(
        """SELECT id, name, username, role
           FROM users
           WHERE role = 'user'"""
    ).fetchall()

    conn.close()

    return render_template(
        "admin_records.html",
        title="Registered Users",
        records=records
    )


@app.route("/admin-agents")
def admin_agents():

    if session.get("role") != "admin":
        return "Access denied", 403

    conn = sqlite3.connect("travelmate.db")
    conn.row_factory = sqlite3.Row

    records = conn.execute(
        """SELECT id, name, username, role
           FROM users
           WHERE role = 'agent'"""
    ).fetchall()

    conn.close()

    return render_template(
        "admin_records.html",
        title="Travel Agents",
        records=records
    )


@app.route("/admin-packages")
def admin_packages():

    if session.get("role") != "admin":
        return "Access denied", 403

    conn = sqlite3.connect("travelmate.db")
    conn.row_factory = sqlite3.Row

    records = conn.execute(
        """SELECT
               p.id,
               p.package_name,
               p.destination,
               p.price,
               p.duration,
               u.username AS agent
           FROM travel_packages p
           LEFT JOIN users u
           ON p.agent_id = u.id"""
    ).fetchall()

    conn.close()

    return render_template(
        "admin_records.html",
        title="Travel Packages",
        records=records
    )
@app.route("/admin-indian-packages")
def admin_indian_packages():

    if session.get("role") != "admin":
        return "Access denied", 403

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "travel_packages.csv"
    )

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        records = list(csv.DictReader(file))

    return render_template(
        "admin_records.html",
        title="Indian Travel Packages",
        records=records
    )
@app.route("/admin-booking-history")
def admin_booking_history():

    if session.get("role") != "admin":
        return "Access denied", 403

    import os
    import csv

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "bookings.csv"
    )

    with open(file_path, newline="", encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))

    records.reverse()

    return render_template(
        "admin_records.html",
        title="Booking History",
        records=records
    )

@app.route("/admin-international-packages")
def admin_international_packages():

    if session.get("role") != "admin":
        return "Access denied", 403

    import os
    import csv

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "international_packages.csv"
    )

    with open(file_path, newline="", encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))

    return render_template(
        "admin_records.html",
        title="International Travel Packages",
        records=records
    )
@app.route("/admin-bookings")
def admin_bookings():

    if session.get("role") != "admin":
        return "Access denied", 403

    import os
    import csv

    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "bookings.csv"
    )

    with open(file_path, newline="", encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))

    return render_template(
        "admin_records.html",
        title="All Bookings",
        records=records
    )
if __name__ == "__main__":
    app.run(debug=True)

