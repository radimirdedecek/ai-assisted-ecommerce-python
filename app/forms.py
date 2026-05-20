from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    TextAreaField,
    DecimalField,
    IntegerField,
    SelectField,
    BooleanField,
    SubmitField,
)
from wtforms.validators import DataRequired, Email, EqualTo, Length, NumberRange, Optional
from flask_wtf.file import FileField, FileAllowed


class RegistrationForm(FlaskForm):
    """Form for user registration"""

    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=50)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm Password", validators=[DataRequired(), EqualTo("password", message="Passwords must match")]
    )
    first_name = StringField("First Name", validators=[DataRequired(), Length(max=50)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=50)])


class LoginForm(FlaskForm):
    """Form for user login"""

    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember Me")
    submit = SubmitField("Login")


class ProfileUpdateForm(FlaskForm):
    """Form for updating user profile"""

    first_name = StringField("First Name", validators=[DataRequired(), Length(max=50)])
    last_name = StringField("Last Name", validators=[DataRequired(), Length(max=50)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    address = TextAreaField("Address", validators=[Optional(), Length(max=500)])
    city = StringField("City", validators=[Optional(), Length(max=50)])
    state = StringField("State/Province", validators=[Optional(), Length(max=50)])
    zip_code = StringField("ZIP/Postal Code", validators=[Optional(), Length(max=20)])
    country = StringField("Country", validators=[Optional(), Length(max=50)])
    phone = StringField("Phone", validators=[Optional(), Length(max=20)])
    password = PasswordField("New Password (leave blank to keep current)", validators=[Optional(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm New Password", validators=[Optional(), EqualTo("password", message="Passwords must match")]
    )


class ProductForm(FlaskForm):
    """Form for creating/editing products"""

    name = StringField("Product Name", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=2000)])
    price = DecimalField("Price", validators=[DataRequired(), NumberRange(min=0.01)])
    stock_quantity = IntegerField("Stock Quantity", validators=[DataRequired(), NumberRange(min=0)])
    image_url = StringField("Image URL", validators=[Optional(), Length(max=500)])
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])


class CheckoutForm(FlaskForm):
    """Form for checkout process"""

    shipping_address = TextAreaField("Shipping Address", validators=[DataRequired(), Length(max=500)])
    billing_address = TextAreaField(
        "Billing Address (leave blank if same as shipping)", validators=[Optional(), Length(max=500)]
    )
    payment_method = SelectField(
        "Payment Method",
        choices=[("credit_card", "Credit Card"), ("paypal", "PayPal"), ("bank_transfer", "Bank Transfer")],
        validators=[DataRequired()],
    )
    card_number = StringField("Card Number", validators=[Optional(), Length(min=13, max=19)])
    card_expiry = StringField("Expiry Date (MM/YY)", validators=[Optional(), Length(min=5, max=5)])
    card_cvc = StringField("CVC", validators=[Optional(), Length(min=3, max=4)])


class SearchForm(FlaskForm):
    """Form for product search"""

    search_query = StringField("Search", validators=[Optional(), Length(max=100)])
    category_id = SelectField("Category", coerce=int, validators=[Optional()])
    min_price = DecimalField("Min Price", validators=[Optional(), NumberRange(min=0)])
    max_price = DecimalField("Max Price", validators=[Optional(), NumberRange(min=0)])
