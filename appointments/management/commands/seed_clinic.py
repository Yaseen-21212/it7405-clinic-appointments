from datetime import timedelta, time
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from appointments.models import Doctor, TimeSlot, Appointment, Contact

# Fictional profiles for demonstrating the application, not real clinic practitioners.
DOCTORS = [
    ('Dr. Fatima Al Khalifa', 'Family Medicine', 'MBBS, MRCGP', 12, 18, 'Room 101', 'General consultations, preventive care and ongoing management of common health conditions.'),
    ('Dr. Ahmed Al Mansoori', 'Cardiology', 'MBBS, MD', 16, 35, 'Room 203', 'Consultations for heart health, blood pressure and cardiovascular follow-up.'),
    ('Dr. Maryam Al Sayed', 'Dermatology', 'MBBS, MSc Dermatology', 9, 25, 'Room 104', 'Assessment of common skin, hair and nail concerns and routine dermatology follow-up.'),
    ('Dr. Yusuf Hassan', 'Orthopedics', 'MBBS, MS Orthopedics', 14, 30, 'Room 204', 'Assessment of joint and musculoskeletal concerns, injury follow-up and mobility issues.'),
    ('Dr. Noor Al Haddad', 'Pediatrics', 'MBBS, MRCPCH', 11, 22, 'Room 102', 'Routine child health consultations, wellness visits and developmental follow-up.'),
    ('Dr. Leena Thomas', 'Internal Medicine', 'MBBS, MD', 13, 25, 'Room 202', 'Adult medical consultations and follow-up for chronic and general medical conditions.'),
    ('Dr. Omar Farooq', 'ENT', 'MBBS, MS ENT', 10, 24, 'Room 105', 'Assessment of ear, nose and throat concerns, including hearing and sinus complaints.'),
    ('Dr. Sara Mahmood', 'Ophthalmology', 'MBBS, FRCOphth', 15, 28, 'Room 205', 'Routine eye examinations and consultations for vision-related concerns.'),
    ('Dr. Rania Ibrahim', 'Obstetrics & Gynecology', 'MBBS, MRCOG', 12, 30, 'Room 206', 'Women’s health consultations and routine gynecological and antenatal follow-up.'),
    ('Dr. Daniel Fernandes', 'Family Medicine', 'MBBS, MRCGP', 8, 18, 'Room 103', 'Primary care for adults and families, routine health reviews and follow-up visits.'),
    ('Dr. Hala Nasser', 'Neurology', 'MBBS, MD Neurology', 14, 35, 'Room 207', 'Consultations for neurological concerns and follow-up of existing neurological conditions.'),
    ('Dr. Karim Saleh', 'Gastroenterology', 'MBBS, MD', 12, 30, 'Room 208', 'Consultations for digestive health concerns and gastrointestinal follow-up.'),
]


class Command(BaseCommand):
    help = 'Populate fictional doctors and future consultation times. Safe to run again.'

    def add_arguments(self, parser):
        parser.add_argument('--demo-bookings', action='store_true', help='Add fictional patients and example bookings.')
        parser.add_argument('--rename-legacy-admin', action='store_true', help='Rename a legacy staff account named yassen to admin without changing its password.')

    def handle(self, *args, **options):
        User = get_user_model()
        if options['rename_legacy_admin']:
            old = User.objects.filter(username__iexact='yassen', is_staff=True).first()
            if old and not User.objects.filter(username__iexact='admin').exists():
                old.username = 'admin'
                old.save(update_fields=['username'])
                self.stdout.write('Renamed legacy staff account to admin (password unchanged).')
            elif old:
                self.stdout.write(self.style.WARNING('Admin already exists; legacy account was not changed.'))

        today = timezone.localdate()
        days = [today + timedelta(days=i) for i in range(1, 22)
                if (today + timedelta(days=i)).weekday() < 4 or (today + timedelta(days=i)).weekday() == 6]
        made_doctors = made_slots = 0
        for index, row in enumerate(DOCTORS):
            name, specialty, qualifications, experience, fee, room, bio = row
            doctor, created = Doctor.objects.get_or_create(name=name, defaults={
                'specialty': specialty, 'qualifications': qualifications, 'experience': experience,
                'fee': fee, 'room': room, 'bio': bio})
            made_doctors += int(created)
            # Alternating consultation sessions create realistic schedules.
            for offset, day in enumerate(days):
                if (offset + index) % 3 == 2:
                    continue
                hours = [(9, 0), (9, 30), (10, 30), (11, 0)] if index % 2 == 0 else [(14, 0), (14, 30), (15, 30), (16, 0)]
                for hour, minute in hours:
                    _, created = TimeSlot.objects.get_or_create(doctor=doctor, date=day, time=time(hour, minute))
                    made_slots += int(created)

        if options['demo_bookings']:
            examples = [
                ('demo_amna', 'Amna', 'Hassan', 'Family Medicine', 'Routine health review', Appointment.PENDING),
                ('demo_omar', 'Omar', 'Ali', 'Cardiology', 'Follow-up consultation', Appointment.APPROVED),
                ('demo_layla', 'Layla', 'Ahmed', 'Dermatology', 'Skin consultation', Appointment.PENDING),
                ('demo_salem', 'Salem', 'Khalid', 'Orthopedics', 'Joint pain consultation', Appointment.CANCELLED),
            ]
            for username, first, last, specialty, reason, status in examples:
                patient, created = User.objects.get_or_create(username=username,
                    defaults={'first_name': first, 'last_name': last, 'email': username + '@example.invalid'})
                if created:
                    patient.set_unusable_password()
                    patient.save(update_fields=['password'])
                if Appointment.objects.filter(patient=patient).exists():
                    continue
                doctor = Doctor.objects.filter(specialty=specialty).first()
                if not doctor:
                    continue
                slot = TimeSlot.objects.filter(doctor=doctor, date__gte=today, is_booked=False).first()
                if slot:
                    if status != Appointment.CANCELLED:
                        if not TimeSlot.objects.filter(pk=slot.pk, is_booked=False).update(is_booked=True):
                            continue
                    Appointment.objects.create(patient=patient, slot=slot,
                        contact=Contact(phone='00000000', reason=reason), status=status)

        self.stdout.write(self.style.SUCCESS(f'Added {made_doctors} doctors and {made_slots} future slots.'))
