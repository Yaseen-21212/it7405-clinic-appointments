from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import ProtectedError, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import BookingForm, DoctorForm, RegisterForm, SlotForm
from .models import Appointment, Contact, TimeSlot


def future():
    now = timezone.localtime()
    return Q(date__gt=now.date()) | Q(date=now.date(), time__gt=now.time())


def home(request):
    slots = TimeSlot.objects.filter(future(), is_booked=False)
    return render(request, 'appointments/home.html', {'slots': slots})


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        messages.success(request, 'Account created.')
        return redirect('home')
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Register'})


@login_required
def book(request, pk):
    slot = get_object_or_404(TimeSlot.objects.filter(future()), pk=pk)
    form = BookingForm(request.POST or None)
    if form.is_valid():
        # Claim the slot in one update so two patients cannot both book it
        if not TimeSlot.objects.filter(pk=slot.pk, is_booked=False).update(is_booked=True):
            messages.error(request, 'Sorry, that slot has just been taken.')
            return redirect('home')
        Appointment.objects.create(patient=request.user, slot=slot,
                                   contact=Contact(**form.cleaned_data))
        messages.success(request, 'Request sent. It is pending approval.')
        return redirect('appointments')
    return render(request, 'appointments/form.html',
                  {'form': form, 'title': f'Book {slot}'})


@login_required
def appointments(request):
    items = Appointment.objects.all()
    if not request.user.is_staff:
        items = items.filter(patient=request.user)
    return render(request, 'appointments/list.html', {'items': items})


@login_required
@require_POST
def change_status(request, pk, action):
    items = Appointment.objects.all()
    if not request.user.is_staff:
        items = items.filter(patient=request.user)
    item = get_object_or_404(items, pk=pk)
    if action == 'approve' and request.user.is_staff and item.status == Appointment.PENDING:
        item.status = Appointment.APPROVED
        item.save(update_fields=['status'])
        messages.success(request, 'Appointment approved.')
    elif action == 'cancel' and item.status != Appointment.CANCELLED:
        item.status = Appointment.CANCELLED
        item.save(update_fields=['status'])
        TimeSlot.objects.filter(pk=item.slot_id).update(is_booked=False)
        messages.success(request, 'Appointment cancelled and the slot released.')
    else:
        messages.error(request, 'That action is not allowed.')
    return redirect('appointments')


@staff_member_required
def manage(request):
    which = request.POST.get('which')
    doctor_form = DoctorForm(request.POST if which == 'doctor' else None)
    slot_form = SlotForm(request.POST if which == 'slot' else None)
    for form in (doctor_form, slot_form):
        if form.is_bound and form.is_valid():
            form.save()
            messages.success(request, 'Saved.')
            return redirect('manage')
    return render(request, 'appointments/manage.html', {
        'doctor_form': doctor_form, 'slot_form': slot_form,
        'slots': TimeSlot.objects.all()})


@staff_member_required
def edit_slot(request, pk):
    slot = get_object_or_404(TimeSlot, pk=pk)
    if Appointment.objects.filter(slot=slot).exists():
        messages.error(request, 'A slot with appointment history cannot be changed.')
        return redirect('manage')
    form = SlotForm(request.POST or None, instance=slot)
    if form.is_valid():
        form.save()
        messages.success(request, 'Slot updated.')
        return redirect('manage')
    return render(request, 'appointments/form.html', {'form': form, 'title': 'Edit slot'})


@staff_member_required
@require_POST
def delete_slot(request, pk):
    slot = get_object_or_404(TimeSlot, pk=pk)
    try:
        slot.delete()
        messages.success(request, 'Slot deleted.')
    except ProtectedError:
        messages.error(request, 'A slot with appointment history cannot be deleted.')
    return redirect('manage')
