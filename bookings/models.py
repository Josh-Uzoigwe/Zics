from django.db import models
from django.conf import settings
from services.models import Service
from django.core.exceptions import ValidationError
from datetime import datetime, timedelta


class Staff(models.Model):
    """
    Staff model linked to User with role='staff'
    """
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='staff_profile'
    )
    specialty = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='staff/', blank=True, null=True)
    bio = models.TextField(blank=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Staff'
        ordering = ['user__first_name']
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.specialty}"


class Appointment(models.Model):
    """
    Appointment model for booking system
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    staff = models.ForeignKey(
        Staff,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name='appointments'
    )
    date = models.DateField()
    time = models.TimeField()
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='pending'
    )
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-time']
    
    def __str__(self):
        return f"{self.customer.username} - {self.service.name} on {self.date} at {self.time}"
    
    def clean(self):
        """
        Validate appointment to prevent double booking
        """
        # Check if staff is already booked at this time
        if self.staff and self.date and self.time:
            # Calculate end time based on service duration
            service_duration = timedelta(minutes=self.service.duration)
            appointment_start = datetime.combine(self.date, self.time)
            appointment_end = appointment_start + service_duration
            
            # Check for overlapping appointments
            overlapping = Appointment.objects.filter(
                staff=self.staff,
                date=self.date,
                status__in=['pending', 'confirmed']
            ).exclude(pk=self.pk)
            
            for apt in overlapping:
                existing_start = datetime.combine(apt.date, apt.time)
                existing_end = existing_start + timedelta(minutes=apt.service.duration)
                
                # Check if times overlap
                if (appointment_start < existing_end and appointment_end > existing_start):
                    raise ValidationError(
                        f'Staff member {self.staff} is already booked at this time.'
                    )
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
