from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, Admin, Student, Company

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


@app.route("/")
def home():
    return "Placement Portal Application Running"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        # Check Admin
        admin = Admin.query.filter_by(username=email, password=password).first()
        if admin:
            session["user_id"] = admin.id
            session["role"] = "admin"
            return redirect(url_for("home"))

        # Check Student
        student = Student.query.filter_by(email=email, password=password).first()
        if student:
            session["user_id"] = student.id
            session["role"] = "student"
            return redirect(url_for("home"))

        # Check Company
        company = Company.query.filter_by(email=email, password=password).first()
        if company:
            if not company.is_approved:
                return "Company not approved by Admin yet"
            session["user_id"] = company.id
            session["role"] = "company"
            return redirect(url_for("home"))

        return "Invalid Credentials"

    return render_template("login.html")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # Create predefined admin if not exists
        if not Admin.query.filter_by(username="admin").first():
            admin = Admin(username="admin", password="admin123")
            db.session.add(admin)
            db.session.commit()

    app.run(debug=True)