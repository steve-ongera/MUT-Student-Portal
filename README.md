# MUT Student Portal

A Django-based student information portal for Murang'a University of Technology.

## Features
- **Login** — Registration number + password authentication
- **Dashboard** — Fee balance, unit summary, recent grades & transactions
- **Profile** — View & edit personal info, upload photo
- **Results / Grades** — Semester-grouped grade tables with score bars
- **Fees Statement** — Full transaction history matching the MUT portal style

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Apply migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Seed demo data (matches the source portal)
```bash
python manage.py seed_data
```

### 4. (Optional) Create superuser for admin panel
```bash
python manage.py createsuperuser
```
> Note: When prompted for username, enter a registration number (e.g. `ADMIN/001/2024`)

### 5. Run the server
```bash
python manage.py runserver
```

### 6. Open in browser
```
http://127.0.0.1:8000/login/
```

## Demo Credentials
| Field | Value |
|---|---|
| Registration No. | `SC211/0530/2022` |
| Password | `123456` |

## Project Structure
```
mut_portal/
├── config/
│   ├── settings.py       # Django settings
│   ├── urls.py           # Root URL config
│   └── wsgi.py
├── portal/
│   ├── models.py         # Student, Grade, FeeTransaction, etc.
│   ├── views.py          # Function-based views
│   ├── urls.py           # App URL patterns
│   ├── admin.py          # Django admin registration
│   ├── templates/portal/
│   │   ├── base.html     # Layout: navbar + sidenav
│   │   ├── login.html    # Login page
│   │   ├── dashboard.html
│   │   ├── profile.html
│   │   ├── grades.html
│   │   └── fees.html
│   └── management/commands/
│       └── seed_data.py  # Demo data seeder
├── manage.py
└── requirements.txt
```

## Models
- **School** → **Department** → **Programme** → **Unit**
- **Student** (custom AbstractBaseUser, login via `reg_no`)
- **Grade** (linked to Student + Unit, auto-computes letter grade)
- **FeeTransaction** (debit/credit with running balance)