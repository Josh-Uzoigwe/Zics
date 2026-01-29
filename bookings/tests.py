from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from datetime import date, time, timedelta
from bookings.models import Staff, Appointment
from services.models import Service
import json

User = get_user_model()


class AppointmentAPITestCase(TestCase):
    """Test cases for appointment management API endpoints"""
    
    def setUp(self):
        """Set up test data"""
        # Create users
        self.admin = User.objects.create_user(
            username='admin',
            password='admin123',
            role='admin',
            first_name='Admin',
            last_name='User'
        )
        
        self.staff_user = User.objects.create_user(
            username='staff1',
            password='staff123',
            role='staff',
            first_name='Sarah',
            last_name='Johnson'
        )
        
        self.customer = User.objects.create_user(
            username='customer1',
            password='customer123',
            role='customer',
            first_name='John',
            last_name='Doe'
        )
        
        # Create staff profile
        self.staff = Staff.objects.create(
            user=self.staff_user,
            specialty='Deep Tissue Specialist',
            is_available=True
        )
        
        # Create service
        self.service = Service.objects.create(
            name='Deep Tissue Massage',
            description='60-minute therapeutic massage',
            duration=60,
            price=80.00,
            is_active=True
        )
        
        # Create appointments
        tomorrow = date.today() + timedelta(days=1)
        
        self.pending_appointment = Appointment.objects.create(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(10, 0),
            status='pending',
            notes='Test appointment'
        )
        
        self.confirmed_appointment = Appointment.objects.create(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(14, 0),
            status='confirmed'
        )
        
        self.client = Client()
    
    def test_complete_appointment_as_staff(self):
        """Test staff can complete their own appointments"""
        self.client.login(username='staff1', password='staff123')
        
        url = reverse('complete_appointment', args=[self.confirmed_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'completed')
        
        # Verify database update
        self.confirmed_appointment.refresh_from_db()
        self.assertEqual(self.confirmed_appointment.status, 'completed')
    
    def test_complete_appointment_wrong_staff(self):
        """Test staff cannot complete other staff's appointments"""
        # Create another staff member
        other_staff_user = User.objects.create_user(
            username='staff2',
            password='staff123',
            role='staff'
        )
        other_staff = Staff.objects.create(
            user=other_staff_user,
            specialty='Swedish Massage',
            is_available=True
        )
        
        self.client.login(username='staff2', password='staff123')
        
        url = reverse('complete_appointment', args=[self.confirmed_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 403)
        data = json.loads(response.content)
        self.assertIn('error', data)
    
    def test_complete_appointment_as_customer(self):
        """Test customer cannot complete appointments"""
        self.client.login(username='customer1', password='customer123')
        
        url = reverse('complete_appointment', args=[self.confirmed_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 403)
    
    def test_confirm_appointment_as_admin(self):
        """Test admin can confirm pending appointments"""
        self.client.login(username='admin', password='admin123')
        
        url = reverse('confirm_appointment', args=[self.pending_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'confirmed')
        
        # Verify database update
        self.pending_appointment.refresh_from_db()
        self.assertEqual(self.pending_appointment.status, 'confirmed')
    
    def test_confirm_appointment_as_staff(self):
        """Test staff cannot confirm appointments"""
        self.client.login(username='staff1', password='staff123')
        
        url = reverse('confirm_appointment', args=[self.pending_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 403)
    
    def test_cancel_appointment_as_admin(self):
        """Test admin can cancel appointments"""
        self.client.login(username='admin', password='admin123')
        
        url = reverse('cancel_appointment', args=[self.confirmed_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertEqual(data['status'], 'cancelled')
        
        # Verify database update
        self.confirmed_appointment.refresh_from_db()
        self.assertEqual(self.confirmed_appointment.status, 'cancelled')
    
    def test_cancel_own_appointment_as_customer(self):
        """Test customer can cancel their own appointments"""
        self.client.login(username='customer1', password='customer123')
        
        url = reverse('cancel_appointment', args=[self.pending_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
    
    def test_cancel_other_appointment_as_customer(self):
        """Test customer cannot cancel other people's appointments"""
        # Create another customer and their appointment
        other_customer = User.objects.create_user(
            username='customer2',
            password='customer123',
            role='customer'
        )
        
        other_appointment = Appointment.objects.create(
            customer=other_customer,
            staff=self.staff,
            service=self.service,
            date=date.today() + timedelta(days=2),
            time=time(10, 0),
            status='pending'
        )
        
        self.client.login(username='customer1', password='customer123')
        
        url = reverse('cancel_appointment', args=[other_appointment.id])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 403)


class AvailableSlotsTestCase(TestCase):
    """Test cases for available time slots API"""
    
    def setUp(self):
        """Set up test data"""
        self.customer = User.objects.create_user(
            username='customer1',
            password='customer123',
            role='customer'
        )
        
        self.staff_user = User.objects.create_user(
            username='staff1',
            password='staff123',
            role='staff'
        )
        
        self.staff = Staff.objects.create(
            user=self.staff_user,
            specialty='Massage Therapist',
            is_available=True
        )
        
        self.service = Service.objects.create(
            name='60-Min Massage',
            duration=60,
            price=80.00,
            is_active=True
        )
        
        self.client = Client()
        self.client.login(username='customer1', password='customer123')
    
    def test_get_available_slots_no_bookings(self):
        """Test getting available slots when no bookings exist"""
        tomorrow = date.today() + timedelta(days=1)
        
        url = reverse('get_available_slots')
        response = self.client.get(url, {
            'staff_id': self.staff.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'service_id': self.service.id
        })
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        self.assertIn('available_slots', data)
        
        # Should have multiple slots available
        self.assertGreater(len(data['available_slots']), 10)
        
        # First slot should be 9:00 AM
        self.assertIn('09:00', data['available_slots'])
    
    def test_get_available_slots_with_existing_booking(self):
        """Test available slots exclude existing appointments"""
        tomorrow = date.today() + timedelta(days=1)
        
        # Create a booking at 10:00 AM for 60 minutes
        Appointment.objects.create(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(10, 0),
            status='confirmed'
        )
        
        url = reverse('get_available_slots')
        response = self.client.get(url, {
            'staff_id': self.staff.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'service_id': self.service.id
        })
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.content)
        self.assertTrue(data['success'])
        
        # 10:00 and 10:30 should be blocked (appointment ends at 11:00)
        self.assertNotIn('10:00', data['available_slots'])
        self.assertNotIn('10:30', data['available_slots'])
        
        # 9:00 should still be available (before the booking)
        self.assertIn('09:00', data['available_slots'])
        
        # 11:00 should be available (after the booking ends)
        self.assertIn('11:00', data['available_slots'])
    
    def test_get_available_slots_missing_parameters(self):
        """Test API returns error when parameters are missing"""
        url = reverse('get_available_slots')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertIn('error', data)
    
    def test_get_available_slots_invalid_staff(self):
        """Test API handles invalid staff ID gracefully"""
        tomorrow = date.today() + timedelta(days=1)
        
        url = reverse('get_available_slots')
        response = self.client.get(url, {
            'staff_id': 9999,  # Non-existent staff
            'date': tomorrow.strftime('%Y-%m-%d'),
            'service_id': self.service.id
        })
        
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.content)
        self.assertIn('error', data)
    
    def test_available_slots_respects_business_hours(self):
        """Test that slots are only generated within business hours"""
        tomorrow = date.today() + timedelta(days=1)
        
        url = reverse('get_available_slots')
        response = self.client.get(url, {
            'staff_id': self.staff.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'service_id': self.service.id
        })
        
        data = json.loads(response.content)
        slots = data['available_slots']
        
        # Should not have slots before 9:00 AM
        self.assertNotIn('08:00', slots)
        self.assertNotIn('08:30', slots)
        
        # Should not have slots at or after 6:00 PM for 60-min service
        self.assertNotIn('18:00', slots)
        self.assertNotIn('17:30', slots)  # Would end at 6:30 PM
    
    def test_available_slots_accounts_for_service_duration(self):
        """Test that last slot can accommodate full service duration"""
        long_service = Service.objects.create(
            name='120-Min Massage',
            duration=120,  # 2 hours
            price=150.00,
            is_active=True
        )
        
        tomorrow = date.today() + timedelta(days=1)
        
        url = reverse('get_available_slots')
        response = self.client.get(url, {
            'staff_id': self.staff.id,
            'date': tomorrow.strftime('%Y-%m-%d'),
            'service_id': long_service.id
        })
        
        data = json.loads(response.content)
        slots = data['available_slots']
        
        # Last slot should be 4:00 PM (ends at 6:00 PM)
        # 4:30 PM would end at 6:30 PM, which is after business hours
        self.assertIn('16:00', slots)
        self.assertNotIn('16:30', slots)
        self.assertNotIn('17:00', slots)


class DoubleBookingPreventionTestCase(TestCase):
    """Test cases for double-booking prevention"""
    
    def setUp(self):
        """Set up test data"""
        self.customer = User.objects.create_user(
            username='customer1',
            password='customer123',
            role='customer'
        )
        
        self.staff_user = User.objects.create_user(
            username='staff1',
            password='staff123',
            role='staff'
        )
        
        self.staff = Staff.objects.create(
            user=self.staff_user,
            specialty='Therapist',
            is_available=True
        )
        
        self.service = Service.objects.create(
            name='Test Service',
            duration=60,
            price=50.00,
            is_active=True
        )
        
        tomorrow = date.today() + timedelta(days=1)
        
        # Create existing appointment
        self.existing_appointment = Appointment.objects.create(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(10, 0),
            status='confirmed'
        )
    
    def test_prevent_exact_time_double_booking(self):
        """Test that exact same time slot cannot be double-booked"""
        from django.core.exceptions import ValidationError
        
        tomorrow = date.today() + timedelta(days=1)
        
        # Try to create appointment at exact same time
        conflicting_appointment = Appointment(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(10, 0),  # Same as existing
            status='pending'
        )
        
        with self.assertRaises(ValidationError):
            conflicting_appointment.full_clean()
    
    def test_prevent_overlapping_double_booking(self):
        """Test that overlapping appointments are prevented"""
        from django.core.exceptions import ValidationError
        
        tomorrow = date.today() + timedelta(days=1)
        
        # Existing appointment: 10:00 - 11:00
        # Try to book: 10:30 - 11:30 (overlaps)
        conflicting_appointment = Appointment(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(10, 30),
            status='pending'
        )
        
        with self.assertRaises(ValidationError):
            conflicting_appointment.full_clean()
    
    def test_allow_non_overlapping_booking(self):
        """Test that non-overlapping appointments are allowed"""
        tomorrow = date.today() + timedelta(days=1)
        
        # Existing appointment: 10:00 - 11:00
        # New appointment: 11:00 - 12:00 (no overlap, back-to-back)
        new_appointment = Appointment(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(11, 0),
            status='pending'
        )
        
        # Should not raise ValidationError
        try:
            new_appointment.full_clean()
            new_appointment.save()
            self.assertTrue(True)
        except ValidationError:
            self.fail("Non-overlapping appointment should be allowed")
    
    def test_cancelled_appointments_dont_block(self):
        """Test that cancelled appointments don't prevent new bookings"""
        from django.core.exceptions import ValidationError
        
        tomorrow = date.today() + timedelta(days=1)
        
        # Cancel the existing appointment
        self.existing_appointment.status = 'cancelled'
        self.existing_appointment.save()
        
        # Try to book at the same time
        new_appointment = Appointment(
            customer=self.customer,
            staff=self.staff,
            service=self.service,
            date=tomorrow,
            time=time(10, 0),
            status='pending'
        )
        
        # Should not raise ValidationError since existing is cancelled
        try:
            new_appointment.full_clean()
            new_appointment.save()
            self.assertTrue(True)
        except ValidationError:
            self.fail("Booking should be allowed when existing is cancelled")


class PermissionTestCase(TestCase):
    """Test cases for permission checks"""
    
    def setUp(self):
        """Set up test users"""
        self.admin = User.objects.create_user(
            username='admin',
            password='admin123',
            role='admin'
        )
        
        self.staff_user = User.objects.create_user(
            username='staff1',
            password='staff123',
            role='staff'
        )
        
        self.customer = User.objects.create_user(
            username='customer1',
            password='customer123',
            role='customer'
        )
        
        self.client = Client()
    
    def test_unauthenticated_cannot_access_apis(self):
        """Test that unauthenticated users cannot access API endpoints"""
        urls = [
            reverse('complete_appointment', args=[1]),
            reverse('confirm_appointment', args=[1]),
            reverse('cancel_appointment', args=[1]),
            reverse('get_available_slots'),
        ]
        
        for url in urls:
            response = self.client.post(url)
            # Should redirect to login or return 302/403
            self.assertIn(response.status_code, [302, 403])
    
    def test_customer_cannot_access_staff_endpoints(self):
        """Test customers cannot access staff-only endpoints"""
        self.client.login(username='customer1', password='customer123')
        
        url = reverse('complete_appointment', args=[1])
        response = self.client.post(url)
        
        # 404 if appointment doesn't exist, 403 if it exists but user lacks permission
        self.assertIn(response.status_code, [403, 404])
    
    def test_customer_cannot_access_admin_endpoints(self):
        """Test customers cannot access admin-only endpoints"""
        self.client.login(username='customer1', password='customer123')
        
        url = reverse('confirm_appointment', args=[1])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 403)
    
    def test_staff_cannot_access_admin_endpoints(self):
        """Test staff cannot access admin-only endpoints"""
        self.client.login(username='staff1', password='staff123')
        
        url = reverse('confirm_appointment', args=[1])
        response = self.client.post(url)
        
        self.assertEqual(response.status_code, 403)
