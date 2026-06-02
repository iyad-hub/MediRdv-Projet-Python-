from django.contrib import admin
from .models import DoctorAvailability, Appointment


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'get_day_of_week_display', 'start_time', 'end_time', 'is_active']
    list_filter = ['day_of_week', 'is_active', 'doctor']
    search_fields = ['doctor__username', 'doctor__first_name', 'doctor__last_name']
    list_editable = ['is_active']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'date', 'start_time', 'end_time', 'status', 'created_at']
    list_filter = ['status', 'date', 'doctor']
    search_fields = [
        'patient__username', 'patient__first_name', 'patient__last_name',
        'doctor__username', 'doctor__first_name', 'doctor__last_name',
    ]
    ordering = ['-date', '-start_time']
    date_hierarchy = 'date'
    readonly_fields = ['created_at', 'cancelled_at']
    fieldsets = [
        ('Participants', {'fields': ['patient', 'doctor']}),
        ('Horaire', {'fields': ['date', 'start_time', 'end_time']}),
        ('Détails', {'fields': ['reason', 'status', 'notes']}),
        ('Annulation', {'fields': ['cancellation_reason', 'cancelled_at']}),
        ('Métadonnées', {'fields': ['created_at']}),
    ]

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('patient', 'doctor')
