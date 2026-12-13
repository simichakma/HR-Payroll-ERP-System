# HR & Payroll — ERP System 👥

An **HR & Payroll management module** built with **Python & Django**, part of a multi-module ERP system (Diagnosis, Hotel, HR & Payroll, Pharmacy, Bank Bima).

It manages the **complete employee profile** and the **monthly salary process** — salary setup → payroll middleware → salary sheet → salary slip and PDF report.

---

## ✨ Features

### 🧑‍💼 Employee Information
- **Personal details** with photo (auto Employee ID)
- **Organization details** (company, division, joining info)
- **Department** and **Designation** setup
- **Education** details (multiple records per employee)
- **Experience** details
- **Training** details

### 📋 Employee Report (360° profile)
- One page showing an employee's personal, education, experience and training info
- Add / edit / remove education, experience and training directly from the report

### 💵 Salary Setup
- Set salary heads per employee (basic, house rent, medical, allowances, deductions …)
- Employee search and salary-head search
- Duplicate check (same head cannot be added twice)

### ⚙️ Payroll Middleware
- Import salary setup into a monthly working table
- Adjust a month's values before finalizing
- Duplicate check, then **save to salary sheet**

### 📑 Salary Sheet
- Monthly salary sheet by **month & year**
- Preview, save, edit, update, delete
- **Salary slip** preview per employee
- **Salary sheet PDF report**

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, Django 4.2 |
| Database | MySQL / MariaDB (raw SQL with `connection.cursor()`) |
| Frontend | HTML, Bootstrap 5, jQuery, AJAX |
| PDF | ReportLab |
| Image | Pillow (employee photo) |

---

## 📂 Main Apps for this Module

| App | Purpose |
|---|---|
| `employee_personal_details` | Personal info & photo |
| `employee_organization_details` | Organization / joining info |
| `employee_departments` | Departments |
| `employee_designations` | Designations |
| `employee_education_details` | Education records |
| `employee_experience_details` | Experience records |
| `employee_training_details` | Training records |
| `employee_report` | Full employee profile report |
| `employee_salary_setup` | Salary heads per employee |
| `employee_middleware_setup` | Monthly payroll working table |
| `employee_salary_sheet` | Monthly salary sheet, slip, PDF |

### Main Database Tables
`employee__personal__details`, `employee__organization__details`, `employee__departments`, `employee__designations`, `employee__education__details`, `employee__experience__details`, `employee__training__details`, `employee__payroll__setups`, `employee__payroll__middlewires`, `employee__payroll__salary__sheet`

---

## 🔗 Main URLs

| Page | URL |
|---|---|
| Employee personal details | `/employee-personal-details/add/` |
| Organization details | `/add-employee-organization/` |
| Departments | `/add-employee-department/` |
| Designations | `/add-employee-designation/` |
| Education | `/employee-education-details/` |
| Experience | `/employee-experience/add-experience/` |
| Training | `/employee-training-details/` |
| Employee report | `/employee-report/` |
| Salary setup | `/salary-setup/` |
| Payroll middleware | `/salary-middleware/` |
| Salary sheet | `/salary-sheet/` |

---

## ⚙️ Installation

### 1. Clone the project
```bash
git clone https://github.com/Tajuddin20424/<repository-name>.git
cd <repository-name>
```

### 2. Create a virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux / macOS
```

### 3. Install packages
```bash
pip install -r requirements.txt
```

### 4. Database
1. Start **MySQL** (XAMPP / MariaDB).
2. Create a database named `team_solutions_merged_new10`.
3. Import the SQL file into it (phpMyAdmin → Import).
4. Check the connection in `erp_core/settings.py` (`NAME`, `USER`, `PASSWORD`, `HOST`).

### 5. Run
```bash
python manage.py runserver
```
Open **http://127.0.0.1:8000/salary-sheet/**

---

##  Payroll Workflow

```
Employee Personal ─► Organization ─► Department / Designation
        │
        ├─► Education / Experience / Training ─► Employee Report
        │
        ▼
  Salary Setup (heads per employee)
        │
        ▼
  Payroll Middleware (import → adjust for the month)
        │
        ▼
  Salary Sheet (month + year) ─► Salary Slip ─► PDF Report
