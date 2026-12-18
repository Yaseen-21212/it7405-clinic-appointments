# Seef Medical Clinic — Appointment Portal

A fictional clinic appointment system for IT7405. Built with Django 6, the Django MongoDB Backend, MongoDB, and Bootstrap 5.3.3 (bundled locally so the UI does not need a CDN). All seed names, qualifications, fees and appointments are illustrative, not real healthcare records.

## Run the project

Requirements: Python 3.12 or later, MongoDB 7.0 or later running on localhost:27017 (or a MongoDB Atlas connection string), pip.

1. Open a terminal in the project folder.
2. Create the virtual environment: `python -m venv .venv`.
3. Activate it:
   - Windows PowerShell: `.venv\Scripts\Activate.ps1`
   - Windows CMD: `.venv\Scripts\activate.bat`
   - macOS/Linux: `source .venv/bin/activate`
4. Install packages: `python -m pip install -r requirements.txt`
5. Start MongoDB. To use Atlas, set the environment variable `MONGODB_URI` to your connection string; the database defaults to `clinic` (override with `MONGODB_NAME`).
6. Apply migrations: `python manage.py migrate`.
7. Create sample profiles and available slots:
   `python manage.py seed_clinic --demo-bookings --rename-legacy-admin`
   - The command adds 12 fictional doctor profiles and times over the next three weeks. It can be rerun to add new dates without duplicating existing slots.
   - `--demo-bookings` adds four fictional patient records and appointments for testing the admin workflow. Omit it if you only want doctors and slots.
   - `--rename-legacy-admin` renames an existing staff account named yassen to admin if the admin username is free; its password and existing relationships stay unchanged. It does not delete accounts.
8. For a fresh database, create an administrator: `python manage.py createsuperuser --username admin`. Enter your own email and password. Skip this if an admin account already exists.
9. Run: `python manage.py runserver`
10. Visit http://127.0.0.1:8000/ in your browser.

## Demonstration

- **Patient:** Register a new account, filter doctors by specialty/name/date, view a profile, choose a time, enter contact details and the visit reason, and submit a request. The appointment is then Pending. Sign in later to review or cancel it.
- **Admin:** Sign out and sign in as admin. The Appointments page shows pending, approved and cancelled requests. Approve or cancel requests. Under Manage clinic, edit doctor profiles, create times, filter the schedule, and edit/delete unused slots. Django administration is available at /admin/.
- Cancelling a request releases its reserved slot. Booked slots and slots with appointment history are protected in the management screens.
- The admin and patient workflows operate on the same MongoDB database. Contact information is embedded in the Appointment document; Doctor, TimeSlot and User are referenced.
- For Task 2, run `mongosh clinic task2_queries.js` after seeding data. It demonstrates CRUD in a separate demo collection, along with the two representative explain queries and the status/created index. Use a test database for the index comparison.
- Run `python manage.py check` for Django's system checks. Run `python manage.py test` with MongoDB available to exercise the appointment workflow.

## Development notes
The project uses local development defaults. For any production deployment set DJANGO_SECRET_KEY, DJANGO_DEBUG=0 and DJANGO_ALLOWED_HOSTS; use authentication and network restrictions for MongoDB. This demonstration is not intended for real patient data or clinical use.

Bootstrap 5.3.3 is included under appointments/static/appointments/vendor/ with its MIT license.
