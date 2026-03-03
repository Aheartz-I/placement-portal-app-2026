from flask import Flask
from config import Config
from models import db, Admin

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)


@app.route("/")
def home():
    return "Placement Portal Application Running"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()

        # Create predefined admin if not exists
        if not Admin.query.filter_by(username="admin").first():
            admin = Admin(username="admin", password="admin123")
            db.session.add(admin)
            db.session.commit()

    app.run(debug=True)