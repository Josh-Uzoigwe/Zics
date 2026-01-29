import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'salon.settings')
django.setup()

from django.contrib.auth import get_user_model
from bookings.models import Staff
from services.models import Service

def update_content():
    User = get_user_model()
    
    print("--- Updating Users ---")
    
    # 1. Update Customer (John Doe -> Chinedu Okafor)
    try:
        customer = User.objects.get(username='john')
        customer.first_name = 'Chinedu'
        customer.last_name = 'Okafor'
        customer.save()
        print("Updated customer: John Doe -> Chinedu Okafor")
    except User.DoesNotExist:
        print("Customer 'john' not found.")

    # 2. Update Staff (Sarah Johnson -> Amara Nwosu)
    try:
        staff_user = User.objects.get(username='staff1')
        staff_user.first_name = 'Amara'
        staff_user.last_name = 'Nwosu'
        staff_user.save()
        print("Updated staff: Sarah Johnson -> Amara Nwosu")
    except User.DoesNotExist:
        print("Staff 'staff1' not found.")

    print("\n--- Updating Services ---")
    
    # 3. Update Services to realistic Naira prices
    # Standard pricing: Massage ~20k-50k, Facial ~15k-40k, Manipedi ~5k-15k
    services_data = [
        {"name": "Deep Tissue Massage", "price": 45000},
        {"name": "Signature Massage", "price": 50000},
        {"name": "Facial Treatment", "price": 35000},
        {"name": "Anti-Aging Facial", "price": 45000},
        {"name": "Haircut & Style", "price": 15000},
        {"name": "Hair Coloring", "price": 25000},
        {"name": "Manicure", "price": 8000},
        {"name": "Pedicure", "price": 12000},
        {"name": "Aromatherapy Session", "price": 30000},
        {"name": "Body Scrub", "price": 25000},
    ]

    for data in services_data:
        service, created = Service.objects.get_or_create(name=data['name'])
        service.price = data['price']
        service.save()
        print(f"Updated service: {service.name} -> ₦{service.price}")

if __name__ == '__main__':
    update_content()
