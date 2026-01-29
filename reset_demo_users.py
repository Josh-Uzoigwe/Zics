import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon.settings')
django.setup()

from django.contrib.auth import get_user_model
from bookings.models import Staff
from services.models import Service
from datetime import date, time

def reset_users():
    print("Starting user reset...")
    User = get_user_model()
    
    # 1. Admin User
    print("Configuring Admin user...")
    admin, created = User.objects.get_or_create(username='admin')
    admin.set_password('admin123')
    admin.role = 'admin'
    admin.is_staff = True
    admin.is_superuser = True
    admin.save()
    print(f"Admin user 'admin' configured. Password: 'admin123'")

    # 2. Staff User
    print("Configuring Staff user...")
    staff_user, created = User.objects.get_or_create(username='staff1')
    staff_user.set_password('password123')
    staff_user.role = 'staff'
    staff_user.first_name = 'Sarah'
    staff_user.last_name = 'Johnson'
    staff_user.save()
    
    # Ensure Staff profile exists
    staff_profile, created = Staff.objects.get_or_create(user=staff_user)
    staff_profile.specialty = 'Massage Specialist'
    staff_profile.save()
    print(f"Staff user 'staff1' configured. Password: 'password123'")

    # 3. Customer User
    print("Configuring Customer user...")
    customer, created = User.objects.get_or_create(username='john')
    customer.set_password('password123')
    customer.role = 'customer'
    customer.first_name = 'John'
    customer.last_name = 'Doe'
    customer.save()
    print(f"Customer user 'john' configured. Password: 'password123'")
    
    # Create some dummy services if none exist, so booking works immediately
    if Service.objects.count() == 0:
        Service.objects.create(name="Deep Tissue Massage", duration=60, price=80)
        Service.objects.create(name="Facial Treatment", duration=60, price=100)
        print("Created sample services.")

if __name__ == '__main__':
    reset_users()
