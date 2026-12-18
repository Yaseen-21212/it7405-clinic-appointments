# Seef Medical Clinic – README

**IT7405 | Bahrain Polytechnic**

## Overview

Seef Medical Clinic is a fictional appointment booking system developed for IT7405 – Web Development with Non-Relational Databases. Patients can find doctors, request appointments and cancel bookings. Staff can manage doctors, availability and appointment requests. All demonstration records are fictional.

Repository: https://github.com/Yaseen-21212/it7405-clinic-appointments

## 1. Requirements

Python 3.12 or later, pip, MongoDB 7.0 or later, and a web browser. Git is optional if downloading the ZIP.

Django 6.0.11 and django-mongodb-backend 6.0.4 are installed from requirements.txt. Bootstrap 5.3.3 is bundled locally.

## 2. Download and prepare

Clone the repository, or download and extract its ZIP. Open a terminal in the folder containing manage.py.

```bash
git clone https://github.com/Yaseen-21212/it7405-clinic-appointments.git
cd it7405-clinic-appointments
python -m venv .venv
```

Activate the virtual environment using the command for your operating system.

```text
Windows PowerShell: .venv\Scripts\Activate.ps1
Windows CMD: .venv\Scripts\activate.bat
macOS/Linux: source .venv/bin/activate
```

```bash
python -m pip install -r requirements.txt
```

## 3. Configure and initialise MongoDB

Start MongoDB before running migrations. The default connection is mongodb://localhost:27017/ and the database name is clinic. For another server or Atlas, set MONGODB_URI; optionally set MONGODB_NAME. Keep credentials private.

```bash
python manage.py migrate
python manage.py seed_clinic --demo-bookings --rename-legacy-admin
```

The seed command creates 12 fictional doctors and three weeks of availability. The optional --demo-bookings flag adds example patient bookings; --rename-legacy-admin renames an existing yassen staff account to admin if available, retaining its password. Run seeding on a fresh database or to extend sample availability, not on every restart.

## 4. Create an administrator and start the website

For a fresh database, create an administrator and choose your own password. Skip account creation if admin already exists.

```bash
python manage.py createsuperuser --username admin
python manage.py runserver
```

Open http://127.0.0.1:8000/ for the clinic or http://127.0.0.1:8000/admin/ for Django administration. To reset an existing admin password, use python manage.py changepassword admin. Stop the server with Ctrl+C.

## 5. Demonstrate the application

Patient: register or sign in, search doctors by name, specialty or date, select a doctor and available time, enter contact details and visit reason, then submit. Review the pending request or cancel it from the appointments page.

Staff: sign in as admin, review requests, approve or cancel them, and use Manage clinic to edit doctors and manage available times. Cancellation releases the reserved slot.

## 6. Project organisation

clinic/ — Django settings, URL configuration and entry points.
appointments/ — models, views, forms, templates, static files, tests and management commands.
mongo_migrations/ — MongoDB-compatible Django migrations.
requirements.txt — Python dependencies.
task2_queries.js — MongoDB CRUD and query analysis demonstration.

## 7. Testing and database demonstration

With MongoDB running, execute the following commands. Run the MongoDB script only against a disposable demonstration database: it drops the crud_demo collection and recreates the status_created index. The script assumes the database is named clinic.

```bash
python manage.py check
python manage.py test
mongosh clinic task2_queries.js
```

The script demonstrates CRUD operations and two explain("executionStats") queries: doctor availability and pending appointments sorted by creation time. Capture actual output for the report; do not assume a particular execution plan.

## 8. Troubleshooting and limitations

No doctors: check MongoDB connection and run the seed command. No available dates: rerun seeding to extend the sample schedule. Connection refused: start MongoDB and check the URI. Missing packages: activate the virtual environment and reinstall requirements.

This project is a local educational demonstration, not a production medical system. Do not use real patient information. For deployment, configure DJANGO_SECRET_KEY, DJANGO_DEBUG=0, DJANGO_ALLOWED_HOSTS and secure MongoDB access.

