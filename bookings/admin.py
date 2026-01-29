from django.contrib import admin
from .models import Staff, Appointment


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    """
    Admin interface for Staff model
    """
    list_display = ['user', 'specialty', 'is_available', 'created_at']
    list_filter = ['is_available', 'specialty']
    search_fields = ['user__username', 'user__email', 'specialty']
    list_editable = ['is_available']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """
    Admin interface for Appointment model
    """
    list_display = ['customer', 'staff', 'service', 'date', 'time', 'status', 'created_at']
    list_filter = ['status', 'date', 'service']
    search_fields = ['customer__username', 'customer__email', 'staff__user__username']
    list_editable = ['status']
    date_hierarchy = 'date'
    ordering = ['-date', '-time']
    
    def get_readonly_fields(self, request, obj=None):
        if obj:  # Editing existing appointment
            return ['customer', 'staff', 'service', 'date', 'time']
        return []
