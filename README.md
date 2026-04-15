# 🌍 Travel Planner API

A RESTful backend service built with FastAPI designed to help travelers plan their trips, discover artworks from the Art Institute of Chicago, and manage their visit checklists.

## 🚀 Features

### Project Management
* CRUD Operations: Create, Read, Update, and Delete travel projects.
* Smart Deletion: Projects cannot be deleted if any associated place has already been marked as "visited."
* Auto-Completion: A project is automatically considered completed when all its places are marked as visited.

### Place Management
* Third-Party Integration: Fetches and validates places using the Art Institute of Chicago API.
* Bulk Creation: Ability to create a project and attach multiple places in a single request.
* Business Constraints: 
    - Minimum 1 place, maximum 10 places per project.
    - Prevents duplicate external places within the same project.
* Personalization: Add/update notes for each place and toggle "visited" status.

---

## 🛠 Tech Stack

* Framework: FastAPI
* Database: SQLite (SQLAlchemy ORM)
* Validation: Pydantic models
* HTTP Client: requests (for external API calls)

---

## 📂 Project Structure

TravelPlanner/
├── app/
│   ├── database.py   # Database connection and session configuration
│   ├── models.py     # SQLAlchemy database models
│   ├── schemas.py    # Pydantic schemas (Request/Response validation)
│   ├── crud.py       # CRUD logic and business rules
│   └── main.py       # FastAPI application and API routes
├── postman_collection.json # Ready-to-use API tests
├── requirements.txt  # Project dependencies
├── .gitignore        # Python/Bytecode/SQLite ignore rules
└── README.md         # Documentation

---

## ⚙️ Setup & Installation

1. Clone the repository:
   git clone https://github.com/yourusername/TravelPlanner.git
   cd TravelPlanner

2. Create a virtual environment:
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

3. Install dependencies:
   pip install -r requirements.txt

4. Run the application:
   uvicorn app.main:app --reload

---

## 📖 API Documentation

Once the server is running, you can access the interactive documentation:
* Swagger UI: http://127.0.0.1:8000/docs
* ReDoc: http://127.0.0.1:8000/redoc

### Key Endpoints
* POST /projects/ - Create a project (optionally with places).
* GET /projects/ - List all projects.
* GET /projects/{id} - Get project details and place list.
* DELETE /projects/{id} - Delete project (if no places are visited).
* POST /projects/{id}/places/ - Add an external place to a project.
* PATCH /projects/{id}/places/{place_id} - Update notes or mark as visited.

---

## 🧪 Testing with Postman
A postman_collection.json file is included in the root directory. You can import this into Postman to quickly test all available endpoints and business logic.

---

## 💡 Implementation Notes
* API Validation: Every time a place is added, the system performs a real-time request to the Art Institute API to ensure the ID is valid.
* Data Integrity: Custom logic in crud.py ensures that a project's "completed" status is dynamically handled based on the "visited" status of its places.