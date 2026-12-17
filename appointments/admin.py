from django.contrib import admin

from .models import Appointment, Doctor, TimeSlot


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['name', 'specialty']
    search_fields = ['name', 'specialty']


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'date', 'time', 'is_booked']
    list_filter = ['is_booked']
    readonly_fields = ['is_booked']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    # View only: status changes go through the site so slots stay correct
    list_display = ['patient', 'slot', 'status', 'created']
    list_filter = ['status']

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
