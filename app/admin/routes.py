from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Doctor, Patient, Department, Appointment, DoctorAvailability
from app import cache
from datetime import datetime, timedelta


admin_bp = Blueprint('admin', __name__)


def admin_required():
    """Check if current user is admin"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role != 'admin':
        return None
    return user


@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
@cache.cached(timeout=60, key_prefix='admin_dashboard')
def get_dashboard():
    """Get admin dashboard statistics"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        total_doctors = Doctor.query.count()
        total_patients = Patient.query.count()
        total_appointments = Appointment.query.count()
        
        today = datetime.now().date()
        upcoming_appointments = Appointment.query.filter(
            Appointment.appointment_date >= today,
            Appointment.status == 'Booked'
        ).count()
        
        return jsonify({
            'total_doctors': total_doctors,
            'total_patients': total_patients,
            'total_appointments': total_appointments,
            'upcoming_appointments': upcoming_appointments
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors', methods=['GET'])
@jwt_required()
@cache.cached(timeout=120, key_prefix='admin_doctors')
def get_doctors():
    """Get all doctors"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        doctors = Doctor.query.join(User).filter(User.is_active == True).all()
        
        return jsonify({
            'doctors': [doctor.to_dict() for doctor in doctors]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors', methods=['POST'])
@jwt_required()
def add_doctor():
    """Add a new doctor"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        data = request.get_json()
        
        required_fields = ['username', 'email', 'password', 'full_name', 'contact_number', 
                          'department_id', 'specialization']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        new_user = User(
            username=data['username'],
            email=data['email'],
            role='doctor'
        )
        new_user.set_password(data['password'])
        db.session.add(new_user)
        db.session.flush()
        
        new_doctor = Doctor(
            user_id=new_user.id,
            full_name=data['full_name'],
            contact_number=data['contact_number'],
            department_id=data['department_id'],
            specialization=data['specialization'],
            qualification=data.get('qualification'),
            experience_years=data.get('experience_years', 0)
        )
        db.session.add(new_doctor)
        db.session.commit()
        
        cache.delete('admin_doctors')
        cache.delete('admin_dashboard')
        
        return jsonify({
            'message': 'Doctor added successfully',
            'doctor': new_doctor.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors/<int:doctor_id>', methods=['PUT'])
@jwt_required()
def update_doctor(doctor_id):
    """Update doctor information"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        data = request.get_json()
        
        if 'full_name' in data:
            doctor.full_name = data['full_name']
        if 'contact_number' in data:
            doctor.contact_number = data['contact_number']
        if 'department_id' in data:
            doctor.department_id = data['department_id']
        if 'specialization' in data:
            doctor.specialization = data['specialization']
        if 'qualification' in data:
            doctor.qualification = data['qualification']
        if 'experience_years' in data:
            doctor.experience_years = data['experience_years']
        
        doctor.updated_at = datetime.utcnow()
        db.session.commit()
        
        cache.delete('admin_doctors')
        cache.delete('admin_dashboard')
        
        return jsonify({
            'message': 'Doctor updated successfully',
            'doctor': doctor.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/doctors/<int:doctor_id>', methods=['DELETE'])
@jwt_required()
def delete_doctor(doctor_id):
    """Delete/Deactivate a doctor"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return jsonify({'error': 'Doctor not found'}), 404
        
        doctor_user = User.query.get(doctor.user_id)
        doctor_user.is_active = False
        db.session.commit()
        
        cache.delete('admin_doctors')
        cache.delete('admin_dashboard')
        
        return jsonify({
            'message': 'Doctor deactivated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/patients', methods=['GET'])
@jwt_required()
@cache.cached(timeout=120, key_prefix='admin_patients')
def get_patients():
    """Get all patients"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        patients = Patient.query.join(User).filter(User.is_active == True).all()
        
        return jsonify({
            'patients': [patient.to_dict() for patient in patients]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/patients/<int:patient_id>', methods=['DELETE'])
@jwt_required()
def delete_patient(patient_id):
    """Delete/Deactivate a patient"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient not found'}), 404
        
        patient_user = User.query.get(patient.user_id)
        patient_user.is_active = False
        db.session.commit()
        
        cache.delete('admin_patients')
        cache.delete('admin_dashboard')
        
        return jsonify({
            'message': 'Patient deactivated successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/appointments', methods=['GET'])
@jwt_required()
@cache.cached(timeout=30, key_prefix='admin_appointments')
def get_appointments():
    """Get all appointments"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        appointments = Appointment.query.order_by(Appointment.appointment_date.desc()).all()
        
        return jsonify({
            'appointments': [apt.to_dict() for apt in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/search/patients', methods=['GET'])
@jwt_required()
def search_patients():
    """Search patients by name, contact, or blood group"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        query = request.args.get('q', '').strip()
        
        if not query:
            patients = Patient.query.join(User).filter(User.is_active == True).all()
        else:
            patients = Patient.query.join(User).filter(
                User.is_active == True,
                (Patient.full_name.ilike(f'%{query}%')) | 
                (Patient.contact_number.ilike(f'%{query}%')) |
                (Patient.blood_group.ilike(f'%{query}%')) |
                (Patient.address.ilike(f'%{query}%'))
            ).all()
        
        return jsonify({
            'patients': [patient.to_dict() for patient in patients]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/search/doctors', methods=['GET'])
@jwt_required()
def search_doctors():
    """Search doctors by name, specialization, or department"""
    try:
        user = admin_required()
        if not user:
            return jsonify({'error': 'Admin access required'}), 403
        
        query = request.args.get('q', '').strip()
        
        if not query:
            doctors = Doctor.query.join(User).filter(User.is_active == True).all()
        else:
            doctors = Doctor.query.join(User).join(Department).filter(
                User.is_active == True,
                (Doctor.full_name.ilike(f'%{query}%')) | 
                (Doctor.specialization.ilike(f'%{query}%')) |
                (Department.name.ilike(f'%{query}%')) |
                (Doctor.qualification.ilike(f'%{query}%'))
            ).all()
        
        return jsonify({
            'doctors': [doctor.to_dict() for doctor in doctors]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@admin_bp.route('/departments', methods=['GET'])
@jwt_required()
@cache.cached(timeout=300, key_prefix='departments')
def get_departments():
    """Get all departments"""
    try:
        departments = Department.query.all()
        return jsonify({
            'departments': [dept.to_dict() for dept in departments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


