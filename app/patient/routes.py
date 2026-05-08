from flask import Blueprint, request, jsonify, send_file, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, Patient, Doctor, Appointment, Treatment, Department, DoctorAvailability, User
from datetime import datetime, timedelta
from celery.result import AsyncResult
import os

patient_bp = Blueprint('patient', __name__)

def patient_required():
    """Check if current user is patient"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role != 'patient':
        return None
    return user

@patient_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'You need patient credentials to access this page'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Unable to find your patient profile'}), 404
        
        today = datetime.now().date()
        upcoming_appointments = Appointment.query.join(Doctor).filter(
            Appointment.patient_id == patient.id,
            Appointment.appointment_date >= today,
            Appointment.status == 'Booked'
        ).all()
        
        departments = Department.query.all()
        dept_list = []
        for dept in departments:
            dept_dict = dept.to_dict()
            dept_dict['doctors_count'] = Doctor.query.filter_by(department_id=dept.id).count()
            dept_list.append(dept_dict)
        
        return jsonify({
            'patient_info': patient.to_dict(),
            'upcoming_appointments': [apt.to_dict() for apt in upcoming_appointments],
            'departments': dept_list
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/doctors', methods=['GET'])
@jwt_required()
def search_doctors():
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient authentication required to search doctors'}), 403
        
        specialization = request.args.get('specialization', '')
        department_id = request.args.get('department_id', '')
        
        query = Doctor.query.join(Department)
        
        if specialization:
            query = query.filter(Doctor.specialization.ilike(f'%{specialization}%'))
        
        if department_id:
            query = query.filter(Doctor.department_id == department_id)
        
        doctors = query.all()
        
        return jsonify({
            'doctors': [doctor.to_dict() for doctor in doctors]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/doctors/<int:doctor_id>/availability', methods=['GET'])
@jwt_required()
def get_doctor_availability(doctor_id):
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient login required to check doctor availability'}), 403
        
        doctor = Doctor.query.get(doctor_id)
        if not doctor:
            return jsonify({'error': 'The requested doctor could not be found'}), 404
        
        today = datetime.now().date()
        end_date = today + timedelta(days=7)
        
        availability = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor_id,
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= end_date,
            DoctorAvailability.is_available == True
        ).all()
        
        return jsonify({
            'availability': [av.to_dict() for av in availability]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/appointments', methods=['GET'])
@jwt_required()
def get_appointments():
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Only patients can view appointments'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Your patient profile is not available'}), 404
        
        appointments = Appointment.query.filter_by(patient_id=patient.id).order_by(
            Appointment.appointment_date.desc()
        ).all()
        
        return jsonify({
            'appointments': [apt.to_dict() for apt in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/appointments', methods=['POST'])
@jwt_required()
def book_appointment():
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient privileges required to book appointments'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Cannot find patient profile to book appointment'}), 404
        
        data = request.get_json()
        
        required_fields = ['doctor_id', 'appointment_date', 'appointment_time']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Parse date
        try:
            appointment_date = datetime.strptime(data['appointment_date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Date format not valid. Please use YYYY-MM-DD'}), 400
        
        # Parse time
        try:
            appointment_time = datetime.strptime(data['appointment_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Time format is incorrect. Use HH:MM format'}), 400
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=data['doctor_id'],
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=data.get('reason'),
            status='Booked'
        )
        
        db.session.add(appointment)
        db.session.commit()
        
        return jsonify({
            'message': 'Your appointment has been scheduled successfully',
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/appointments/<int:appointment_id>', methods=['PUT'])
@jwt_required()
def reschedule_appointment(appointment_id):
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient access needed to reschedule appointments'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment or appointment.patient_id != patient.id:
            return jsonify({'error': 'This appointment does not exist or does not belong to you'}), 404
        
        if appointment.status != 'Booked':
            return jsonify({'error': 'Only booked appointments can be rescheduled'}), 400
        
        data = request.get_json()
        
        if 'appointment_date' in data:
            try:
                appointment.appointment_date = datetime.strptime(
                    data['appointment_date'], '%Y-%m-%d'
                ).date()
            except ValueError:
                return jsonify({'error': 'Date format provided is not correct'}), 400
        
        if 'appointment_time' in data:
            try:
                appointment.appointment_time = datetime.strptime(
                    data['appointment_time'], '%H:%M'
                ).time()
            except ValueError:
                return jsonify({'error': 'Time format provided is invalid'}), 400
        
        appointment.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Appointment has been rescheduled to new date and time',
            'appointment': appointment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/appointments/<int:appointment_id>', methods=['DELETE'])
@jwt_required()
def cancel_appointment(appointment_id):
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'You must be logged in as patient to cancel appointments'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        appointment = Appointment.query.get(appointment_id)
        
        if not appointment or appointment.patient_id != patient.id:
            return jsonify({'error': 'Appointment not found or unauthorized access'}), 404
        
        if appointment.status != 'Booked':
            return jsonify({'error': 'This appointment cannot be cancelled at this time'}), 400
        
        appointment.status = 'Cancelled'
        appointment.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Your appointment has been cancelled successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/history', methods=['GET'])
@jwt_required()
def get_medical_history():
    """Get patient's medical history"""
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient authorization required to view medical history'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Patient profile could not be located'}), 404
        
        appointments = Appointment.query.filter_by(
            patient_id=patient.id,
            status='Completed'
        ).order_by(Appointment.appointment_date.desc()).all()
        
        history = []
        for apt in appointments:
            treatment = Treatment.query.filter_by(appointment_id=apt.id).first()
            history.append({
                'appointment': apt.to_dict(),
                'treatment': treatment.to_dict() if treatment else None
            })
        
        return jsonify({
            'history': history
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/treatments', methods=['GET'])
@jwt_required()
def get_treatment_history():
    """Get patient's treatment history (same as history)"""
    return get_medical_history()

@patient_bp.route('/export/treatments', methods=['POST'])
@jwt_required()
def export_treatments_csv():
    """Export patient treatments as CSV"""
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient login required to export medical records'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Cannot export records without patient profile'}), 404
        
        # Pull Celery from the current Flask app context
        celery = current_app.extensions['celery']
        
        # Send task using the EXACT name we defined in celery_task.py
        task = celery.send_task(
            'export_patient_treatments_csv',
            args=[patient.id]
        )
        
        return jsonify({
            'status': 'processing',
            'message': 'CSV export started',
            'task_id': task.id
        }), 202
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/treatments/export', methods=['POST'])
@jwt_required()
def export_treatments():
    """Export patient treatments as CSV (alias)"""
    return export_treatments_csv()

@patient_bp.route('/export/status/<task_id>', methods=['GET'])
@jwt_required()
def check_export_status(task_id):
    """Check CSV export task status"""
    try:
        # Pull Celery from the current Flask app context
        celery = current_app.extensions['celery']
        task = AsyncResult(task_id, app=celery)
        
        if task.state == 'PENDING':
            response = {
                'status': 'processing',
                'message': 'Your export is being processed...'
            }
        elif task.state == 'SUCCESS':
            result = task.result
            filename = result.get('filename', '')
            response = {
                'status': 'completed',
                'message': 'Your CSV file is ready!',
                'filename': filename,
                'download_url': f'/api/patient/download/{filename}'
            }
        elif task.state == 'FAILURE':
            response = {
                'status': 'error',
                'message': 'Export failed. Please try again.'
            }
        else:
            response = {
                'status': 'processing',
                'message': f'Processing... ({task.state})'
            }
        
        return jsonify(response), 200
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 200

@patient_bp.route('/download/<filename>', methods=['GET'])
def download_csv(filename):
    """Download exported CSV file"""
    try:
        import re
        import os
        
        if not re.match(r'^patient_\d+_treatments_\d{8}_\d{6}\.csv$', filename):
            return jsonify({'error': 'Filename format is not valid'}), 403
        
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        filepath = os.path.join(base_dir, 'exports', filename)
        
        if not os.path.exists(filepath):
            filepath = os.path.join(base_dir, 'patient_reports', filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'The requested file could not be found'}), 404
        
        return send_file(
            filepath,
            as_attachment=True,
            download_name=filename,
            mimetype='text/csv'
        )
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Get patient profile"""
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient authentication needed to view profile'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Your profile information is not available'}), 404
        
        return jsonify({
            'profile': patient.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    try:
        user = patient_required()
        if not user:
            return jsonify({'error': 'Patient access required to update profile'}), 403
        
        patient = Patient.query.filter_by(user_id=user.id).first()
        if not patient:
            return jsonify({'error': 'Profile not found for update'}), 404
        
        data = request.get_json()
        
        if 'full_name' in data:
            patient.full_name = data['full_name']
        if 'contact_number' in data:
            patient.contact_number = data['contact_number']
        
        if 'date_of_birth' in data:
            dob_str = data['date_of_birth']
            if dob_str and dob_str.strip():
                try:
                    patient.date_of_birth = datetime.strptime(dob_str, '%Y-%m-%d').date()
                except ValueError:
                    return jsonify({'error': 'Birth date format is incorrect. Use YYYY-MM-DD'}), 400
            else:
                patient.date_of_birth = None
        
        if 'gender' in data:
            patient.gender = data['gender'] or None
        if 'address' in data:
            patient.address = data['address'] or None
        if 'blood_group' in data:
            patient.blood_group = data['blood_group'] or None
        
        patient.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Your profile has been updated successfully',
            'profile': patient.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@patient_bp.route('/departments', methods=['GET'])
@jwt_required()
def get_departments():
    """Get all departments"""
    try:
        departments = Department.query.all()
        return jsonify({
            'departments': [dept.to_dict() for dept in departments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500