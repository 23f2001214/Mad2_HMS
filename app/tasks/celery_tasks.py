from celery import shared_task
from app.models import db, Patient, Doctor, Appointment, Treatment, User
from app.utils import format_report
from app.mail import send_email
import datetime
import csv
import os
import requests
import json
import calendar

@shared_task(ignore_results=False, name="export_patient_treatments_csv")
def export_patient_treatments_csv(patient_id):
    patient = Patient.query.get(patient_id)
    if not patient:
        return {'error': 'Patient profile not found'}
        
    appointments = Appointment.query.filter_by(patient_id=patient_id, status='Completed').order_by(Appointment.appointment_date.desc()).all()
    
    # Matching the formatting style of the reference project
    csv_file_name = f"patient_{patient_id}_treatments_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    exports_dir = os.path.join(base_dir, 'exports')
    os.makedirs(exports_dir, exist_ok=True)
    filepath = os.path.join(exports_dir, csv_file_name)

    with open(filepath, 'w', newline="", encoding='utf-8') as csvfile:
        sr_no = 1
        trans_csv = csv.writer(csvfile, delimiter=',')
        trans_csv.writerow(['Sr No.', 'Patient Name', 'Doctor Name', 'Appointment Date', 'Appointment Time', 'Diagnosis', 'Prescription', 'Notes', 'Next Visit Date'])
        
        for apt in appointments:
            treatment = Treatment.query.filter_by(appointment_id=apt.id).first()
            doctor = Doctor.query.get(apt.doctor_id)
            
            this_trans = [
                sr_no,
                patient.full_name,
                doctor.full_name if doctor else 'N/A',
                str(apt.appointment_date),
                str(apt.appointment_time),
                treatment.diagnosis if treatment else 'N/A',
                treatment.prescription if treatment else 'N/A',
                treatment.notes if treatment else 'N/A',
                str(treatment.next_visit_date) if treatment and treatment.next_visit_date else 'N/A'
            ]
            trans_csv.writerow(this_trans)
            sr_no += 1

    return {'filename': csv_file_name, 'status': 'completed'}

@shared_task(ignore_results=False, name="monthly_report")
def monthly_report():
    doctors = Doctor.query.all()
    
    for doctor in doctors:
        user = User.query.get(doctor.user_id)
        doctor_data = {
            'username': user.username,
            'email': user.email,
            'full_name': doctor.full_name,
            'appointments': []
        }
        today = datetime.datetime.now().date()
        first_day_of_month = today.replace(day=1)
        
        last_day = calendar.monthrange(today.year, today.month)[1]
        last_day_of_month = today.replace(day=last_day)
        
        appointments = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date >= first_day_of_month,
            Appointment.appointment_date <= last_day_of_month,
            Appointment.status == 'Completed'
        ).all()
        
        for apt in appointments:
            treatment = Treatment.query.filter_by(appointment_id=apt.id).first()
            patient = Patient.query.get(apt.patient_id)
            
            this_apt = {
                "id": apt.id,
                "date": str(apt.appointment_date),
                "patient_name": patient.full_name,
                "diagnosis": treatment.diagnosis if treatment else 'N/A',
                "prescription": treatment.prescription if treatment else 'N/A'
            }
            doctor_data['appointments'].append(this_apt)
            
        message = format_report('templates/mail_details.html', {"doctor_data": doctor_data})
        send_email(user.email, subject="Monthly Activity Report - Hospital System", message=message)        
    return "Monthly reports sent"

@shared_task(ignore_results=False, name="daily_reminders")
def daily_reminders():
    today = datetime.datetime.now().date()
    appointments = Appointment.query.filter_by(appointment_date=today, status='Booked').all()
    
    for apt in appointments:
        patient = Patient.query.get(apt.patient_id)
        doctor = Doctor.query.get(apt.doctor_id)
        
        text = f"Hi {patient.full_name}, reminder: You have an appointment today with Dr. {doctor.full_name} at {apt.appointment_time}."
        
        response = requests.post(
            "https://chat.googleapis.com/v1/spaces/AAQAGDiC0cs/messages?key=AIzaSyDdI0hCZtE6vySjMm-WEfRq3CPzqKqqsHI&token=BQ3P2N46b9-xWWbTB-1JmGvb0D8t4spupu7vPaX2BRg", 
            json={"text": text}
        )
        print(f"Webhook Status: {response.status_code}")
        
    return "Daily reminders sent via Google Chat"