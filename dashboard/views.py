from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from bookings.models import Appointment, Staff
from services.models import Service
from django.db.models import Q, Count
from datetime import datetime, timedelta, date


@login_required
def dashboard(request):
    """Route to appropriate dashboard based on user role"""
    if request.user.is_admin_user:
        return redirect('admin_dashboard')
    elif request.user.is_staff_member:
        return redirect('staff_dashboard')
    else:
        return redirect('customer_dashboard')


@login_required
def customer_dashboard(request):
    """Customer dashboard view"""
    appointments = Appointment.objects.filter(customer=request.user).order_by('-date', '-time')
    
    # Stats
    total_appointments = appointments.count()
    upcoming_appointments = appointments.filter(
        Q(date__gt=datetime.now().date()) |
        Q(date=datetime.now().date(), time__gte=datetime.now().time()),
        status__in=['pending', 'confirmed']
    ).count()
    
    # Next appointment
    next_appointment = appointments.filter(
        Q(date__gt=datetime.now().date()) |
        Q(date=datetime.now().date(), time__gte=datetime.now().time()),
        status__in=['pending', 'confirmed']
    ).first()
    
    context = {
        'appointments': appointments[:5],  # Latest 5
        'total_appointments': total_appointments,
        'upcoming_appointments': upcoming_appointments,
        'next_appointment': next_appointment,
    }
    
    return render(request, 'customer/dashboard.html', context)


@login_required
def staff_dashboard(request):
    """Staff dashboard view"""
    try:
        staff_profile = request.user.staff_profile
    except:
        messages.error(request, 'Staff profile not found.')
        return redirect('home')
    
    today = datetime.now().date()
    
    # Today's appointments
    todays_appointments = Appointment.objects.filter(
        staff=staff_profile,
        date=today
    ).order_by('time')
    
    # Upcoming appointments
    upcoming_appointments = Appointment.objects.filter(
        staff=staff_profile,
        date__gte=today,
        status__in=['pending', 'confirmed']
    ).order_by('date', 'time')[:10]
    
    context = {
        'staff_profile': staff_profile,
        'todays_appointments': todays_appointments,
        'upcoming_appointments': upcoming_appointments,
        'total_today': todays_appointments.count(),
    }
    
    return render(request, 'staff/dashboard.html', context)


@login_required
def admin_dashboard(request):
    """Admin dashboard view"""
    if not request.user.is_admin_user:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    today = datetime.now().date()
    
    # Stats
    total_appointments = Appointment.objects.count()
    todays_appointments = Appointment.objects.filter(date=today).count()
    pending_appointments = Appointment.objects.filter(status='pending').count()
    total_customers = request.user.__class__.objects.filter(role='customer').count()
    total_staff = Staff.objects.count()
    total_services = Service.objects.filter(is_active=True).count()
    
    # Recent appointments
    recent_appointments = Appointment.objects.all().order_by('-created_at')[:10]
    
    # Popular services
    popular_services = Service.objects.annotate(
        booking_count=Count('appointments')
    ).order_by('-booking_count')[:5]
    
    context = {
        'total_appointments': total_appointments,
        'todays_appointments': todays_appointments,
        'pending_appointments': pending_appointments,
        'total_customers': total_customers,
        'total_staff': total_staff,
        'total_services': total_services,
        'recent_appointments': recent_appointments,
        'popular_services': popular_services,
    }
    
    return render(request, 'admin/dashboard.html', context)


@login_required
def book_appointment(request):
    """Book appointment view"""
    if request.method == 'POST':
        service_id = request.POST.get('service')
        staff_id = request.POST.get('staff')
        date_str = request.POST.get('date')
        time_str = request.POST.get('time')
        notes = request.POST.get('notes', '')
        
        try:
            service = Service.objects.get(id=service_id)
            staff = Staff.objects.get(id=staff_id)
            
            # Parse date and time
            appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            appointment_time = datetime.strptime(time_str, '%H:%M').time()
            
            # Create appointment
            appointment = Appointment(
                customer=request.user,
                service=service,
                staff=staff,
                date=appointment_date,
                time=appointment_time,
                notes=notes,
                status='pending'
            )
            
            # This will trigger validation including double-booking check
            appointment.save()
            
            messages.success(request, f'Appointment booked successfully for {appointment_date} at {appointment_time}!')
            return redirect('my_appointments')
            
        except Exception as e:
            messages.error(request, f'Error booking appointment: {str(e)}')
    
    services = Service.objects.filter(is_active=True)
    staff_members = Staff.objects.filter(is_available=True)
    
    context = {
        'services': services,
        'staff_members': staff_members,
        'today': date.today().isoformat(),
    }
    
    return render(request, 'customer/book.html', context)


@login_required
def my_appointments(request):
    """My appointments view"""
    appointments = Appointment.objects.filter(customer=request.user).order_by('-date', '-time')
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    
    context = {
        'appointments': appointments,
        'status_filter': status_filter,
    }
    
    return render(request, 'customer/appointments.html', context)


@login_required
def profile(request):
    """User profile view"""
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '')
        request.user.last_name = request.POST.get('last_name', '')
        request.user.email = request.POST.get('email', '')
        request.user.phone = request.POST.get('phone', '')
        request.user.save()
        
        messages.success(request, 'Profile updated successfully!')
        return redirect('profile')
    
    return render(request, 'customer/profile.html')
