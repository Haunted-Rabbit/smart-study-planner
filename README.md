# 🧠 Smart Study Planner (Full-Stack AI)

A modern, full-stack web application designed to help students track their study progress and receive AI-driven priority suggestions based on deadlines and difficulty levels.

## 🚀 Features
- **User Authentication:** Secure Login/Register with password hashing (Bcrypt).
- **AI-Powered Suggestions:** A weighted priority algorithm that calculates study urgency based on hours remaining, deadlines, and subject difficulty.
- **Progress Tracking:** Interactive dashboard with real-time progress bars for each subject.
- **Session Logging:** Ability to log study hours and update progress instantly.
- **Modular Architecture:** Clean backend structure using Flask Blueprints and SQLAlchemy ORM.

## 🛠️ Tech Stack
- **Frontend:** React.js, CSS3 (Glassmorphism), Axios.
- **Backend:** Python, Flask, Flask-SQLAlchemy (ORM).
- **Database:** MySQL (XAMPP / phpMyAdmin).
- **Security:** Flask-Bcrypt for password encryption.

## 📁 Project Structure
- `/backend`: Flask API, Database Models, and Route Blueprints.
- `/frontend`: React components, services, and state management.

## ⚙️ How to Run
1. **Backend:**
   - Navigate to `/backend`, activate `venv`, and run `python -m backend.app`.
2. **Frontend:**
   - Navigate to `/frontend` and run `npm start`.
3. **Database:**
   - Ensure MySQL is running via XAMPP and a database named `smart_study_planner` exists.

---
**Developed by Muhammad Awais