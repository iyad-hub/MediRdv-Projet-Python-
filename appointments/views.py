from datetime import datetime, date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.contrib import messages
from django.utils import timezone
from accounts.models import CustomUser, DoctorProfile
from .models import DoctorAvailability, Appointment
from .forms import AvailabilityForm, AppointmentBookingForm, CancelAppointmentForm, DoctorNotesForm
from .utils import get_available_slots
from .emails import (
    send_booking_request_to_doctor,
    send_appointment_confirmed_to_patient,
    send_cancellation_to_patient,
    send_cancellation_to_doctor,
)


# ─── Patient views ────────────────────────────────────────────────────────────

@never_cache
@login_required
def patient_dashboard(request):
    upcoming = Appointment.objects.filter(
        patient=request.user,
        date__gte=timezone.now().date(),
        status__in=['pending', 'confirmed']
    ).select_related('doctor', 'doctor__doctor_profile').order_by('date', 'start_time')[:5]

    past = Appointment.objects.filter(
        patient=request.user,
        date__lt=timezone.now().date()
    ).select_related('doctor').order_by('-date')[:5]

    return render(request, 'appointments/patient_dashboard.html', {
        'upcoming': upcoming,
        'past': past,
    })


@login_required
def doctor_list(request):
    doctors = CustomUser.objects.filter(role='doctor').select_related('doctor_profile')
    specialty = request.GET.get('specialty', '')
    if specialty:
        doctors = doctors.filter(doctor_profile__specialty=specialty)
    specialties = DoctorProfile.SPECIALTY_CHOICES
    return render(request, 'appointments/doctor_list.html', {
        'doctors': doctors,
        'specialties': specialties,
        'selected_specialty': specialty,
    })


@login_required
def book_appointment(request, doctor_id):
    if request.user.is_doctor:
        return redirect('doctor_dashboard')
    doctor = get_object_or_404(CustomUser, id=doctor_id, role='doctor')
    form = AppointmentBookingForm(doctor=doctor)
    slots = []
    selected_date = None

    if request.method == 'GET' and request.GET.get('date'):
        try:
            selected_date = datetime.strptime(request.GET['date'], '%Y-%m-%d').date()
            if selected_date < date.today():
                messages.warning(request, "Veuillez choisir une date future.")
            else:
                slots = get_available_slots(doctor, selected_date)
                form = AppointmentBookingForm(doctor=doctor, initial={'date': selected_date})
                form.set_available_slots(slots)
        except ValueError:
            pass

    if request.method == 'POST':
        form = AppointmentBookingForm(request.POST, doctor=doctor)
        try:
            post_date = datetime.strptime(request.POST.get('date', ''), '%Y-%m-%d').date()
            slots = get_available_slots(doctor, post_date)
            form.set_available_slots(slots)
        except ValueError:
            pass

        if form.is_valid():
            appt_date = form.cleaned_data['date']
            start_str = form.cleaned_data['start_time']
            start_time = datetime.strptime(start_str, '%H:%M').time()

            duration = getattr(getattr(doctor, 'doctor_profile', None), 'consultation_duration', 30)
            end_time = (datetime.combine(appt_date, start_time) + timedelta(minutes=duration)).time()

            if Appointment.objects.filter(
                doctor=doctor, date=appt_date,
                start_time=start_time, status__in=['confirmed', 'pending']
            ).exists():
                messages.error(request, "Ce créneau vient d'être réservé. Veuillez en choisir un autre.")
            else:
                appt = Appointment.objects.create(
                    patient=request.user,
                    doctor=doctor,
                    date=appt_date,
                    start_time=start_time,
                    end_time=end_time,
                    reason=form.cleaned_data.get('reason', ''),
                    status='pending',
                )
                send_booking_request_to_doctor(appt)
                messages.success(request, "Demande envoyée ! Vous recevrez un email dès que le médecin aura accepté.")
                return redirect('patient_dashboard')

    return render(request, 'appointments/book_appointment.html', {
        'doctor': doctor,
        'form': form,
        'slots': slots,
        'selected_date': selected_date,
    })


@login_required
def cancel_appointment_patient(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, patient=request.user)
    if request.method == 'POST':
        form = CancelAppointmentForm(request.POST)
        if form.is_valid():
            appt.cancel(form.cleaned_data.get('reason', ''))
            send_cancellation_to_doctor(appt)
            messages.success(request, "Rendez-vous annulé. Le médecin a été notifié.")
            return redirect('patient_dashboard')
    else:
        form = CancelAppointmentForm()
    return render(request, 'appointments/cancel_appointment.html', {'appointment': appt, 'form': form})


# ─── Doctor views ─────────────────────────────────────────────────────────────

@never_cache
@login_required
def doctor_dashboard(request):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
    today = timezone.now().date()
    today_appts = Appointment.objects.filter(
        doctor=request.user, date=today, status='confirmed'
    ).select_related('patient').order_by('start_time')

    upcoming = Appointment.objects.filter(
        doctor=request.user, date__gt=today, status='confirmed'
    ).select_related('patient').order_by('date', 'start_time')[:10]

    pending = Appointment.objects.filter(
        doctor=request.user, status='pending'
    ).select_related('patient').order_by('date', 'start_time')

    availabilities = DoctorAvailability.objects.filter(doctor=request.user)

    return render(request, 'appointments/doctor_dashboard.html', {
        'today_appts': today_appts,
        'upcoming': upcoming,
        'pending': pending,
        'availabilities': availabilities,
        'today': today,
    })


@login_required
def manage_availability(request):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
    availabilities = DoctorAvailability.objects.filter(doctor=request.user)
    if request.method == 'POST':
        form = AvailabilityForm(request.POST)
        if form.is_valid():
            avail = form.save(commit=False)
            avail.doctor = request.user
            avail.save()
            messages.success(request, "Disponibilité ajoutée.")
            return redirect('manage_availability')
    else:
        form = AvailabilityForm()
    return render(request, 'appointments/manage_availability.html', {
        'form': form,
        'availabilities': availabilities,
    })


@login_required
def edit_availability(request, pk):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
    avail = get_object_or_404(DoctorAvailability, pk=pk, doctor=request.user)
    availabilities = DoctorAvailability.objects.filter(doctor=request.user)
    if request.method == 'POST':
        form = AvailabilityForm(request.POST, instance=avail)
        if form.is_valid():
            form.save()
            messages.success(request, "Disponibilité modifiée.")
            return redirect('manage_availability')
    else:
        form = AvailabilityForm(instance=avail)
    return render(request, 'appointments/manage_availability.html', {
        'form': form,
        'availabilities': availabilities,
        'edit_pk': pk,
    })


@login_required
def delete_availability(request, pk):
    avail = get_object_or_404(DoctorAvailability, pk=pk, doctor=request.user)
    avail.delete()
    messages.success(request, "Disponibilité supprimée.")
    return redirect('manage_availability')


@login_required
def doctor_appointments(request):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
    status_filter = request.GET.get('status', 'confirmed')
    appts = Appointment.objects.filter(
        doctor=request.user
    ).select_related('patient').order_by('-date', '-start_time')
    if status_filter and status_filter != 'all':
        appts = appts.filter(status=status_filter)
    return render(request, 'appointments/doctor_appointments.html', {
        'appointments': appts,
        'status_filter': status_filter,
    })


@login_required
def update_appointment(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, doctor=request.user)
    if appt.status == 'cancelled':
        messages.error(request, "Ce rendez-vous a été annulé et ne peut plus être modifié.")
        return redirect('doctor_appointments')
    if request.method == 'POST':
        form = DoctorNotesForm(request.POST, instance=appt)
        if form.is_valid():
            form.save()
            messages.success(request, "Rendez-vous mis à jour.")
            return redirect('doctor_appointments')
    else:
        form = DoctorNotesForm(instance=appt)
    return render(request, 'appointments/update_appointment.html', {'form': form, 'appointment': appt})


@login_required
def cancel_appointment_doctor(request, pk):
    appt = get_object_or_404(Appointment, pk=pk, doctor=request.user)
    if appt.status == 'cancelled':
        messages.error(request, "Ce rendez-vous est déjà annulé.")
        return redirect('doctor_appointments')
    if request.method == 'POST':
        form = CancelAppointmentForm(request.POST)
        if form.is_valid():
            appt.cancel(form.cleaned_data.get('reason', ''))
            send_cancellation_to_patient(appt)
            messages.success(request, "Rendez-vous annulé. Le patient a été notifié.")
            return redirect('doctor_appointments')
    else:
        form = CancelAppointmentForm()
    return render(request, 'appointments/cancel_appointment.html', {'appointment': appt, 'form': form})


@login_required
def complete_appointment(request, pk):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
    appt = get_object_or_404(Appointment, pk=pk, doctor=request.user, status='confirmed')
    appt.status = 'completed'
    appt.save()
    messages.success(request, f"Rendez-vous de {appt.patient.get_full_name()} marqué comme terminé.")
    return redirect(request.GET.get('next', 'doctor_appointments'))


@login_required
def confirm_appointment(request, pk):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
    appt = get_object_or_404(Appointment, pk=pk, doctor=request.user, status='pending')
    appt.confirm()
    send_appointment_confirmed_to_patient(appt)
    messages.success(request, f"Rendez-vous de {appt.patient.get_full_name()} confirmé. Le patient a été notifié.")
    return redirect(request.GET.get('next', 'doctor_appointments'))
