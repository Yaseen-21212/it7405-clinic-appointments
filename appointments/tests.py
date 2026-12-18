from datetime import timedelta, time
from django.contrib.auth import get_user_model
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .models import Appointment, Doctor, TimeSlot


class AppointmentFlowTests(TransactionTestCase):
    def setUp(self):
        User = get_user_model()
        self.patient = User.objects.create_user(username='patient_test', password='Test-Patient-123!')
        self.other = User.objects.create_user(username='other_test', password='Test-Patient-123!')
        self.admin = User.objects.create_superuser(username='admin_test', password='Test-Admin-123!')
        self.doctor = Doctor.objects.create(name='Dr. Test Doctor', specialty='Cardiology', fee=25)
        self.slot = TimeSlot.objects.create(doctor=self.doctor, date=timezone.localdate()+timedelta(days=2), time=time(9))
        self.book_url = reverse('book', args=[self.slot.pk])

    def test_directory_and_filters(self):
        self.assertContains(self.client.get(reverse('home')), self.doctor.name)
        self.assertNotContains(self.client.get(reverse('home'), {'specialty': 'ENT'}), self.doctor.name)
        self.assertContains(self.client.get(reverse('doctor_detail', args=[self.doctor.pk])), '9:00 AM')

    def test_login_required(self):
        self.assertRedirects(self.client.get(self.book_url), reverse('login')+'?next='+self.book_url, fetch_redirect_response=False)

    def test_booking_approval_cancellation(self):
        self.client.force_login(self.patient)
        response = self.client.post(self.book_url, {'phone': '+973 33334444', 'reason': 'Follow-up'})
        self.assertRedirects(response, reverse('appointments'), fetch_redirect_response=False)
        appointment = Appointment.objects.get(patient=self.patient)
        self.assertEqual(appointment.status, Appointment.PENDING)
        self.assertEqual(appointment.contact.reason, 'Follow-up')
        self.slot.refresh_from_db()
        self.assertTrue(self.slot.is_booked)
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(reverse('appointments')), 'Follow-up')
        self.assertEqual(self.client.post(reverse('change_status', args=[appointment.pk, 'cancel'])).status_code, 404)
        self.client.post(self.book_url, {'phone': '33334444', 'reason': 'Duplicate'})
        self.assertEqual(Appointment.objects.count(), 1)
        self.client.force_login(self.admin)
        self.client.post(reverse('change_status', args=[appointment.pk, 'approve']))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.APPROVED)
        self.client.force_login(self.patient)
        self.client.post(reverse('change_status', args=[appointment.pk, 'cancel']))
        self.slot.refresh_from_db()
        appointment.refresh_from_db()
        self.assertFalse(self.slot.is_booked)
        self.assertEqual(appointment.status, Appointment.CANCELLED)

    def test_patient_cannot_approve_or_manage(self):
        self.client.force_login(self.patient)
        self.client.post(self.book_url, {'phone': '33334444', 'reason': 'Checkup'})
        appointment = Appointment.objects.get(patient=self.patient)
        self.client.post(reverse('change_status', args=[appointment.pk, 'approve']))
        appointment.refresh_from_db()
        self.assertEqual(appointment.status, Appointment.PENDING)
        self.assertEqual(self.client.get(reverse('manage')).status_code, 302)
