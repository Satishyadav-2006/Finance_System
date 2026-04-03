# Python Based Finance System Backend

A simple, clean, and beginner-friendly financial backend system built with Python, Flask, and SQLite.

## Project Structure

* `app.py`: The main Flask application containing the core API routing, logic and error handling.
* `database.py`: Handles database connections and data table creation.
* `requirements.txt`: Lists project dependencies.
* `finance.db`: Auto-generated SQLite database (appears when you run the application).

## Setup & Running the Project

1. **Install dependencies:**
   Make sure you have Python installed. Run this command to install Flask:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   Start the backend server by executing:
   ```bash
   python app.py
   ```
   *The server will start locally at `http://127.0.0.1:5000`*

## API Endpoints List

**Important Note on Roles:**
You must provide a `?role=` query parameter to each request based on the requirement.
* `role=admin`: Allows using ALL endpoints (GET, POST, PUT, DELETE).
* `role=viewer`: Allows using ONLY GET endpoints (`/records` and `/summary`).

---

### 1. Add Record (Create)
**URL:** `/add?role=admin`  
**Method:** `POST`  
**Description:** Adds a new financial record.  
**Example Request Body (JSON):**
```json
{
    "amount": 1000.50,
    "type": "income",
    "category": "freelance",
    "date": "2026-04-03",
    "note": "Payment for web development project"
}
```

### 2. View All Records (Read & Filter)
**URL:** `/records?role=viewer` (or `role=admin`)  
**Method:** `GET`  
**Description:** Fetches all records. You can filter by `type` or `category`.  
**Example Filters:**
* `/records?role=viewer&type=income`
* `/records?role=viewer&category=food`

### 3. Update Record (Update)
**URL:** `/update/<id>?role=admin`  
**Method:** `PUT`  
**Description:** Updates an existing record by providing the record's ID in the URL.  
**Example Request Body (JSON):**
```json
{
    "amount": 1200.00
}
```

### 4. Delete Record (Delete)
**URL:** `/delete/<id>?role=admin`  
**Method:** `DELETE`  
**Description:** Deletes a specific record based on the ID.  

### 5. Summary Dashboard
**URL:** `/summary?role=viewer` (or `role=admin`)  
**Method:** `GET`  
**Description:** Returns the total income, total expense, and current balance.  
**Example Response:**
```json
{
    "total_income": 1000.50,
    "total_expense": 200.00,
    "current_balance": 800.50
}
```
