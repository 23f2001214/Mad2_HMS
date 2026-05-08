from flask import current_app
from app import db
from app.models import User, Department


def init_db():
    # Ensure we are inside an app context
    if current_app is None:
        raise RuntimeError("init_db must be called inside an app context")
    db.create_all()
    print("Database tables have been created successfully")
    # Create default admin if not exists(Programatically Creating DB)
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@hospital.com',
            role='admin'
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin account created with default credentials")
    else:
        print("Admin account already exists in the system")


    # Create default departments if none exist
    if Department.query.count() == 0:
        departments = [
            Department(name='Cardiology', description='Heart and cardiovascular system'),
            Department(name='Neurology', description='Brain and nervous system'),
            Department(name='Orthopedics', description='Bones and muscles'),
            Department(name='Pediatrics', description='Children healthcare'),
            Department(name='Oncology', description='Cancer treatment')
        ]
        db.session.add_all(departments)
        db.session.commit()
        print("Default hospital departments have been set up")
    else:
        print("Hospital departments are already configured")


    print("Database initialization process completed successfully")
