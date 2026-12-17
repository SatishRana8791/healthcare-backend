# Healthcare Management System Backend

A RESTful backend API for managing users, patients, doctors, and patient-doctor assignments built with **Django**, **Django REST Framework (DRF)**, **SimpleJWT**, and **PostgreSQL**.

## Features

- **JWT Authentication:** Email-based user registration and login using `djangorestframework-simplejwt` (`Bearer` tokens).
- **Patient Management:** Authenticated CRUD for patient records with strict per-user ownership (users can only view, update, or delete patients they created).
- **Doctor Management:** Authenticated directory of doctors with creator/staff protection on updates and deletions.
- **Patient-Doctor Mappings:** Assign doctors to patients, prevent duplicate assignments via database constraints, list mappings, fetch doctors for a specific patient, and remove assignments.
- **Validation & Security:** Password strength checks, phone/age/experience validation, environment-based secrets via `.env`, and automated API tests.

## Project Structure

```text
HealthCare/
├── config/         # Project settings, root URLs, shared validators
├── users/          # Custom email-based User model, register/login views
├── patients/       # Patient model, serializer, ownership-filtered ViewSet
├── doctors/        # Doctor model, serializer, permissions, ViewSet
├── mappings/       # PatientDoctorMapping model, serializer, assignment views
├── .env.example    # Template for required environment variables
├── manage.py
└── requirements.txt
```

## Local Setup

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env` and fill in your values:
   ```env
   SECRET_KEY=your_secret_key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DB_NAME=healthcare_db
   DB_USER=postgres
   DB_PASSWORD=your_postgres_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

4. **Create the PostgreSQL database:**
   ```sql
   CREATE DATABASE healthcare_db;
   ```

5. **Run migrations & start the server:**
   ```powershell
   python manage.py migrate
   python manage.py runserver
   ```

## API Endpoints

All endpoints except `/api/auth/register/`, `/api/auth/login/`, and `/api/auth/token/refresh/` require the header:
`Authorization: Bearer <access_token>`

### 1. Authentication
| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/auth/register/` | Register a user (`name`, `email`, `password`) |
| `POST` | `/api/auth/login/` | Authenticate and receive `access` & `refresh` JWTs |
| `POST` | `/api/auth/token/refresh/` | Refresh an expired access token |

### 2. Patients
| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/patients/` | Create a new patient |
| `GET` | `/api/patients/` | List all patients created by the logged-in user |
| `GET` | `/api/patients/<id>/` | Retrieve a specific patient |
| `PUT` | `/api/patients/<id>/` | Update a specific patient |
| `DELETE` | `/api/patients/<id>/` | Delete a specific patient |

### 3. Doctors
| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/doctors/` | Create a new doctor |
| `GET` | `/api/doctors/` | List all doctors |
| `GET` | `/api/doctors/<id>/` | Retrieve a specific doctor |
| `PUT` | `/api/doctors/<id>/` | Update a doctor (creator or staff only) |
| `DELETE` | `/api/doctors/<id>/` | Delete a doctor (creator or staff only) |

### 4. Patient-Doctor Mappings
| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/mappings/` | Assign a doctor to one of your patients (`patient`, `doctor`, optional `notes`) |
| `GET` | `/api/mappings/` | List all mappings for your patients |
| `GET` | `/api/mappings/<patient_id>/` | Get all doctors assigned to a specific patient |
| `DELETE` | `/api/mappings/<id>/` | Remove a doctor from a patient by mapping ID |

## Running Automated Tests

```powershell
python manage.py test -v 2
```
