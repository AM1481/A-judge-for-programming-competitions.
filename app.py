from flask import Flask, render_template_string, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import (
    LoginManager, UserMixin, login_user, logout_user, login_required, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-secret-key"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///judge.db"

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


PAGE = """
<!doctype html>
<html><head><title>Judge</title></head>
<body style="font-family:sans-serif;max-width:420px;margin:60px auto">
  {% if current_user.is_authenticated %}
    Logged in as <b>{{ current_user.username }}</b> | <a href="{{ url_for('logout') }}">Log out</a>
  {% else %}
    <a href="{{ url_for('login') }}">Log in</a> | <a href="{{ url_for('register') }}">Register</a>
  {% endif %}
  {% for msg in get_flashed_messages() %}<p>{{ msg }}</p>{% endfor %}
  {{ body|safe }}
</body></html>
"""

REGISTER_FORM = """
<h2>Register</h2>
<form method="post">
  Username <input name="username" required><br><br>
  Email <input name="email" type="email" required><br><br>
  Password <input name="password" type="password" required><br><br>
  <button type="submit">Create account</button>
</form>
"""

LOGIN_FORM = """
<h2>Log in</h2>
<form method="post">
  Username <input name="username" required><br><br>
  Password <input name="password" type="password" required><br><br>
  <button type="submit">Log in</button>
</form>
"""


def page(body):
    return render_template_string(PAGE, body=body)


@app.route("/")
@login_required
def home():
    return page(f"<h2>Welcome, {current_user.username}!</h2>")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if len(password) < 8:
            flash("Password must be at least 8 characters.")
        elif User.query.filter_by(username=username).first():
            flash("That username is already taken.")
        elif User.query.filter_by(email=email).first():
            flash("That email is already registered.")
        else:
            user = User(username=username, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Account created. You can log in now.")
            return redirect(url_for("login"))
    return page(REGISTER_FORM)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = User.query.filter_by(username=request.form["username"].strip()).first()
        if user and user.check_password(request.form["password"]):
            login_user(user)
            return redirect(url_for("home"))
        flash("Wrong username or password.")
    return page(LOGIN_FORM)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for("login"))


with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)