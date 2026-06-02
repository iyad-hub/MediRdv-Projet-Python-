from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.contrib import messages
from django.db.models import Q, Count
from .forms import RegisterForm, LoginForm, DoctorProfileForm, UserUpdateForm


def home_view(request):
    return render(request, 'home.html')
from .models import CustomUser, DoctorProfile


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            if user.role == 'doctor':
                DoctorProfile.objects.create(doctor=user)
            login(request, user)
            messages.success(request, f"Bienvenue {user.get_full_name()} ! Votre compte a été créé.")
            return redirect('dashboard')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            email = request.POST.get('username', '')
            inactive = CustomUser.objects.filter(email__iexact=email, is_active=False).exists()
            if inactive:
                messages.error(request, "Votre compte a été désactivé. Contactez l'administrateur.")
            else:
                messages.error(request, "Identifiants incorrects.")
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('home')


@never_cache
@login_required
def dashboard_view(request):
    if request.user.is_staff:
        return redirect('admin_dashboard')
    if request.user.is_doctor:
        return redirect('doctor_dashboard')
    return redirect('patient_dashboard')


def admin_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not request.user.is_staff:
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


@admin_required
def admin_dashboard(request):
    from appointments.models import Appointment
    total_doctors = CustomUser.objects.filter(role='doctor').count()
    total_patients = CustomUser.objects.filter(role='patient').count()
    total_appointments = Appointment.objects.count()
    stats_by_status = {
        'pending':   Appointment.objects.filter(status='pending').count(),
        'confirmed': Appointment.objects.filter(status='confirmed').count(),
        'completed': Appointment.objects.filter(status='completed').count(),
        'cancelled': Appointment.objects.filter(status='cancelled').count(),
    }
    recent_users = CustomUser.objects.order_by('-date_joined')[:6]
    recent_appointments = Appointment.objects.select_related('patient', 'doctor').order_by('-created_at')[:6]
    return render(request, 'admin_panel/dashboard.html', {
        'total_doctors': total_doctors,
        'total_patients': total_patients,
        'total_appointments': total_appointments,
        'stats': stats_by_status,
        'recent_users': recent_users,
        'recent_appointments': recent_appointments,
    })


@admin_required
def admin_users(request):
    users = CustomUser.objects.order_by('-date_joined')
    role_filter = request.GET.get('role', '')
    search = request.GET.get('q', '')
    if role_filter:
        users = users.filter(role=role_filter)
    if search:
        users = users.filter(
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search) |
            Q(email__icontains=search)
        )
    return render(request, 'admin_panel/users.html', {
        'users': users,
        'role_filter': role_filter,
        'search': search,
        'total': users.count(),
    })


@admin_required
def admin_toggle_user(request, pk):
    user = get_object_or_404(CustomUser, pk=pk)
    if user == request.user:
        messages.error(request, "Vous ne pouvez pas désactiver votre propre compte.")
    else:
        user.is_active = not user.is_active
        user.save()
        action = "activé" if user.is_active else "désactivé"
        messages.success(request, f"Compte de {user.get_full_name() or user.email} {action}.")
    return redirect('admin_users')


@admin_required
def admin_appointments(request):
    from appointments.models import Appointment
    appts = Appointment.objects.select_related('patient', 'doctor').order_by('-created_at')
    status_filter = request.GET.get('status', '')
    doctor_filter = request.GET.get('doctor', '')
    search = request.GET.get('q', '')
    if status_filter:
        appts = appts.filter(status=status_filter)
    if doctor_filter:
        appts = appts.filter(doctor_id=doctor_filter)
    if search:
        appts = appts.filter(
            Q(patient__first_name__icontains=search) |
            Q(patient__last_name__icontains=search) |
            Q(doctor__first_name__icontains=search) |
            Q(doctor__last_name__icontains=search)
        )
    doctors = CustomUser.objects.filter(role='doctor').order_by('last_name')
    return render(request, 'admin_panel/appointments.html', {
        'appointments': appts,
        'status_filter': status_filter,
        'doctor_filter': doctor_filter,
        'search': search,
        'doctors': doctors,
        'total': appts.count(),
    })


@login_required
def profile_view(request):
    user_form = UserUpdateForm(instance=request.user)
    doctor_form = None
    if request.user.is_doctor:
        profile, _ = DoctorProfile.objects.get_or_create(doctor=request.user)
        doctor_form = DoctorProfileForm(instance=profile)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        if request.user.is_doctor:
            profile, _ = DoctorProfile.objects.get_or_create(doctor=request.user)
            doctor_form = DoctorProfileForm(request.POST, instance=profile)
            if user_form.is_valid() and doctor_form.is_valid():
                user_form.save()
                doctor_form.save()
                messages.success(request, "Profil mis à jour avec succès.")
                return redirect('profile')
        else:
            if user_form.is_valid():
                user_form.save()
                messages.success(request, "Profil mis à jour avec succès.")
                return redirect('profile')

    return render(request, 'accounts/profile.html', {
        'user_form': user_form,
        'doctor_form': doctor_form,
    })
