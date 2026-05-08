from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Doctor, Patient, Appointment, Treatment, DoctorAvailability
from datetime import datetime, timedelta, time


doctor_bp = Blueprint('doctor', __name__)



def doctor_required():
    """Check if current user is doctor"""
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or user.role != 'doctor':
        return None
    doctor = Doctor.query.filter_by(user_id=user.id).first()
    return doctor



@doctor_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """Get doctor dashboard - upcoming appointments and patient count"""
    try:
        doctor = doctor_required()
        if not doctor:
            return jsonify({'error': 'Access denied. Doctor credentials required'}), 403
        
        # Get today's date
        today = datetime.now().date()
        week_later = today + timedelta(days=7)
        
        # Upcoming appointments (next 7 days)
        upcoming_appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date >= today,
            Appointment.appointment_date <= week_later,
            Appointment.status == 'Booked'
        ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
        
        # Total patients assigned
        total_patients = db.session.query(Patient.id).join(Appointment).filter(
            Appointment.doctor_id == doctor.id
        ).distinct().count()
        
        return jsonify({
            'doctor_info': doctor.to_dict(),
            'upcoming_appointments': [apt.to_dict() for apt in upcoming_appointments],
            'total_patients': total_patients
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@doctor_bp.route('/appointments', methods=['GET'])
@jwt_required()
def get_appointments():
    """Get all appointments for doctor"""
    try:
        doctor = doctor_required()
        if not doctor:
            return jsonify({'error': 'You need doctor privileges to access this resource'}), 403
        
        status = request.args.get('status')  # Optional filter by status
        
        query = Appointment.query.filter_by(doctor_id=doctor.id)
        
        if status:
            query = query.filter_by(status=status)
        
        appointments = query.order_by(Appointment.appointment_date.desc()).all()
        
        return jsonify({
            'appointments': [apt.to_dict() for apt in appointments]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@doctor_bp.route('/appointments/<int:appointment_id>/complete', methods=['POST'])
@jwt_required()
def complete_appointment(appointment_id):
    """Complete an appointment with treatment details"""
    try:
        user_id = int(get_jwt_identity())
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        if not doctor:
            return jsonify({'error': 'Doctor profile could not be located'}), 404
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'The requested appointment does not exist'}), 404
        
        if appointment.doctor_id != doctor.id:
            return jsonify({'error': 'You are not authorized to modify this appointment'}), 403
        
        data = request.get_json()
        
        if not data.get('diagnosis'):
            return jsonify({'error': 'Please provide a diagnosis to complete this appointment'}), 400
        
        # Parse next_visit_date if provided
        next_visit_date = None
        if data.get('next_visit_date'):
            try:
                next_visit_date = datetime.strptime(data['next_visit_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Next visit date format is invalid. Use YYYY-MM-DD'}), 400
        
        # Create treatment record
        treatment = Treatment(
            appointment_id=appointment.id,
            diagnosis=data['diagnosis'],
            prescription=data.get('prescription'),
            notes=data.get('notes'),
            next_visit_date=next_visit_date
        )
        
        # IMPORTANT: Mark appointment as Completed
        appointment.status = 'Completed'
        appointment.updated_at = datetime.utcnow()
        
        db.session.add(treatment)
        db.session.commit()
        
        return jsonify({
            'message': 'Treatment details saved and appointment marked as completed',
            'treatment': treatment.to_dict(),
            'appointment': appointment.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500





@doctor_bp.route('/appointments/<int:appointment_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_appointment(appointment_id):
    """Cancel an appointment"""
    try:
        doctor = doctor_required()
        if not doctor:
            return jsonify({'error': 'Doctor authentication is required for this action'}), 403
        
        appointment = Appointment.query.get(appointment_id)
        if not appointment:
            return jsonify({'error': 'Cannot find the specified appointment'}), 404
        
        if appointment.doctor_id != doctor.id:
            return jsonify({'error': 'This appointment does not belong to your schedule'}), 403
        
        appointment.status = 'Cancelled'
        db.session.commit()
        
        return jsonify({
            'message': 'The appointment has been cancelled successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500



@doctor_bp.route('/patients', methods=['GET'])
@jwt_required()
def get_patients():
    """Get all patients assigned to doctor"""
    try:
        doctor = doctor_required()
        if not doctor:
            return jsonify({'error': 'Doctor authorization required to view patients'}), 403
        
        # Get unique patients who have appointments with this doctor
        patients = db.session.query(Patient).join(Appointment).filter(
            Appointment.doctor_id == doctor.id
        ).distinct().all()
        
        return jsonify({
            'patients': [patient.to_dict() for patient in patients]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@doctor_bp.route('/patients/<int:patient_id>/history', methods=['GET'])
@jwt_required()
def get_patient_history(patient_id):
    """Get patient's full treatment history"""
    try:
        doctor = doctor_required()
        if not doctor:
            return jsonify({'error': 'Only doctors can access patient medical history'}), 403
        
        patient = Patient.query.get(patient_id)
        if not patient:
            return jsonify({'error': 'Patient record not found in the system'}), 404
        
        # Get all appointments with treatments
        appointments = Appointment.query.filter_by(
            patient_id=patient_id,
            doctor_id=doctor.id,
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
            'patient': patient.to_dict(),
            'history': history
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@doctor_bp.route('/availability', methods=['GET'])
@jwt_required()
def get_availability():
    """Get doctor's availability"""
    try:
        doctor = doctor_required()
        if not doctor:
            return jsonify({'error': 'Doctor privileges needed to view availability'}), 403
        
        # Get availability for next 7 days
        today = datetime.now().date()
        week_later = today + timedelta(days=7)
        
        availability = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= week_later
        ).order_by(DoctorAvailability.date).all()
        
        return jsonify({
            'availability': [avail.to_dict() for avail in availability]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500




@doctor_bp.route('/availability', methods=['POST'])
@jwt_required()
def set_availability():
    """Set doctor availability for specific dates"""
    try:
        user_id = int(get_jwt_identity())
        doctor = Doctor.query.filter_by(user_id=user_id).first()
        if not doctor:
            return jsonify({'error': 'Unable to locate your doctor profile'}), 404
        
        data = request.get_json()
        
        availability_list = data.get('availability', [])
        
        if not availability_list:
            return jsonify({'error': 'Please provide availability dates'}), 400
        
        created_availabilities = []
        
        for entry in availability_list:
            date_str = entry.get('date')
            start_time_str = entry.get('start_time')
            end_time_str = entry.get('end_time')
            
            if not date_str or not start_time_str or not end_time_str:
                return jsonify({'error': 'Each entry must have date, start_time, and end_time'}), 400
        
            try:
                availability_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                try:
                    availability_date = datetime.strptime(date_str, '%d-%m-%Y').date()
                except ValueError:
                    return jsonify({'error': f'Invalid date format for {date_str}'}), 400
            
            
            try:
                start_time = datetime.strptime(start_time_str, '%H:%M').time()
                end_time = datetime.strptime(end_time_str, '%H:%M').time()
            except ValueError:
                return jsonify({'error': 'Time format is incorrect. Please use HH:MM format'}), 400
            
            if start_time >= end_time:
                return jsonify({'error': f'End time must be after start time for {date_str}'}), 400
            
            DoctorAvailability.query.filter_by(
                doctor_id=doctor.id,
                date=availability_date
            ).delete()
            
            availability = DoctorAvailability(
                doctor_id=doctor.id,
                date=availability_date,
                start_time=start_time,
                end_time=end_time,
                is_available=True
            )
            created_availabilities.append(availability)
        
        db.session.add_all(created_availabilities)
        db.session.commit()
        
        return jsonify({
            'message': f'Availability has been set for {len(created_availabilities)} days',
            'availability': [av.to_dict() for av in created_availabilities]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
