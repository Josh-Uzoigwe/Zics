from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from django.views.decorators.http import require_POST, require_GET
from django.contrib.auth.decorators import login_required
from .models import Appointment, Staff
from services.models import Service
from datetime import datetime, timedelta, time as datetime_time
import json


@login_required
@require_POST
def complete_appointment(request, appointment_id):
    """Mark appointment as completed (staff only)"""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    # Check if user is staff assigned to this appointment
    if not request.user.is_staff_member:
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    try:
        staff_profile = request.user.staff_profile
        if appointment.staff != staff_profile:
            return JsonResponse({'error': 'You can only complete your own appointments'}, status=403)
    except:
        return JsonResponse({'error': 'Staff profile not found'}, status=403)
    
    appointment.status = 'completed'
    appointment.save()
    
    return JsonResponse({
        'success': True,
        'message': 'Appointment marked as completed',
        'appointment_id': appointment.id,
        'status': appointment.status
    })


@login_required
@require_POST
def cancel_appointment(request, appointment_id):
    """Cancel appointment (customer or admin)"""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    # Check permissions
    if not (request.user == appointment.customer or request.user.is_admin_user):
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    appointment.status = 'cancelled'
    appointment.save()
    
    return JsonResponse({
        'success': True,
        'message': 'Appointment cancelled successfully',
        'appointment_id': appointment.id,
        'status': appointment.status
    })


@login_required
@require_POST
def confirm_appointment(request, appointment_id):
    """Confirm appointment (admin only)"""
    if not request.user.is_admin_user:
        return JsonResponse({'error': 'Permission denied. Admin access required.'}, status=403)
    
    appointment = get_object_or_404(Appointment, id=appointment_id)
    appointment.status = 'confirmed'
    appointment.save()
    
    return JsonResponse({
        'success': True,
        'message': 'Appointment confirmed',
        'appointment_id': appointment.id,
        'status': appointment.status
    })


@login_required
@require_GET
def get_available_slots(request):
    """Get available time slots for a given staff member, date, and service"""
    staff_id = request.GET.get('staff_id')
    date_str = request.GET.get('date')
    service_id = request.GET.get('service_id')
    
    if not all([staff_id, date_str, service_id]):
        return JsonResponse({'error': 'Missing required parameters'}, status=400)
    
    try:
        staff = Staff.objects.get(id=staff_id)
        service = Service.objects.get(id=service_id)
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
    
    # Define business hours
    business_start = datetime_time(9, 0)  # 9:00 AM
    business_end = datetime_time(18, 0)   # 6:00 PM
    slot_duration = timedelta(minutes=30)  # 30-minute slots
    service_duration = timedelta(minutes=service.duration)
    
    # Get all existing appointments for this staff on this date
    existing_appointments = Appointment.objects.filter(
        staff=staff,
        date=appointment_date,
        status__in=['pending', 'confirmed']
    )
    
    # Generate all possible time slots
    available_slots = []
    current_time = business_start
    
    while current_time < business_end:
        # Convert to datetime for comparison
        slot_start = datetime.combine(appointment_date, current_time)
        slot_end = slot_start + service_duration
        
        # Check if this slot conflicts with any existing appointment
        is_available = True
        for apt in existing_appointments:
            apt_start = datetime.combine(apt.date, apt.time)
            apt_end = apt_start + timedelta(minutes=apt.service.duration)
            
            # Check for overlap
            if (slot_start < apt_end and slot_end > apt_start):
                is_available = False
                break
        
        if is_available and slot_end.time() <= business_end:
            available_slots.append(current_time.strftime('%H:%M'))
        
        # Move to next slot
        current_time = (datetime.combine(appointment_date, current_time) + slot_duration).time()
    
    return JsonResponse({
        'success': True,
        'available_slots': available_slots,
        'date': date_str,
        'staff': staff.user.get_full_name(),
        'service': service.name
    })
