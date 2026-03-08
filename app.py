from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, Admin, Student, Company, Drive, Application
import os


app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


@app.route("/")
def index():
    return render_template("index.html")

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

        
        student = Student.query.filter_by(email=email, password=password).first()
        if student:
            if not student.is_active:
                return "Your account has been deactivated by Admin."

            session["user_id"] = student.id
            session["role"] = "student"
            session["name"] = student.name   

            return redirect(url_for("student_dashboard"))

        
        company = Company.query.filter_by(email=email, password=password).first()
        if company:
            if not company.is_approved:
                return "Company not approved by Admin yet"

            if not company.is_active:
                return "Your company account has been deactivated by Admin."

            session["user_id"] = company.id
            session["role"] = "company"
            session["name"] = company.name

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
            student = Student(name=name, email=email, password=password, department=None, skills=None, resume_filename=None)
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


@app.route("/activate_company/<int:company_id>")
def activate_company(company_id):
    company = Company.query.get(company_id)

    if company:
        company.is_active = True
        db.session.commit()

    return redirect(url_for("admin_dashboard"))


@app.route("/deactivate_company/<int:company_id>")
def deactivate_company(company_id):
    company = Company.query.get(company_id)

    if company:
        company.is_active = False
        db.session.commit()

    return redirect(url_for("admin_dashboard"))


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

        student = Student.query.get(session["user_id"])

        search = request.args.get("search")

        if search: 
            search_term = f"%{search}%"

            drives = Drive.query.join(Company).filter(
                Drive.is_approved == True,
                Drive.status == "Active",
                (
                    Drive.job_title.ilike(search_term) |
                    Company.name.ilike(search_term) |
                    Drive.required_skills.ilike(search_term)
                )
            ).all()

        else:
            drives = Drive.query.filter_by(is_approved=True, status="Active").all()

        applications = Application.query.filter_by(student_id=student.id).all()
        applied_drive_ids = [a.drive_id for a in applications]

        return render_template(
            "student_dashboard.html",
            student=student,
            drives=drives,
            applications=applications,
            applied_drive_ids=applied_drive_ids
        )

    return redirect(url_for("login"))



@app.route("/company")
def company_dashboard():
    if "role" in session and session["role"] == "company":

        company = Company.query.get(session["user_id"])

        
        if not company.is_approved:
            return "Your company account is waiting for admin approval"

        drives = Drive.query.filter_by(company_id=company.id).all()

        applications = Application.query.join(Drive).filter(
            Drive.company_id == company.id
        ).all()

        return render_template(
            "company_dashboard.html",
            company=company,
            drives=drives,
            applications=applications
        )

    return redirect(url_for("login"))



@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/create_drive", methods=["GET", "POST"])
def create_drive():
    if "role" in session and session["role"] == "company":

        company = Company.query.get(session["user_id"])

        if request.method == "POST":

            drive_name = request.form.get("drive_name")
            job_title = request.form.get("job_title")
            description = request.form.get("description")
            required_skills = request.form.get("required_skills")
            experience_required = request.form.get("experience_required")
            salary = request.form.get("salary")
            location = request.form.get("location")

            new_drive = Drive(
                drive_name=drive_name,
                job_title=job_title,
                description=description,
                required_skills=required_skills,
                experience_required=experience_required,
                salary=salary,
                location=location,
                company_id=company.id
            )

            db.session.add(new_drive)
            db.session.commit()

            return redirect(url_for("company_dashboard"))

        return render_template("create_drive.html")

    return redirect(url_for("login"))


@app.route("/close_drive/<int:drive_id>")
def close_drive(drive_id):
    if "role" in session and session["role"] == "company":

        drive = Drive.query.get(drive_id)

        if drive and drive.company_id == session["user_id"]:
            drive.status = "Closed"
            db.session.commit()

        return redirect(url_for("company_dashboard"))

    return redirect(url_for("login"))


@app.route("/activate_drive/<int:drive_id>")
def activate_drive(drive_id):
    if "role" in session and session["role"] == "company":

        drive = Drive.query.get(drive_id)

        if drive and drive.company_id == session["user_id"]:
            drive.status = "Active"
            db.session.commit()

        return redirect(url_for("company_dashboard"))

    return redirect(url_for("login"))


@app.route("/drive_applications/<int:drive_id>")
def drive_applications(drive_id):

    if "role" in session and session["role"] == "company":

        drive = Drive.query.get(drive_id)

        if drive and drive.company_id == session["user_id"]:
            applications = Application.query.filter_by(drive_id=drive_id).all()

            return render_template(
                "drive_applications.html",
                drive=drive,
                applications=applications
            )

    return redirect(url_for("login"))





@app.route("/select_application/<int:app_id>")
def select_application(app_id):
    if "role" in session and session["role"] == "company":
        application = Application.query.get(app_id)
        if application:
            application.status = "Selected"
            db.session.commit()
        return redirect(url_for("drive_applications", drive_id=application.drive_id))
    return redirect(url_for("login"))





@app.route("/shortlist_application/<int:application_id>")
def shortlist_application(application_id):
    if "role" in session and session["role"] == "company":
        application = Application.query.get(application_id)
        if application:
            application.status = "Shortlisted"
            db.session.commit()

        return redirect(url_for("drive_applications", drive_id=application.drive_id))

    return redirect(url_for("login"))


@app.route("/reject_application/<int:application_id>")
def reject_application(application_id):
    if "role" in session and session["role"] == "company":
        application = Application.query.get(application_id)
        if application:
            application.status = "Rejected"
            db.session.commit()

        return redirect(url_for("drive_applications", drive_id=application.drive_id))

    return redirect(url_for("login"))


@app.route("/apply/<int:drive_id>")
def apply_drive(drive_id):

    if "role" in session and session["role"] == "student":

        student_id = session["user_id"]

        existing_application = Application.query.filter_by(
            student_id=student_id,
            drive_id=drive_id
        ).first()

        if existing_application:
            return redirect(url_for("student_dashboard"))

        new_application = Application(
            student_id=student_id,
            drive_id=drive_id
        )

        db.session.add(new_application)
        db.session.commit()

        return redirect(url_for("student_dashboard"))

    return redirect(url_for("login"))


@app.route("/student_profile", methods=["GET","POST"])
def student_profile():

    if "role" in session and session["role"] == "student":

        student = Student.query.get(session["user_id"])

        if request.method == "POST":

            department = request.form.get("department")
            skills = request.form.get("skills")

            resume = request.files.get("resume")

            if resume and resume.filename != "":
                resume_filename = resume.filename
                resume.save(os.path.join("static/resumes", resume_filename))
                student.resume_filename = resume_filename

            student.department = department
            student.skills = skills

            db.session.commit()

            return redirect(url_for("student_dashboard"))

        return render_template("student_profile.html", student=student)

    return redirect(url_for("login"))


@app.route("/interview_application/<int:application_id>")
def interview_application(application_id):

    if "role" in session and session["role"] == "company":

        application = Application.query.get(application_id)

        if application:
            application.status = "Interview"
            db.session.commit()

        return redirect(url_for("drive_applications", drive_id=application.drive_id))

    return redirect(url_for("login"))


@app.route("/place_application/<int:application_id>")
def place_application(application_id):

    if "role" in session and session["role"] == "company":

        application = Application.query.get(application_id)

        if application:
            application.status = "Placed"
            db.session.commit()

        return redirect(url_for("drive_applications", drive_id=application.drive_id))

    return redirect(url_for("login"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        
        if not Admin.query.filter_by(username="admin").first():
            admin = Admin(username="admin", password="admin123")
            db.session.add(admin)
            db.session.commit()

       
    app.run(debug=True)