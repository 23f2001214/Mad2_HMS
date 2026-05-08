from flask import Blueprint, request, jsonify
from datetime import datetime


from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from datetime import timedelta
from app import db
from app.models import User, Patient, Doctor


auth_bp = Blueprint('auth', __name__)



@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    username = data.get('username')
    password = data.get('password')


    if not username or not password:
        return jsonify({'error': 'Please provide both username and password'}), 400


    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Authentication failed. Please check your credentials'}), 401


    if not user.is_active:
        return jsonify({'error': 'Your account has been deactivated. Contact administrator'}), 403


    # Create JWT token
    access_token = create_access_token(
        identity=str(user.id),
        expires_delta=timedelta(hours=12)
    )


    profile = None
    if user.role == 'patient':
        profile = Patient.query.filter_by(user_id=user.id).first()
    elif user.role == 'doctor':
        profile = Doctor.query.filter_by(user_id=user.id).first()


    return jsonify({
        'access_token': access_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        },
        'profile': profile.to_dict() if profile else None
    }), 200


from datetime import datetime


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}


    required_fields = ['username', 'email', 'password', 'full_name', 'contact_number']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'The field {field} cannot be empty'}), 400


    # Unique checks
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'This username is already taken. Please choose another'}), 400


    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'An account with this email already exists'}), 400


    # Create user
    user = User(
        username=data['username'],
        email=data['email'],
        role='patient'
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.flush()  # get user.id


    # Normalize and convert fields
    dob_str = data.get('date_of_birth') or None
    dob = None
    if dob_str:
        try:
            # 'YYYY-MM-DD' -> Python date object
            dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Date format is incorrect. Please use YYYY-MM-DD format'}), 400


    gender = data.get('gender') or None
    address = data.get('address') or None
    blood_group = data.get('blood_group') or None


    # Create patient profile
    patient = Patient(
        user_id=user.id,
        full_name=data['full_name'],
        contact_number=data['contact_number'],
        date_of_birth=dob,
        gender=gender,
        address=address,
        blood_group=blood_group
    )
    db.session.add(patient)
    db.session.commit()


    return jsonify({'message': 'Account created successfully. Please login to continue'}), 201



@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User account not found in the system'}), 404


    profile = None
    if user.role == 'patient':
        profile = Patient.query.filter_by(user_id=user.id).first()
    elif user.role == 'doctor':
        profile = Doctor.query.filter_by(user_id=user.id).first()


    return jsonify({
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        },
        'profile': profile.to_dict() if profile else None
    }), 200
