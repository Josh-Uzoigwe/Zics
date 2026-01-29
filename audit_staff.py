import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon.settings')
django.setup()

from django.contrib.auth import get_user_model
from bookings.models import Staff

def audit_staff():
    User = get_user_model()
    print("--- DB STAFF---")
    staff_members = Staff.objects.all()
    for s in staff_members:
        print(f"Username: {s.user.username} | Name: {s.user.get_full_name()} | Role: {s.user.role}")
        # Reset password to ensure access
        s.user.set_password('password123')
        s.user.save()
        print(f"   -> Password reset to 'password123'")

if __name__ == '__main__':
    audit_staff()
