
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Job, Application
from verifier import MLFraudDetector

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hackathon-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

# Initialize the new ML-based verifier
verifier = MLFraudDetector()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check email and password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        username = request.form.get('username')
        password = request.form.get('password')
        role = request.form.get('role') # student or employer

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', 'warning')
            return redirect(url_for('register'))

        new_user = User(email=email, username=username, password=generate_password_hash(password), role=role)
        db.session.add(new_user)
        db.session.commit()
        login_user(new_user)
        return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'employer':
        jobs = Job.query.filter_by(employer_id=current_user.id).all()
        return render_template('dashboard.html', jobs=jobs)
    elif current_user.role == 'admin':
        jobs = Job.query.all() # Admin sees all
        return render_template('dashboard.html', jobs=jobs)
    else:
        # Student
        return redirect(url_for('jobs'))

@app.route('/post_job', methods=['GET', 'POST'])
@login_required
def post_job():
    if current_user.role != 'employer':
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        company = request.form.get('company')
        
        # Verify
        verification = verifier.verify_job(title, description, company)
        
        new_job = Job(title=title, description=description, company=company, 
                      employer_id=current_user.id, 
                      status=verification['status'], 
                      trust_score=verification['score'])
        db.session.add(new_job)
        db.session.commit()
        
        flash(f'Job Posted! Status: {verification["status"]}', 'success')
        return redirect(url_for('dashboard'))
        
    return render_template('post_job.html')

    return render_template('post_job.html')

@app.route('/job/<int:job_id>')
def job_details(job_id):
    job = Job.query.get_or_404(job_id)
    return render_template('job_details.html', job=job)

@app.route('/jobs')
def jobs():
    verified_jobs = Job.query.filter_by(status='Verified').all()
    return render_template('jobs.html', jobs=verified_jobs)

@app.route('/api/analyze', methods=['POST'])
def analyze_job():
    data = request.get_json()
    title = data.get('title', '')
    description = data.get('description', '')
    company = data.get('company', '')
    
    result = verifier.verify_job(title, description, company)
    return result

@app.route('/apply/<int:job_id>')
@login_required
def apply_job(job_id):
    if current_user.role != 'student':
        flash('Only students can apply for jobs.', 'warning')
        return redirect(url_for('job_details', job_id=job_id))
        
    # Check if already applied
    existing_app = Application.query.filter_by(job_id=job_id, user_id=current_user.id).first()
    if existing_app:
        flash('You have already applied for this job.', 'info')
    else:
        new_app = Application(job_id=job_id, user_id=current_user.id)
        db.session.add(new_app)
        db.session.commit()
        flash('Application submitted successfully!', 'success')
        
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
