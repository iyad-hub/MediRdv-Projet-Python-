from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('patient', 'Patient'),
        ('doctor', 'Médecin'),
    ]
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='patient')
    phone = models.CharField(max_length=20, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    @property
    def is_doctor(self):
        return self.role == 'doctor'

    @property
    def is_patient(self):
        return self.role == 'patient'

    @property
    def is_admin(self):
        return self.is_staff

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"


class DoctorProfile(models.Model):
    SPECIALTY_CHOICES = [
        ('generaliste', 'Médecin Généraliste'),
        ('cardiologue', 'Cardiologue'),
        ('dermatologue', 'Dermatologue'),
        ('pediatre', 'Pédiatre'),
        ('gynecologue', 'Gynécologue'),
        ('neurologue', 'Neurologue'),
        ('ophtalmologue', 'Ophtalmologue'),
        ('dentiste', 'Dentiste'),
        ('autre', 'Autre'),
    ]
    doctor = models.OneToOneField(
        CustomUser, on_delete=models.CASCADE, related_name='doctor_profile'
    )
    specialty = models.CharField(max_length=50, choices=SPECIALTY_CHOICES, default='generaliste')
    bio = models.TextField(blank=True)
    consultation_duration = models.PositiveIntegerField(default=30, help_text="Durée en minutes")
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Dr. {self.doctor.get_full_name()} - {self.get_specialty_display()}"
