"""Flask application setup for the MVC project."""

from flask import Flask
from dotenv import load_dotenv
from urllib.parse import quote_plus
import os

from models import db
from controllers.main_controller import main_bp
from controllers.db_controller import db_bp
from controllers.auth_controller import auth_bp
from controllers.dashboard_controller import dashboard_bp
from controllers.admin_controller import admin_bp
from controllers.student_controller import student_bp

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

app = Flask(__name__, template_folder="templates", static_folder="static")

mysql_user = os.getenv("MYSQL_USER", "")
mysql_password = os.getenv("MYSQL_PASSWORD", "")
mysql_host = os.getenv("MYSQL_HOST") or "localhost"
mysql_port = os.getenv("MYSQL_PORT") or "3306"
mysql_db = os.getenv("MYSQL_DB", "")
secret_key = os.getenv("SECRET_KEY")

encoded_user = quote_plus(mysql_user)
encoded_password = quote_plus(mysql_password)

app.config["SECRET_KEY"] = secret_key
app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{encoded_user}:{encoded_password}@{mysql_host}:{mysql_port}/{mysql_db}"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
app.register_blueprint(main_bp)
app.register_blueprint(db_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(student_bp)

if __name__ == "__main__":
    app.run(port=5001, debug=True)
