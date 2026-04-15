# 💊 MediCore - Pharmacy Management System

A comprehensive, full-stack pharmacy management system built with FastAPI (Python) and React.js. Designed for efficient pharmacy operations with role-based access control for Admin and Pharmacist users.

## ✨ Features

### Authentication & Security
- 🔐 JWT-based secure authentication
- 👤 Role-based access control (Admin / Pharmacist)
- 🛡️ Protected API routes and frontend pages

### Medicine Management
- 📦 Complete CRUD operations
- 🏷️ Category and location tracking
- ⚠️ Low-stock alerts (≤50 units)
- 🔍 Search and filter capabilities

### Inventory & Purchases
- 📊 Real-time stock tracking
- 📅 Expiry date monitoring
- 🔔 Expiring soon notifications (6 months)
- 📝 Purchase history with supplier info

### Sales & Billing
- 🛒 Point-of-sale interface
- 🧾 Invoice generation
- 📈 Automatic stock updates
- 💰 Transaction history

### Reports (Admin Only)
- 📊 Sales reports with date filters
- 📦 Inventory valuation reports
- ⏰ Expiry reports
- 📈 Dashboard statistics

---

## 🛠️ Technology Stack

### Backend
| Technology | Purpose |
|------------|---------|
| Python 3.9+ | Programming Language |
| FastAPI | Web Framework |
| SQLAlchemy | ORM |
| PyMySQL | MySQL Connector |
| Pydantic | Data Validation |
| python-jose | JWT Authentication |
| passlib + bcrypt | Password Hashing |
| Uvicorn | ASGI Server |

### Frontend
| Technology | Purpose |
|------------|---------|
| React 18 | UI Framework |
| Vite | Build Tool |
| React Router | Navigation |
| Axios | API Communication |
| CSS3 | Styling (No framework) |

### Database
| Technology | Purpose |
|------------|---------|
| MySQL 8.0 | Relational Database |
| Triggers | Automatic stock updates |
| Stored Procedures | Complex queries |

---

## 📁 Project Structure

```
medicore/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── database.py          # Database configuration
│   │   ├── auth/                # JWT authentication
│   │   │   ├── jwt.py
│   │   │   ├── utils.py
│   │   │   └── dependencies.py
│   │   ├── models/              # SQLAlchemy models
│   │   │   ├── employee.py
│   │   │   ├── medicine.py
│   │   │   ├── sale.py
│   │   │   └── ...
│   │   ├── schemas/             # Pydantic schemas
│   │   │   ├── auth.py
│   │   │   ├── medicine.py
│   │   │   └── ...
│   │   ├── routes/              # API routes
│   │   │   ├── auth.py
│   │   │   ├── medicines.py
│   │   │   ├── sales.py
│   │   │   └── ...
│   │   └── core/
│   │       └── config.py        # Environment settings
│   ├── .env                     # Environment variables
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/          # Reusable components
│   │   │   ├── Navbar.jsx
│   │   │   └── ProtectedRoute.jsx
│   │   ├── context/
│   │   │   └── AuthContext.jsx  # Authentication state
│   │   ├── pages/               # Page components
│   │   │   ├── Login.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Medicines.jsx
│   │   │   ├── Sales.jsx
│   │   │   └── ...
│   │   ├── services/
│   │   │   └── api.js           # Axios API client
│   │   └── App.jsx
│   └── package.json
│
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Node.js 18 or higher
- MySQL 8.0 (running on localhost:3306)

### 1️⃣ Database Setup

Run the provided SQL script to create the `pharmacy` database:

```sql
-- Execute in MySQL Workbench or mysql CLI
SOURCE path/to/pharmacy_schema.sql;
```

Or manually create the database and run the schema provided by the user.

### 2️⃣ Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn app.main:app --reload --port 8000
```

The backend will be available at: **http://localhost:8000**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 3️⃣ Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: **http://localhost:5173**

---

## 🔑 Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | admin | password |
| Pharmacist | varshini | pass7 |
| Pharmacist | anita | pass2 |
| Pharmacist | daniel | pass3 |

---

## 📡 API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Get current user |

### Users (Admin Only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/users` | List all users |
| POST | `/api/users` | Create user |
| PUT | `/api/users/{id}` | Update user |
| DELETE | `/api/users/{id}` | Revoke access |

### Medicines
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/medicines` | List medicines |
| GET | `/api/medicines/low-stock` | Low stock alerts |
| POST | `/api/medicines` | Create medicine |
| PUT | `/api/medicines/{id}` | Update medicine |
| DELETE | `/api/medicines/{id}` | Delete medicine |

### Sales
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/sales` | List sales |
| POST | `/api/sales` | Create sale |
| GET | `/api/sales/{id}/invoice` | Get invoice |

### Reports (Admin Only)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/reports/dashboard` | Dashboard stats |
| GET | `/api/reports/sales` | Sales report |
| GET | `/api/reports/inventory` | Inventory report |
| GET | `/api/reports/expiry` | Expiry report |

---

## 🧪 Testing

### API Testing with Swagger
1. Start the backend server
2. Navigate to http://localhost:8000/docs
3. Click "Authorize" and login with credentials
4. Test any endpoint directly from the UI

### Frontend Testing
1. Start both backend and frontend
2. Open http://localhost:5173
3. Login with provided credentials
4. Navigate through all features

---

## 📝 Environment Variables

Backend `.env` file:
```env
DATABASE_URL=mysql+pymysql://root:password@localhost:3306/pharmacy
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480
FRONTEND_URL=http://localhost:5173
```

---

## 🎯 User Workflows

### Admin Workflow
1. Login with admin credentials
2. View dashboard with all statistics
3. Manage pharmacist accounts (Users page)
4. View comprehensive reports
5. Manage medicines and inventory

### Pharmacist Workflow
1. Login with pharmacist credentials
2. View personal dashboard
3. Process sales and create invoices
4. Manage medicine inventory
5. View stock and expiry alerts

---

## 📄 License

This project is for educational purposes.

---

## 👨‍💻 Author

Built with ❤️ for academic demonstration and real-world pharmacy management.
