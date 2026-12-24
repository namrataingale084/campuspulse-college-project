# CampusPulse | College Event Management System

A complete Django student registration and campus event management project.

## Setup

Requires Python 3.10+ (Django 6 requires Python 3.12+; Django 5.2 supports Python 3.10+).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and use `/manage/` for the custom staff dashboard. Staff accounts created by `createsuperuser` can also use `/django-admin/`.

## Features
- Student signup with college, department, roll number, phone and email; login/logout.
- Event listing, detail pages, venue/date/capacity and image upload.
- Unique student/event registration; capacity checks; confirmation email.
- QR pass and public verification page; personal dashboard.
- Staff event CRUD, participant details, attendance and certificate issuance/revocation.
- Announcement CRUD; student announcement feed; printable participation certificates.
- Responsive layout and CSRF-protected state changes.

## Email configuration
Local default: emails print in the `runserver` terminal. To send real mail set environment variables:
`EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`, `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`, `EMAIL_USE_TLS`.
Use an SMTP provider's application credentials. Do not commit passwords.

## Important deployment notes
- Set `DJANGO_SECRET_KEY` to a long random secret, `DJANGO_DEBUG=0`, and `DJANGO_ALLOWED_HOSTS` to your real domain.
- Configure HTTPS, secure cookies, production static/media hosting, backups, and a production database (e.g. PostgreSQL).
- QR verification URLs require an authenticated staff account to view student identity.
- Printable certificates are HTML, saved to PDF via the browser print dialog, not a server-generated PDF attachment.
- Sample campus events can be loaded with `python manage.py seed_events`. Replace the sample event details and upload real event photographs through the admin dashboard.
