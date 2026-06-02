from django.core.mail import send_mail
from django.conf import settings


def send_booking_request_to_doctor(appointment):
    """Notifie le médecin d'une nouvelle demande de RDV en attente."""
    subject = f"Nouvelle demande de rendez-vous — {appointment.date.strftime('%d/%m/%Y')}"
    message = f"""
Bonjour Dr. {appointment.doctor.get_full_name()},

Vous avez reçu une nouvelle demande de rendez-vous.

Détails :
  Patient     : {appointment.patient.get_full_name()}
  Date        : {appointment.date.strftime('%d/%m/%Y')}
  Heure       : {appointment.start_time.strftime('%H:%M')}
  Motif       : {appointment.reason or 'Non précisé'}

Connectez-vous à MediRDV pour accepter ou refuser cette demande.

Cordialement,
L'équipe MediRDV
    """.strip()
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [appointment.doctor.email], fail_silently=True)


def send_appointment_confirmed_to_patient(appointment):
    """Notifie le patient que le médecin a accepté son RDV."""
    subject = f"Rendez-vous confirmé — {appointment.date.strftime('%d/%m/%Y')}"
    message = f"""
Bonjour {appointment.patient.get_full_name()},

Votre rendez-vous a été accepté par Dr. {appointment.doctor.get_full_name()}.

Détails :
  Médecin     : Dr. {appointment.doctor.get_full_name()}
  Date        : {appointment.date.strftime('%d/%m/%Y')}
  Heure       : {appointment.start_time.strftime('%H:%M')}
  Motif       : {appointment.reason or 'Non précisé'}

Merci de vous présenter 10 minutes avant l'heure de votre rendez-vous.

Cordialement,
L'équipe MediRDV
    """.strip()
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [appointment.patient.email], fail_silently=True)


def send_cancellation_to_patient(appointment):
    """Notifie le patient que le médecin a annulé son RDV."""
    subject = f"Rendez-vous annulé — {appointment.date.strftime('%d/%m/%Y')}"
    message = f"""
Bonjour {appointment.patient.get_full_name()},

Votre rendez-vous avec Dr. {appointment.doctor.get_full_name()} a été annulé.

Détails :
  Date        : {appointment.date.strftime('%d/%m/%Y')}
  Heure       : {appointment.start_time.strftime('%H:%M')}
  Motif d'annulation : {appointment.cancellation_reason or 'Non précisé'}

Nous vous invitons à prendre un nouveau rendez-vous sur MediRDV.

Cordialement,
L'équipe MediRDV
    """.strip()
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [appointment.patient.email], fail_silently=True)


def send_cancellation_to_doctor(appointment):
    """Notifie le médecin que le patient a annulé son RDV."""
    subject = f"Annulation de rendez-vous — {appointment.date.strftime('%d/%m/%Y')}"
    message = f"""
Bonjour Dr. {appointment.doctor.get_full_name()},

Le patient {appointment.patient.get_full_name()} a annulé son rendez-vous.

Détails :
  Date        : {appointment.date.strftime('%d/%m/%Y')}
  Heure       : {appointment.start_time.strftime('%H:%M')}
  Motif d'annulation : {appointment.cancellation_reason or 'Non précisé'}

Cordialement,
L'équipe MediRDV
    """.strip()
    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [appointment.doctor.email], fail_silently=True)
