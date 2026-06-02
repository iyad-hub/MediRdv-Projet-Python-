from django.urls import path
from . import views

urlpatterns = [
    # Shared
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    # Patient
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('book/<int:doctor_id>/', views.book_appointment, name='book_appointment'),
    path('cancel/patient/<int:pk>/', views.cancel_appointment_patient, name='cancel_appointment_patient'),
    # Doctor
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('doctor/availability/', views.manage_availability, name='manage_availability'),
    path('doctor/availability/edit/<int:pk>/', views.edit_availability, name='edit_availability'),
    path('doctor/availability/delete/<int:pk>/', views.delete_availability, name='delete_availability'),
    path('doctor/appointments/', views.doctor_appointments, name='doctor_appointments'),
    path('doctor/appointments/<int:pk>/update/', views.update_appointment, name='update_appointment'),
    path('doctor/appointments/<int:pk>/complete/', views.complete_appointment, name='complete_appointment'),
    path('doctor/appointments/<int:pk>/confirm/', views.confirm_appointment, name='confirm_appointment'),
    path('doctor/appointments/<int:pk>/cancel/', views.cancel_appointment_doctor, name='cancel_appointment_doctor'),
]
