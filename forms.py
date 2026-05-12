from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms import PasswordField
from wtforms import SubmitField

from flask_wtf.file import FileField
from flask_wtf.file import FileAllowed

from wtforms.validators import (
    InputRequired,
    Email,
    Length
)


class RegisterForm(FlaskForm):

    email = StringField(
        'Email',
        validators=[
            InputRequired(),
            Email()
        ]
    )

    password = PasswordField(
        'Password',
        validators=[
            InputRequired(),
            Length(min=4)
        ]
    )

    submit = SubmitField('Register')


class LoginForm(FlaskForm):

    email = StringField(
        'Email',
        validators=[
            InputRequired(),
            Email()
        ]
    )

    password = PasswordField(
        'Password',
        validators=[
            InputRequired()
        ]
    )

    submit = SubmitField('Login')


class ProfileForm(FlaskForm):

    display_name = StringField(
        'Display Name',
        validators=[InputRequired()]
    )

    profile_image = FileField(
        'Upload Profile Picture',
        validators=[
            FileAllowed(
                ['jpg', 'jpeg', 'png'],
                'Only JPG, JPEG, and PNG allowed!'
            )
        ]
    )

    submit = SubmitField('Update Profile')