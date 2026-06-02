from datetime import datetime, timedelta
from .models import DoctorAvailability, Appointment


def get_available_slots(doctor, date):
    """Return list of available time slots for a doctor on a given date."""
    day_of_week = date.weekday()
    availabilities = DoctorAvailability.objects.filter(
        doctor=doctor, day_of_week=day_of_week, is_active=True
    )
    if not availabilities.exists():
        return []

    try:
        duration = doctor.doctor_profile.consultation_duration
    except Exception:
        duration = 30

    booked_times = set(
        Appointment.objects.filter(
            doctor=doctor, date=date, status__in=['confirmed', 'pending']
        ).values_list('start_time', flat=True)
    )

    slots = []
    for availability in availabilities:
        current = datetime.combine(date, availability.start_time)
        end = datetime.combine(date, availability.end_time)
        while current + timedelta(minutes=duration) <= end:
            if current.time() not in booked_times:
                slots.append(current.time())
            current += timedelta(minutes=duration)
    return slots
