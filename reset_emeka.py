import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon.settings')
django.setup()

from django.contrib.auth import get_user_model

def reset_password():
    User = get_user_model()
    try:
        # Try finding by name first to be sure
        user = User.objects.filter(first_name='Emeka', last_name='Okonkwo').first()
        if not user:
            print("Could not find user 'Emeka Okonkwo', checking 'staff2'...")
            user = User.objects.get(username='staff2')
        
        print(f"Resetting password for user: {user.username} ({user.get_full_name()})")
        user.set_password('password123')
        user.save()
        print("SUCCESS: Password reset to 'password123'")
    except Exception as e:
        print(f"ERROR: {str(e)}")

if __name__ == '__main__':
    reset_password()
