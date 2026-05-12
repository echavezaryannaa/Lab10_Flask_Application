from werkzeug.utils import secure_filename
from forms import RegisterForm, LoginForm, ProfileForm
from models import db, User
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__, instance_relative_config=True)

# Secret key and database config
app.config['SECRET_KEY'] = 'secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Upload config (MUST be before routes)
app.config['UPLOAD_FOLDER'] = os.path.join(app.static_folder, 'uploads')
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Initialize database
db.init_app(app)

# Login manager
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Home
@app.route('/')
def home():
    return render_template('home.html')

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():
        existing_user = User.query.filter_by(email=form.email.data).first()

        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(form.password.data)

        role = 'viewer'
        if form.email.data == 'echavezadmin@gmail.com':
            role = 'admin'

        user = User(
            email=form.email.data,
            password=hashed_pw,
            role=role
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")
        return redirect(url_for('login'))

    return render_template('register.html', form=form)

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()

        if user and check_password_hash(user.password, form.password.data):
            login_user(user)
            flash("Login successful!")
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid email or password.")

    return render_template('login.html', form=form)

# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.")
    return redirect(url_for('home'))

# Dashboard
@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', user=current_user)

# Profile
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    form = ProfileForm()

    if form.validate_on_submit():

        # Update display name
        current_user.display_name = (
            form.display_name.data
        )

        # Check if image exists
        if form.profile_image.data:

            image = form.profile_image.data

            # Allowed MIME types
            allowed_mime_types = [
                'image/jpeg',
                'image/png'
            ]

            # Validate MIME type
            if image.mimetype not in allowed_mime_types:

                flash("Invalid image type.")

                return redirect(
                    url_for('profile')
                )

            # Secure filename
            filename = secure_filename(
                image.filename
            )

            # Save image path
            image_path = os.path.join(
                app.config['UPLOAD_FOLDER'],
                filename
            )

            # Save image
            image.save(image_path)

            # Save filename in database
            current_user.image_filename = (
                filename
            )

        # Commit changes
        db.session.commit()

        flash("Profile updated successfully!")

        return redirect(
            url_for('dashboard')
        )

    return render_template(
        'profile.html',
        form=form
    )

# 404 handler
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

# Run app
if __name__ == '__main__':
    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(debug=True)