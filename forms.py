from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length

class RegisterForm(FlaskForm):

    username = StringField(
        "Username",
        validators=[DataRequired(), Length(min=3, max=20)]
    )

    email = StringField(
        "Email",
        validators=[DataRequired(), Email()]
    )

    password = PasswordField(
        "Password",
        validators=[DataRequired(), Length(min=6)]
    )

    submit = SubmitField("Register")

class LoginForm(FlaskForm):


    email = StringField(
    "Email",
    validators=[
        DataRequired(),
        Email()
    ]
)

    password = PasswordField(
    "Password",
    validators=[
        DataRequired()
    ]
)

    submit = SubmitField("Login")


    

class ProductForm(FlaskForm):

    name = StringField(
        "Product Name",
        validators=[DataRequired()]
    )

    price = StringField(
        "Price",
        validators=[DataRequired()]
    )

    description = StringField(
        "Description",
        validators=[DataRequired()]
    )

    submit = SubmitField("Add Product")
    

