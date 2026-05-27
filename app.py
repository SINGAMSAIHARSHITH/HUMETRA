from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.secret_key = "humetra_secret"

# DATABASE
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///humetra.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# USER TABLE
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(100))

    interest = db.Column(db.String(100))


# POST TABLE
class Post(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    user_email = db.Column(db.String(100))

    interest = db.Column(db.String(100))

    content = db.Column(db.Text)


# LOGIN PAGE
@app.route("/")
def home():

    return render_template("login.html")


# SIGNUP PAGE
@app.route("/signup")
def signup():

    return render_template("signup.html")


# CREATE ACCOUNT
@app.route("/create-account", methods=["POST"])
def create_account():

    email = request.form["email"]

    password = request.form["password"]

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

    return redirect("/")


# LOGIN
@app.route("/login", methods=["POST"])
def login():

    email = request.form["email"]

    password = request.form["password"]

    user = User.query.filter_by(
        email=email,
        password=password
    ).first()

    if user:

        session["user"] = email

        if not user.interest:

            return redirect("/onboarding")

        return redirect("/dashboard")

    return "Invalid Email or Password"


# ONBOARDING PAGE
@app.route("/onboarding")
def onboarding():

    if "user" not in session:

        return redirect("/")

    return render_template("onboarding.html")


# SAVE INTEREST
@app.route("/save-interest", methods=["POST"])
def save_interest():

    interest = request.form["interest"]

    user = User.query.filter_by(
        email=session["user"]
    ).first()

    user.interest = interest

    db.session.commit()

    return redirect("/dashboard")


# DASHBOARD
@app.route("/dashboard")
def dashboard():

    if "user" not in session:

        return redirect("/")

    user = User.query.filter_by(
        email=session["user"]
    ).first()

    posts = Post.query.filter_by(
        interest=user.interest
    ).all()

    return render_template(
        "dashboard.html",
        email=user.email,
        interest=user.interest,
        posts=posts
    )


# CREATE POST
@app.route("/create-post", methods=["POST"])
def create_post():

    if "user" not in session:

        return redirect("/")

    content = request.form["content"]

    user = User.query.filter_by(
        email=session["user"]
    ).first()

    post = Post(
        user_email=user.email,
        interest=user.interest,
        content=content
    )

    db.session.add(post)

    db.session.commit()

    return redirect("/dashboard")


# ABOUT PAGE
@app.route("/about")
def about():

    return render_template("about.html")


# LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# RUN
if __name__ == "__main__":

    with app.app_context():

        db.create_all()

    app.run(debug=True)