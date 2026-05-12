from flask import Flask, render_template, redirect
from flask import url_for, request, flash
from flask_login import LoginManager
from flask_login import login_user
from flask_login import login_required
from flask_login import logout_user
from flask_login import current_user
from werkzeug.security import generate_password_hash
from werkzeug.security import check_password_hash
from forms import RegisterForm, LoginForm
from models import db, User, Student
import os


app = Flask(__name__, instance_relative_config=True)

# Step 4: Optional debug logs for checking folders and files
current_working_directory = os.getcwd()
static_folder_path = app.static_folder
print(f"DEBUG: Current working directory: {current_working_directory}")
print(f"DEBUG: Flask static folder: {static_folder_path}")
print(f"DEBUG: Does static folder exist? {os.path.isdir(static_folder_path)}")

css_file_path = os.path.join(
    static_folder_path,
    'css',
    'style.css'
)
print(f"DEBUG: Expected style.css path: {css_file_path}")
print(f"DEBUG: Does style.css exist? {os.path.exists(css_file_path)}")


# Step 5: Configure secret key and database path
app.config['SECRET_KEY'] = 'secret-key'

app.config['SQLALCHEMY_DATABASE_URI'] = \
    'sqlite:///' + os.path.join(app.instance_path, 'app.db')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Step 6: Initialize database and login manager
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Home Page
@app.route('/')
def home():
    return render_template('home.html')

# Register new user
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()
        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))
        hashed_pw = generate_password_hash(
            form.password.data
        )
        role = 'viewer'

        # Admin account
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

    return render_template(
        'register.html',
        form=form
    )

# Login page route
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(
            email=form.email.data
        ).first()
        if user and check_password_hash(
            user.password,
            form.password.data
        ):
            login_user(user)
            flash("Login successful!")
            return redirect(url_for('students'))
        else:
            flash("Invalid email or password.")

    return render_template(
        'login.html',
        form=form
    )

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.")
    return redirect(url_for('home'))

@app.route('/students')
@login_required
def students():
    student_list = Student.query.all()
    return render_template(
        'students.html',
        students=student_list
    )

# Add student route
@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
    if current_user.role != 'admin':
        flash("Access denied. Admin only.")
        return redirect(url_for('students'))
    name = request.form['name']
    email = request.form['email']
    student = Student(
        full_name=name,
        email=email
    )

    db.session.add(student)
    db.session.commit()
    flash("Student added successfully.")
    return redirect(url_for('students'))

# Delete student route
@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
    if current_user.role != 'admin':
        flash("Access denied. Admin only.")
        return redirect(url_for('students'))

    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash("Student deleted.")
    return redirect(url_for('students'))

# Custom 404 Error Handler
@app.errorhandler(404)
def page_not_found(e):
    # Display custom 404 page
    return render_template('404.html'), 404

# Run application
if __name__ == '__main__':
    os.makedirs(app.instance_path, exist_ok=True)
    with app.app_context():
        db.create_all()

    app.run(debug=True)