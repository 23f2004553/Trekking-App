# Project Report: Trekking Management Application

**Course:** Modern Application Development I (MAD-I)  
**Project Title:** Trekking Management Application  

---

## 1. Student Details

| Field | Details |
| :--- | :--- |
| **Student Name** | [Your Full Name] |
| **Roll No. / Student ID** | [23f2004553 / Your Student ID] |
| **Email Address** | [Your Student Email] |
| **Course Code** | MAD1 / CS2003 |
| **GitHub Repository** | https://github.com/23f2004553/Trekking-App-MAD1 |

---

## 2. Project Details & Problem Approach

### 2.1 Problem Statement
Trekking organizations often struggle to efficiently coordinate trekking activities, trek staff assignments, trekker registrations, and booking records. Manual coordination via spreadsheets or phone calls often results in overbooking, lack of real-time trek status tracking, and inefficient approval processes.

The **Trekking Management Application** provides a role-based web application allowing three distinct user roles:
1. **Admin (Superuser):** Manages treks, approves and assigns staff, monitors all user registrations and bookings, and oversees system statistics.
2. **Trek Staff:** Manages assigned treks, updates slot availability and trek status (`Open`, `Closed`, `Started`, `Completed`), and oversees participant lists.
3. **User (Trekker):** Explores open treks, searches and filters treks by location and difficulty, books available slots, tracks booking history, and cancels active reservations.

### 2.2 Approach to Problem Statement
The application was designed using a modular Model-View-Controller (MVC) pattern powered by Flask and SQLAlchemy:
- **Database First Design:** Designed relational tables for `User`, `StaffProfile`, `Trek`, and `Booking` with foreign key constraints, cascading rules, and relational integrity.
- **Role-Based Access Control (RBAC):** Built custom role decorators (`@admin_required`, `@staff_required`, `@trekker_required`) integrated with `Flask-Login` session protection.
- **Business Logic Enforcements:** Implemented server-side checks for overbooking prevention, duplicate booking validation, staff registration approval workflows, and automatic slot restoration upon cancellation.
- **RESTful Architecture:** Provided JSON API endpoints for external integrations and frontend dashboard chart rendering using Chart.js.

---

## 3. Frameworks and Libraries Used

| Technology / Library | Purpose |
| :--- | :--- |
| **Python 3.11** | Core Backend Runtime Language |
| **Flask (v3.1.3)** | Web Application Framework |
| **Flask-SQLAlchemy (v3.1.1)** | Object-Relational Mapping (ORM) and SQLite Database Abstraction |
| **Flask-Login (v0.6.3)** | User Session Management and Authentication |
| **Werkzeug (v3.1.6)** | Password Hashing (`generate_password_hash`, `check_password_hash`) |
| **Jinja2 (v3.1.4)** | Server-side Templating Engine |
| **Bootstrap (v5.3.0)** | Responsive User Interface Framework & Layout Grid |
| **Bootstrap Icons (v1.11.0)** | UI Iconography |
| **Chart.js** | Interactive Data Visualization on Admin Dashboard |
| **SQLite 3** | Lightweight Relational Database Engine |

---

## 4. Entity-Relationship (ER) Diagram & Database Schema

### 4.1 ER Diagram (Mermaid Visualization)

```mermaid
erDiagram
    USER ||--o| STAFF_PROFILE : "has profile (1:1)"
    USER ||--o{ BOOKING : "places (1:N)"
    STAFF_PROFILE ||--o{ TREK : "manages (1:N)"
    TREK ||--o{ BOOKING : "has (1:N)"

    USER {
        int id PK
        string username
        string email
        string password_hash
        string role
        string status
        datetime created_at
    }

    STAFF_PROFILE {
        int id PK
        int user_id FK
        string name
        string contact_details
        string status
    }

    TREK {
        int id PK
        string name
        string location
        string difficulty
        int duration
        int available_slots
        int total_slots
        int assigned_staff_id FK
        string status
        date start_date
        date end_date
    }

    BOOKING {
        int id PK
        int user_id FK
        int trek_id FK
        datetime booking_date
        string status
        string payment_status
    }
```

### 4.2 Database Tables & Relations Description
1. **`User` Table:** Primary authentication model. Contains `role` (`admin`, `staff`, `trekker`) and `status` (`active`, `pending`, `blacklisted`). Has a 1-to-1 relationship with `StaffProfile` and 1-to-N relationship with `Booking`.
2. **`StaffProfile` Table:** Stores staff profile details and approval status (`pending`, `approved`, `blacklisted`). Linked to `User` via foreign key `user_id`.
3. **`Trek` Table:** Stores trek details, capacity slots, schedule dates, difficulty level (`Easy`, `Moderate`, `Hard`), and trek status (`Pending`, `Approved`, `Open`, `Closed`, `Completed`). Linked to assigned `StaffProfile` via `assigned_staff_id`.
4. **`Booking` Table:** Captures reservations made by trekkers. Stores reservation date, status (`Booked`, `Cancelled`, `Completed`), and payment status (`Paid`). Linked to `User` via `user_id` and `Trek` via `trek_id`.

---

## 5. API Resource Endpoints

The application exposes RESTful JSON endpoints under the `/api` route prefix:

| Endpoint | HTTP Method | Description |
| :--- | :--- | :--- |
| `/api/treks` | `GET` | Retrieve list of all treks with available slots and status |
| `/api/treks` | `POST` | Create a new trek record via JSON payload |
| `/api/treks/<id>` | `GET` | Retrieve detailed information for a specific trek |
| `/api/treks/<id>` | `PUT` | Update details of an existing trek |
| `/api/treks/<id>` | `DELETE` | Remove a trek from the system |
| `/api/bookings` | `GET` | Fetch all historical and active booking records |
| `/api/users` | `GET` | List all registered users and staff accounts |
| `/api/stats` | `GET` | Summary statistics (total treks, trekkers, staff, bookings, and trek difficulty distribution) |

---

## 6. AI / LLM Declaration

| Question | Declaration |
| :--- | :--- |
| **Was AI/LLM used in this project?** | Yes |
| **Extent of AI/LLM Usage** | AI was utilized as a coding assistant for initial architecture structuring, refining Jinja2 templates, establishing modular Flask route blueprints, generating RESTful API route templates, and verifying code compliance. |
| **Student Understanding Statement** | All code logic, database relationships, security controls, and Flask controller routes have been thoroughly reviewed, understood, and tested by the student. The student is fully capable of explaining and modifying any component of this codebase during the viva presentation. |

---

## 7. Video Presentation Details

- **Presentation Video Link:** `[Insert Google Drive Link Here - Ensure access is set to 'Anyone with the link']`
- **Video Duration:** 3 - 5 Minutes
- **Video Outline:**
  1. Introduction & Overview (30s)
  2. Problem Approach & Architecture (30s)
  3. Feature Walkthrough: Admin, Staff, & Trekker Portals (90s)
  4. API & Visualization Demonstration (30s)
