from collections import defaultdict
from datetime import date
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from bson import ObjectId
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingForm, DoctorForm, RegisterForm, SlotForm
from .models import Appointment, Contact, Doctor, TimeSlot


def future():
    now = timezone.localtime()
    return Q(date__gt=now.date()) | Q(date=now.date(), time__gt=now.time())


def requested_date(request):
    try:
        return date.fromisoformat(request.GET.get('date', ''))
    except ValueError:
        return None


def home(request):
    q = request.GET.get('q', '').strip()[:100]
    specialty = request.GET.get('specialty', '')
    day = requested_date(request)
    doctors = Doctor.objects.all()
    if q:
        doctors = doctors.filter(Q(name__icontains=q) | Q(specialty__icontains=q))
    if specialty:
        doctors = doctors.filter(specialty=specialty)
    doctors = list(doctors)
    slots = TimeSlot.objects.filter(future(), is_booked=False)
    if day:
        slots = slots.filter(date=day)
    grouped = defaultdict(list)
    for slot in slots:
        grouped[slot.doctor_id].append(slot)
    cards = [{'doctor': d, 'slots': grouped[d.pk][:3], 'count': len(grouped[d.pk])}
             for d in doctors if not day or grouped[d.pk]]
    specialties = sorted(set(Doctor.objects.values_list('specialty', flat=True)))
    return render(request, 'appointments/home.html', {
        'cards': cards, 'specialties': specialties, 'q': q, 'specialty': specialty,
        'day': day, 'today': timezone.localdate(), 'doctor_count': len(cards)})


def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    slots = list(TimeSlot.objects.filter(future(), doctor=doctor, is_booked=False))
    days = sorted({s.date for s in slots})
    day = requested_date(request) or (days[0] if days else None)
    return render(request, 'appointments/doctor.html', {
        'doctor': doctor, 'days': days, 'day': day,
        'slots': [s for s in slots if s.date == day]})


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        messages.success(request, 'Your account is ready. You can now book an appointment.')
        return redirect('home')
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Create your account',
        'subtitle': 'Register to book appointments and manage your visits.', 'submit': 'Create account', 'register': True})


@login_required
def book(request, pk):
    slot = get_object_or_404(TimeSlot.objects.filter(future()), pk=pk)
    if request.user.is_staff:
        messages.info(request, 'Please use a patient account to make a booking.')
        return redirect('home')
    if slot.is_booked:
        messages.error(request, 'This time is no longer available. Please select another.')
        return redirect('doctor_detail', pk=slot.doctor_id)
    form = BookingForm(request.POST or None)
    if form.is_valid():
        if not TimeSlot.objects.filter(future(), pk=slot.pk, is_booked=False).update(is_booked=True):
            messages.error(request, 'Sorry, that time is no longer available.')
            return redirect('doctor_detail', pk=slot.doctor_id)
        try:
            Appointment.objects.create(patient=request.user, slot=slot,
                                       contact=Contact(**form.cleaned_data))
        except Exception:
            TimeSlot.objects.filter(pk=slot.pk).update(is_booked=False)
            raise
        messages.success(request, 'Appointment requested. The clinic will review your booking.')
        return redirect('appointments')
    return render(request, 'appointments/book.html', {'form': form, 'slot': slot})


@login_required
def appointments(request):
    items = Appointment.objects.all()
    if not request.user.is_staff:
        items = items.filter(patient=request.user)
    counts = {status: items.filter(status=status).count() for status, _ in Appointment.STATUSES}
    status = request.GET.get('status', '')
    if status in counts:
        items = items.filter(status=status)
    page = Paginator(items, 12).get_page(request.GET.get('page'))
    query = request.GET.copy()
    query.pop('page', None)
    return render(request, 'appointments/list.html', {'page': page, 'counts': counts, 'status': status,
        'statuses': Appointment.STATUSES, 'total': sum(counts.values()), 'query': query.urlencode()})


@login_required
@require_POST
def change_status(request, pk, action):
    items = Appointment.objects.all()
    if not request.user.is_staff:
        items = items.filter(patient=request.user)
    item = get_object_or_404(items, pk=pk)
    if action == 'approve' and request.user.is_staff:
        changed = items.filter(pk=item.pk, status=Appointment.PENDING).update(status=Appointment.APPROVED)
        if changed:
            messages.success(request, 'Appointment approved.')
        else:
            messages.error(request, 'Only pending appointments can be approved.')
    elif action == 'cancel':
        changed = items.filter(pk=item.pk, status__in=[Appointment.PENDING, Appointment.APPROVED]).update(status=Appointment.CANCELLED)
        if changed:
            TimeSlot.objects.filter(pk=item.slot_id).update(is_booked=False)
            messages.success(request, 'Appointment cancelled and the time released.')
        else:
            messages.info(request, 'This appointment has already been cancelled.')
    else:
        messages.error(request, 'That action is not allowed.')
    return redirect('appointments')


@staff_member_required(login_url='login')
def manage(request):
    which = request.POST.get('which')
    doctor_form = DoctorForm(request.POST if which == 'doctor' else None)
    slot_form = SlotForm(request.POST if which == 'slot' else None)
    for form in (doctor_form, slot_form):
        if form.is_bound and form.is_valid():
            try:
                form.save()
            except IntegrityError:
                form.add_error(None, 'This time slot already exists.')
            else:
                messages.success(request, 'Doctor added.' if which == 'doctor' else 'Time slot added.')
                return redirect('manage')
    slots = TimeSlot.objects.all()
    selection = request.GET.get('doctor', '')
    if selection:
        slots = slots.filter(doctor_id=selection) if ObjectId.is_valid(selection) else slots.none()
    state = request.GET.get('state', 'upcoming')
    if state == 'upcoming':
        slots = slots.filter(future())
    elif state == 'open':
        slots = slots.filter(future(), is_booked=False)
    elif state == 'booked':
        slots = slots.filter(future(), is_booked=True)
    page = Paginator(slots, 15).get_page(request.GET.get('page'))
    query = request.GET.copy()
    query.pop('page', None)
    return render(request, 'appointments/manage.html', {
        'doctor_form': doctor_form, 'slot_form': slot_form, 'doctors': Doctor.objects.all(),
        'page': page, 'selection': selection, 'state': state, 'which': which, 'query': query.urlencode(), 'schedule_active': which == 'slot' or bool(request.GET)})


@staff_member_required(login_url='login')
def edit_doctor(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    form = DoctorForm(request.POST or None, instance=doctor)
    if form.is_valid():
        form.save()
        messages.success(request, 'Doctor profile updated.')
        return redirect('manage')
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Edit doctor',
        'subtitle': doctor.name, 'submit': 'Save changes'})


@staff_member_required(login_url='login')
def edit_slot(request, pk):
    slot = get_object_or_404(TimeSlot, pk=pk)
    if slot.is_booked or Appointment.objects.filter(slot=slot).exists():
        messages.error(request, 'A slot with appointment history cannot be changed.')
        return redirect('manage')
    form = SlotForm(request.POST or None, instance=slot)
    if form.is_valid():
        try:
            form.save()
        except IntegrityError:
            form.add_error(None, 'This time slot already exists.')
        else:
            messages.success(request, 'Slot updated.')
            return redirect('manage')
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Edit time slot', 'submit': 'Save changes'})


@staff_member_required(login_url='login')
@require_POST
def delete_slot(request, pk):
    slot = get_object_or_404(TimeSlot, pk=pk)
    if slot.is_booked:
        messages.error(request, 'Booked slots cannot be deleted.')
        return redirect('manage')
    try:
        slot.delete()
        messages.success(request, 'Slot deleted.')
    except ProtectedError:
        messages.error(request, 'A slot with appointment history cannot be deleted.')
    return redirect('manage')
