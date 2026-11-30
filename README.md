# Smart Roster Management System

A web-based workforce scheduling application designed to simplify employee allocation, shift planning, availability management, and roster administration across multiple brands, processes, and teams.

## Overview

Managing employee schedules across multiple brands and business processes can become complex when employees have different assignments, weekly offs, leave requests, and availability.

The **Smart Roster Management System** aims to automate workforce scheduling while ensuring adequate staffing, minimizing scheduling conflicts, and providing administrators with better visibility into employee allocation.

The system is being developed with a React frontend, FastAPI backend, and PostgreSQL database.

## Problem Statement

Organizations managing multiple brands and operational processes often face challenges such as:

- Manual preparation of monthly employee rosters.
- Maintaining minimum staffing requirements for different processes.
- Managing employee assignments across multiple brands.
- Handling weekly offs, leave requests, and availability.
- Identifying double bookings and staffing shortages.
- Updating rosters when employee availability changes.

This project aims to address these challenges through a centralized roster management platform.

## Key Features

### Implemented / Developed

- Employee management with CRUD operations.
- Brand and process management.
- Pod creation and management.
- Employee-to-brand and process assignments.
- Employee availability management.
- Leave request submission and approval/rejection.
- Weekly off management.
- Operating calendar configuration.
- Public holiday management.
- Calendar override configuration.
- REST API backend using FastAPI.
- PostgreSQL database integration using Supabase.

### Planned / In Progress

- Automated monthly roster generation.
- Minimum staffing validation.
- Conflict detection and resolution.
- Company, pod, brand, process, and employee-specific roster views.
- Manual roster editing with revalidation.
- Fair distribution of weekly offs.
- Alternative roster suggestions.
- Roster approval workflow.
- Exporting finalized rosters.

*Feature status should be updated as each module is completed and tested.*

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript |
| Build Tool | Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL |
| Database Hosting | Supabase |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Scheduling Optimization | Google OR-Tools (installed; integration to be completed/verified) |
| API Testing | FastAPI Swagger UI |

## System Architecture

```mermaid
flowchart TD
    A[Administrator] --> B[React Frontend]
    B --> C[FastAPI REST API]
    C --> D[SQLAlchemy ORM]
    D --> E[(Supabase PostgreSQL)]
    C --> F[Business Logic and Validation]
    F --> G[Scheduling Engine - Planned]
    G --> C
    C --> B
```

## Application Workflow

```mermaid
flowchart TD
    A[Admin Login / Dashboard] --> B[Create Pods]
    B --> C[Register Employees]
    C --> D[Create Brands and Processes]
    D --> E[Assign Employees]
    E --> F[Configure Availability and Weekly Offs]
    F --> G[Manage Leave Requests]
    G --> H[Configure Operating Calendars]
    H --> I[Generate Monthly Roster - Planned]
    I --> J[Validate Staffing and Conflicts - Planned]
    J --> K[Review and Edit Roster - Planned]
    K --> L[Publish Final Roster - Planned]
```

## Database Design

The application uses PostgreSQL through Supabase.

The main database entities include:

| Entity | Purpose |
|---|---|
| Pod | Stores team or pod information. |
| Employee | Stores employee details and pod association. |
| Brand | Stores the brands managed by the organization. |
| Process | Stores operational processes. |
| EmployeeAssignment | Maps employees to brands and processes. |
| EmployeeAvailability | Stores employee availability and preferred days off. |
| LeaveRequest | Stores employee leave requests and their approval status. |
| WeeklyOff | Stores recurring weekly off configurations. |
| OperatingCalendar | Defines working days and minimum staffing requirements. |
| PublicHoliday | Stores public holiday information. |
| CalendarOverride | Stores date-specific operating calendar changes. |

### Important Relationships

- A pod can contain multiple employees.
- An employee can have multiple brand and process assignments.
- A brand can be associated with multiple processes.
- Employee availability is maintained date-wise.
- Leave requests are associated with individual employees.
- Operating calendar rules define staffing requirements for specific days.

## Scheduling Logic

The intended scheduling engine will consider the following constraints:

### Hard Constraints

These must be satisfied when generating a roster:

- Employees must have valid assignments.
- Employees cannot be scheduled on approved leave.
- Employees cannot be scheduled on configured weekly offs.
- Employees cannot be assigned to overlapping shifts or conflicting schedules.
- Minimum staffing requirements must be met on working days.
- Public holidays and calendar overrides must be respected.

### Soft Constraints

These are preferences that the scheduling engine should try to satisfy:

- Employee preferred days off.
- Fair distribution of weekly offs.
- Balanced employee workload.
- Employee scheduling preferences.

The scheduling optimization component is intended to use Google OR-Tools CP-SAT.

*The complete scheduling engine and constraint handling are still under development.*

## Project Structure

```text
smart-roster-system/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── utils/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── services/
│   │   ├── components/
│   │   └── App.tsx
│   ├── public/
│   ├── package.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

*This is the intended structure; update it if your actual folders differ.*

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Node.js and npm
- Supabase account
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/manasi192005/smart-roaster-system.git

cd smart-roaster-system
```

### 2. Backend Setup

Navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference.

Configure:

```env
DATABASE_URL=postgresql+psycopg://USERNAME:PASSWORD@HOST:PORT/DATABASE
FRONTEND_URL=http://localhost:5173
```

Use your own Supabase connection details. Never commit real credentials.

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file using `.env.example`:

```env
VITE_API_URL=http://localhost:8000
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Modules

The backend exposes REST API endpoints for managing the application's resources.

| Module | Functionality |
|---|---|
| Employees | Employee CRUD operations |
| Brands | Brand CRUD operations |
| Processes | Process CRUD operations |
| Pods | Pod management |
| Assignments | Employee-brand-process mapping |
| Availability | Date-wise availability |
| Leaves | Leave submission and approval |
| Weekly Offs | Weekly off configuration |
| Calendar | Operating rules, holidays, and overrides |

For the complete endpoint list and request/response schemas, visit:

`http://127.0.0.1:8000/docs`

## Database Configuration

The project uses Supabase PostgreSQL as its database.

SQLAlchemy is used for database interaction and ORM-based model management.

Database credentials are configured through environment variables and must not be committed to the repository.

## Testing

Backend API testing can be performed using FastAPI Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Recommended validation scenarios include:

- Creating and retrieving employees.
- Creating brands and processes.
- Assigning employees to processes.
- Managing employee availability.
- Submitting and approving leave requests.
- Configuring weekly offs.
- Creating operating calendar rules.
- Adding public holidays and date-specific overrides.
- Testing invalid and duplicate assignments.

Automated tests for all modules and scheduling scenarios should be added as development progresses.

## Screenshots

Screenshots of the application will be added here as frontend modules are completed.

Suggested screenshots:

1. Dashboard
2. Employee Management
3. Brand and Process Management
4. Pod Management
5. Employee Assignments
6. Leave and Availability Management
7. Operating Calendar
8. Monthly Roster
9. Conflict Detection

## Future Enhancements

- Automated monthly roster generation using constraint optimization.
- Advanced conflict detection and resolution.
- Fairness-based scheduling.
- Employee preference-based allocation.
- Alternative roster generation.
- Admin approval and publishing workflow.
- Roster export to Excel and PDF.
- Email and notification integration.
- Deployment with cloud-hosted frontend, backend, and database.

## Author

**Manasi Ghalsasi**

AI / ML and Software Development Enthusiast

GitHub: [@manasi192005](https://github.com/manasi192005)

---

*Smart Roster Management System — A workforce scheduling and optimization project.*
