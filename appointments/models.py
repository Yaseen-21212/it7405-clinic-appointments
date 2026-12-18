from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator
from django_mongodb_backend.fields import EmbeddedModelField
from django_mongodb_backend.models import EmbeddedModel


class Doctor(models.Model):
    name = models.CharField(max_length=80)
    specialty = models.CharField(max_length=80)

    qualifications = models.CharField(max_length=100, blank=True)
    experience = models.PositiveSmallIntegerField(default=0)
    fee = models.DecimalField(max_digits=7, decimal_places=3, default=20, validators=[MinValueValidator(0)])
    room = models.CharField(max_length=30, blank=True)
    bio = models.TextField(max_length=600, blank=True)

    class Meta:
        ordering = ['name']

    @property
    def initials(self):
        return ''.join(word[0].upper() for word in self.name.replace('Dr. ', '').split()[:2])

    def __str__(self):
        return f'{self.name} ({self.specialty})'


class TimeSlot(models.Model):
    # Referencing: many slots belong to one doctor
    doctor = models.ForeignKey(Doctor, on_delete=models.PROTECT)
    date = models.DateField()
    time = models.TimeField()
    is_booked = models.BooleanField(default=False)

    class Meta:
        ordering = ['date', 'time']
        constraints = [models.UniqueConstraint(
            fields=['doctor', 'date', 'time'], name='unique_doctor_slot')]

    def __str__(self):
        return f'{self.doctor.name} - {self.date} {self.time:%H:%M}'


class Contact(EmbeddedModel):
    # Embedding: stored inside the appointment document
    phone = models.CharField(max_length=20)
    reason = models.CharField(max_length=200)


class Appointment(models.Model):
    PENDING, APPROVED, CANCELLED = 'Pending', 'Approved', 'Cancelled'
    STATUSES = [(s, s) for s in (PENDING, APPROVED, CANCELLED)]

    patient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    slot = models.ForeignKey(TimeSlot, on_delete=models.PROTECT)
    contact = EmbeddedModelField(Contact)
    status = models.CharField(max_length=10, choices=STATUSES, default=PENDING)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created']
        indexes = [models.Index(fields=['status', '-created'], name='status_created')]
