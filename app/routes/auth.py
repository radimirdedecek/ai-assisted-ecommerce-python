from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models import User
from app.forms import RegistrationForm, LoginForm, ProfileUpdateForm

bp = Blueprint("auth", __name__)


@bp.route("/register", methods=["GET", "POST"])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = RegistrationForm()

    if form.validate_on_submit():
        # Check if username or email already exists
        existing_user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.email.data)
        ).first()

        if existing_user:
            if existing_user.username == form.username.data:
                flash("Username already exists. Please choose a different one.", "danger")
            else:
                flash("Email already registered. Please use a different email.", "danger")
            return render_template("auth/register.html", form=form)

        # Create new user
        user = User(
            username=form.username.data,
            email=form.email.data,
            first_name=form.first_name.data,
            last_name=form.last_name.data,
        )
        user.password = form.password.data

        db.session.add(user)
        db.session.commit()

        flash("Your account has been created! You can now log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form=form)


@bp.route("/login", methods=["GET", "POST"])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and user.verify_password(form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get("next")

            flash("Login successful!", "success")
            return redirect(next_page) if next_page else redirect(url_for("main.home"))
        else:
            flash("Login failed. Please check email and password.", "danger")

    return render_template("auth/login.html", form=form)


@bp.route("/logout")
@login_required
def logout():
    """User logout"""
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("main.home"))


@bp.route("/profile/update", methods=["GET", "POST"])
@login_required
def update_profile():
    """Update user profile"""
    form = ProfileUpdateForm()

    if form.validate_on_submit():
        # Check if email is being changed and if it's already taken
        if form.email.data != current_user.email:
            existing_user = User.query.filter_by(email=form.email.data).first()
            if existing_user:
                flash("Email already registered. Please use a different email.", "danger")
                return render_template("auth/update_profile.html", form=form)

        # Update user fields
        current_user.first_name = form.first_name.data
        current_user.last_name = form.last_name.data
        current_user.email = form.email.data
        current_user.address = form.address.data
        current_user.city = form.city.data
        current_user.state = form.state.data
        current_user.zip_code = form.zip_code.data
        current_user.country = form.country.data
        current_user.phone = form.phone.data

        # Update password if provided
        if form.password.data:
            current_user.password = form.password.data

        db.session.commit()

        flash("Your profile has been updated!", "success")
        return redirect(url_for("main.profile"))

    elif request.method == "GET":
        # Pre-populate form with current user data
        form.first_name.data = current_user.first_name
        form.last_name.data = current_user.last_name
        form.email.data = current_user.email
        form.address.data = current_user.address
        form.city.data = current_user.city
        form.state.data = current_user.state
        form.zip_code.data = current_user.zip_code
        form.country.data = current_user.country
        form.phone.data = current_user.phone

    return render_template("auth/update_profile.html", form=form)


@bp.route("/profile/delete", methods=["POST"])
@login_required
def delete_profile():
    """Delete user account"""
    # In a real application, you might want to anonymize data instead of deleting
    # or implement a soft delete with a confirmation email

    # For now, we'll just delete the user
    db.session.delete(current_user)
    db.session.commit()

    logout_user()
    flash("Your account has been deleted.", "info")
    return redirect(url_for("main.home"))
