
from app import app, db
from models import User, Job
from werkzeug.security import generate_password_hash

def populate():
    with app.app_context():
        db.drop_all() # Reset DB to add new tables
        db.create_all()
        
        # Check if data exists
        if User.query.first():
            print("Database already populated.")
            return

        # Users
        admin = User(username="Admin", email="admin@fakefree.com", password=generate_password_hash("admin123"), role="admin")
        employer = User(username="TechCorp", email="hr@techcorp.com", password=generate_password_hash("employer123"), role="employer", is_verified=True)
        bad_employer = User(username="Scam LLC", email="scam@money.com", password=generate_password_hash("scam123"), role="employer", is_verified=False)
        student = User(username="John Doe", email="john@student.com", password=generate_password_hash("student123"), role="student")

        db.session.add_all([admin, employer, bad_employer, student])
        db.session.flush() # get IDs

        # Jobs
        job1 = Job(
            title="Software Engineer Intern",
            description="Join our team to build scalable systems. Requirements: Python, JS. No hidden fees.",
            company="TechCorp",
            employer_id=employer.id,
            status="Verified",
            trust_score=95
        )

        job2 = Job(
            title="Marketing Assistant - Fast Cash",
            description="Make $5000 a week working from home! No experience needed. Just pay a small processing fee to start.",
            company="Easy Money Inc.",
            employer_id=bad_employer.id,
            status="Fake",
            trust_score=10
        )
        
        job3 = Job(
            title="Data Analyst",
            description="Analyze data trends. Remote position. Competitive salary.",
            company="TechCorp",
            employer_id=employer.id,
            status="Verified",
            trust_score=88
        )

        db.session.add_all([job1, job2, job3])
        db.session.commit()
        print("Database populated with dummy data!")

if __name__ == "__main__":
    populate()
