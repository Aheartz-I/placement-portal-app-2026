from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, Admin, Student, Company, Drive, Application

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
            return redirect(url_for("admin_dashboard"))

        # Check Student
        student = Student.query.filter_by(email=email, password=password).first()
        if student:
            if not student.is_active:
                return "Your account has been deactivated by Admin."
            session["user_id"] = student.id
            session["role"] = "student"
            return redirect(url_for("student_dashboard"))

        # Check Company
        company = Company.query.filter_by(email=email, password=password).first()
        if company:
            if not company.is_approved:
                return "Company not approved by Admin yet"
            if not company.is_active:
                return "Your company account has been deactivated by Admin."
            session["user_id"] = company.id
            session["role"] = "company"
            return redirect(url_for("company_dashboard"))

        return "Invalid Credentials"

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        role = request.form.get("role")

        if role == "student":
            student = Student(name=name, email=email, password=password)
            db.session.add(student)
            db.session.commit()
            return redirect(url_for("login"))

        elif role == "company":
            company = Company(name=name, email=email, password=password)
            db.session.add(company)
            db.session.commit()
            return "Company registered. Wait for admin approval."

    return render_template("register.html")


@app.route("/admin")
def admin_dashboard():
    if "role" in session and session["role"] == "admin":

        total_companies = Company.query.count()
        total_students = Student.query.count()
        total_drives = Drive.query.count()
        total_applications = Application.query.count()

        search_company = request.args.get("company_search")
        if search_company:
            companies = Company.query.filter(
                Company.name.contains(search_company)
            ).all()
        else:
            companies = Company.query.all()


        search_student = request.args.get("student_search")
        if search_student:
            students = Student.query.filter(
                Student.name.contains(search_student)
            ).all()
        else:
            students = Student.query.all()

        drives = Drive.query.all()
        applications = Application.query.all()

        return render_template(
            "admin_dashboard.html",
            total_companies=total_companies,
            total_students=total_students,
            total_drives=total_drives,
            total_applications=total_applications,
            companies=companies,
            students=students,
            drives=drives,
            applications=applications
        )

    return redirect(url_for("login"))


@app.route("/deactivate_student/<int:student_id>")
def deactivate_student(student_id):
    if "role" in session and session["role"] == "admin":
        student = Student.query.get(student_id)
        if student:
            student.is_active = False
            db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/activate_student/<int:student_id>")
def activate_student(student_id):
    if "role" in session and session["role"] == "admin":
        student = Student.query.get(student_id)
        if student:
            student.is_active = True
            db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/approve_company/<int:company_id>")
def approve_company(company_id):
    if "role" in session and session["role"] == "admin":
        company = Company.query.get(company_id)
        if company:
            company.is_approved = True
            db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/reject_company/<int:company_id>")
def reject_company(company_id):
    if "role" in session and session["role"] == "admin":
        company = Company.query.get(company_id)
        if company:
            company.is_approved = False
            db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/approve_drive/<int:drive_id>")
def approve_drive(drive_id):
    if "role" in session and session["role"] == "admin":
        drive = Drive.query.get(drive_id)
        if drive:
            drive.is_approved = True
            db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/reject_drive/<int:drive_id>")
def reject_drive(drive_id):
    if "role" in session and session["role"] == "admin":
        drive = Drive.query.get(drive_id)
        if drive:
            drive.is_approved = False
            db.session.commit()
        return redirect(url_for("admin_dashboard"))
    return redirect(url_for("login"))


@app.route("/student")
def student_dashboard():
    if "role" in session and session["role"] == "student":
        return "Welcome Student Dashboard"
    return redirect(url_for("login"))



@app.route("/company")
def company_dashboard():
    if "role" in session and session["role"] == "company":
        return "Welcome Company Dashboard"
    return redirect(url_for("login"))



@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))



if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # Create predefined admin if not exists
        if not Admin.query.filter_by(username="admin").first():
            admin = Admin(username="admin", password="admin123")
            db.session.add(admin)
            db.session.commit()

       


    app.run(debug=True)