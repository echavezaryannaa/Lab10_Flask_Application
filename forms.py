from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Email, Length

class RegisterForm(FlaskForm):
# Add Max Length to Email Field in RegisterForm
    email = StringField(
        'Email',
        validators=[InputRequired(), Email(), Length(max=50)],
        # Add Field Description to Email Input
        description="Your school email address"
    )
    password = PasswordField(
        'Password',
        validators=[InputRequired(), Length(min=4)]
    )
    submit = SubmitField('Register')

class LoginForm(FlaskForm):
    email = StringField(
        'Email',
        validators=[InputRequired(), Email()],
        # Add Field Description to Email Input
        description="Your school email address"
    )
    password = PasswordField(
        'Password',
        validators=[InputRequired()]
    )
    submit = SubmitField('Login')