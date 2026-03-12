# Task Management (Admin + Employee)

## Features
- Two user types: Administrator and Employee
- Admin: create employees (email credentials), CRUD tasks, assign tasks, dashboard charts, reports
- Employee: login, start/stop task timer, mark tasks done
- Tracks time spent per task via work sessions

## Setup (Windows / PowerShell)
```powershell
cd C:\Working\python_project
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python manage.py createsuperuser
.\.venv\Scripts\python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## MySQL config (optional)
By default it uses SQLite. To use MySQL, set env vars before running migrations:

```powershell
$env:DB_ENGINE="mysql"
$env:DB_NAME="task_db"
$env:DB_USER="root"
$env:DB_PASSWORD="your_password"
$env:DB_HOST="127.0.0.1"
$env:DB_PORT="3306"
.\.venv\Scripts\python manage.py migrate
```

## Email
Default email backend is console (emails print to runserver logs). For SMTP:
```powershell
$env:EMAIL_HOST="smtp.example.com"
$env:EMAIL_PORT="587"
$env:EMAIL_HOST_USER="user@example.com"
$env:EMAIL_HOST_PASSWORD="app_password"
$env:EMAIL_USE_TLS="1"
```

