from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, DoctorProfile


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'get_full_name', 'email', 'role', 'phone', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['-date_joined']
    fieldsets = UserAdmin.fieldsets + (
        ('Informations MediRDV', {'fields': ('role', 'phone', 'profile_picture')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations MediRDV', {'fields': ('role', 'phone', 'first_name', 'last_name', 'email')}),
    )


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'specialty', 'consultation_duration', 'address']
    list_filter = ['specialty']
    search_fields = ['doctor__username', 'doctor__first_name', 'doctor__last_name']
