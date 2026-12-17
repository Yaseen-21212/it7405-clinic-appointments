# Clinic Appointment System

Needs Python 3.12 or later and MongoDB running on localhost:27017
(for Atlas, change HOST in clinic/settings.py).

    python -m venv venv
    venv\Scripts\activate          (Windows)
    source venv/bin/activate       (Mac/Linux)
    pip install -r requirements.txt
    python manage.py makemigrations appointments
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

Open http://127.0.0.1:8000, log in as the superuser (staff), add a doctor
and a time slot under Manage, then register a patient and book it.
Admin site: /admin/
Task 2 (after adding data): mongosh clinic task2_queries.js
