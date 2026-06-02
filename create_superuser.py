"""
Run: python create_superuser.py
Creates an admin superuser for MediRDV.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounts.models import CustomUser

if not CustomUser.objects.filter(username='admin').exists():
    user = CustomUser.objects.create_superuser(
        username='admin',
        email='admin@medirdv.ma',
        password='Admin@1234',
        first_name='Admin',
        last_name='MediRDV',
    )
    print(f"Superuser created: {user.username} / Admin@1234")
else:
    print("Superuser 'admin' already exists.")
