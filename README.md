# Library Management Web Application

## Overview
This is a Flask-based Library Management System with **JWT authentication** and **role-based access control**.  
The application supports two user roles:

- **Admin**: Add and view books
- **Member**: View, borrow, and return books

Authentication is handled using **JWT stored in HTTP-only cookies**, and data is stored in **SQLite**.

---

## How to Run the Application

### 1. Create Virtual Environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the App
```bash
python app.py
```

### 4. Open in Browser
```
http://127.0.0.1:5000
```

---

## Default Admin Credentials
- **Username:** admin  
- **Password:** admin123
