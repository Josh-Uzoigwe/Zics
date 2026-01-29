from django.urls import path
from . import views

urlpatterns = [
    # Appointment API endpoints
    path('appointments/<int:appointment_id>/complete/', views.complete_appointment, name='complete_appointment'),
    path('appointments/<int:appointment_id>/cancel/', views.cancel_appointment, name='cancel_appointment'),
    path('appointments/<int:appointment_id>/confirm/', views.confirm_appointment, name='confirm_appointment'),
    path('available-slots/', views.get_available_slots, name='get_available_slots'),
]
