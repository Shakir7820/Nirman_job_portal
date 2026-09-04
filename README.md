# 🏗️ Nirman Job Portal

Nirman Job Portal is a web-based job management platform designed to connect
workers/job seekers with employers or property owners.

The platform provides a simple and organized system for posting jobs,
searching for suitable workers, applying for jobs, and managing applications.

---

## 📌 Project Overview

Nirman Job Portal is developed as a Full Stack Web Development project.

The system provides separate functionality for:

- 👷 Workers
- 🏠 Owners / Employers
- 👨‍💼 Administrators

It helps manage the complete job process from job posting to application
and hiring.

---

## 🚀 Features

### 👷 Worker

- Worker Registration
- Worker Login
- Worker Profile
- View Available Jobs
- Search Jobs
- View Job Details
- Apply for Jobs
- View Application Status
- View Hired Jobs

### 🏠 Owner / Employer

- Owner Registration
- Owner Login
- Owner Profile
- Post New Jobs
- Manage Posted Jobs
- View Available Workers
- View Worker Profiles
- View Job Applications
- Accept/Reject Applications
- Hire Workers

### 👨‍💼 Admin Panel

- Admin Login
- Dashboard
- Manage Workers
- Manage Owners
- Manage Jobs
- Manage Job Applications
- View Portal Activities
- Manage User Information

---

## 🛠️ Technologies Used

### Backend
- Python
- Flask
- Flask Blueprints

### Frontend
- HTML5
- CSS3
- JavaScript

### Database
- MySQL

### Development Tools
- Visual Studio Code
- Git
- GitHub

---

## 🏛️ Project Structure

```text
Nirman_job_portal/
│
├── app.py
├── database.py
│
├── blueprints/
│   ├── AdminCRM_main.py
│   ├── Admin_workerlist.py
│   ├── Admin_ownerlist.py
│   ├── Admin_jobcountlist.py
│   ├── Admin_applicationjoblist.py
│   └── ...
│
├── templates/
│   ├── owner_*.html
│   ├── worker_*.html
│   ├── admin_*.html
│   └── ...
│
├── static/
│   ├── css/
│   ├── js/
│   └── uploads/
│
└── .gitignore
