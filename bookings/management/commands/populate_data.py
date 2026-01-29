from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from services.models import Service
from bookings.models import Staff
from datetime import date, time

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting data population...')
        
        # Create admin user
        if not User.objects.filter(username='admin').exists():
            admin = User.objects.create_superuser(
                username='admin',
                email='admin@serenityspa.com',
                password='admin123',
                first_name='Admin',
                last_name='User',
                role='admin'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created admin user (username: admin, password: admin123)'))
        
        # Create sample customer
        if not User.objects.filter(username='customer').exists():
            customer = User.objects.create_user(
                username='customer',
                email='customer@example.com',
                password='customer123',
                first_name='John',
                last_name='Doe',
                phone='(555) 123-4567',
                role='customer'
            )
            self.stdout.write(self.style.SUCCESS('✓ Created sample customer (username: customer, password: customer123)'))
        
        # Create staff users
        staff_data = [
            {'username': 'sarah', 'first_name': 'Sarah', 'last_name': 'Johnson', 'specialty': 'Massage Therapy'},
            {'username': 'mike', 'first_name': 'Mike', 'last_name': 'Chen', 'specialty': 'Hair Styling'},
            {'username': 'emma', 'first_name': 'Emma', 'last_name': 'Williams', 'specialty': 'Facial Treatments'},
        ]
        
        for staff_info in staff_data:
            if not User.objects.filter(username=staff_info['username']).exists():
                staff_user = User.objects.create_user(
                    username=staff_info['username'],
                    email=f"{staff_info['username']}@serenityspa.com",
                    password='staff123',
                    first_name=staff_info['first_name'],
                    last_name=staff_info['last_name'],
                    role='staff'
                )
                
                # Create staff profile
                Staff.objects.create(
                    user=staff_user,
                    specialty=staff_info['specialty'],
                    bio=f"Experienced {staff_info['specialty'].lower()} professional with over 5 years of expertise.",
                    is_available=True
                )
                self.stdout.write(self.style.SUCCESS(f"✓ Created staff member: {staff_info['first_name']} {staff_info['last_name']}"))
        
        # Create services
        services_data = [
            {
                'name': 'Signature Massage',
                'description': 'Relax and unwind with our signature full-body massage therapy designed to release tension and promote wellness.',
                'duration': 60,
                'price': 89.00
            },
            {
                'name': 'Deep Tissue Massage',
                'description': 'Intensive massage focusing on deep muscle layers to relieve chronic pain and tension.',
                'duration': 75,
                'price': 110.00
            },
            {
                'name': 'Facial Treatment',
                'description': 'Revitalize your skin with our luxury facial treatments using premium organic products.',
                'duration': 75,
                'price': 120.00
            },
            {
                'name': 'Anti-Aging Facial',
                'description': 'Advanced facial treatment targeting fine lines and wrinkles for youthful, radiant skin.',
                'duration': 90,
                'price': 150.00
            },
            {
                'name': 'Haircut & Style',
                'description': 'Professional haircut and styling by our expert stylists.',
                'duration': 45,
                'price': 65.00
            },
            {
                'name': 'Hair Coloring',
                'description': 'Full hair coloring service with premium products.',
                'duration': 120,
                'price': 145.00
            },
            {
                'name': 'Manicure',
                'description': 'Complete nail care and polish application for beautiful hands.',
                'duration': 30,
                'price': 35.00
            },
            {
                'name': 'Pedicure',
                'description': 'Relaxing foot treatment with nail care and polish.',
                'duration': 45,
                'price': 50.00
            },
            {
                'name': 'Body Scrub',
                'description': 'Exfoliating body treatment to reveal smooth, glowing skin.',
                'duration': 60,
                'price': 95.00
            },
            {
                'name': 'Aromatherapy Session',
                'description': 'Therapeutic massage using essential oils for deep relaxation.',
                'duration': 60,
                'price': 100.00
            },
        ]
        
        created_count = 0
        for service_info in services_data:
            if not Service.objects.filter(name=service_info['name']).exists():
                Service.objects.create(**service_info)
                created_count += 1
        
        self.stdout.write(self.style.SUCCESS(f'✓ Created {created_count} services'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Data population completed successfully!'))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Admin: admin / admin123')
        self.stdout.write('  Customer: customer / customer123')
        self.stdout.write('  Staff: sarah / staff123 (or mike, emma)')
