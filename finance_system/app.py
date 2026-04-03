from flask import Flask, request, jsonify
from database import get_db_connection, init_db

app = Flask(__name__)

# Initialize the database when the application starts
init_db()

# --- Helper Function for Roles ---
def is_admin():
    """
    Checks if the user has admin role from query parameters.
    Example: ?role=admin
    """
    return request.args.get('role') == 'admin'

# ==========================================
# 1. Add Record API
# Endpoint: POST /add?role=admin
# ==========================================
@app.route('/add', methods=['POST'])
def add_record():
    # Only admin can add records
    if not is_admin():
        return jsonify({"error": "Unauthorized. Admin role required to add records."}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid data format. Please send JSON."}), 400

    amount = data.get('amount')
    record_type = data.get('type')
    category = data.get('category')
    date = data.get('date')
    note = data.get('note', '')

    # Validation
    if amount is None or amount <= 0:
        return jsonify({"error": "Amount must be a positive number."}), 400
    if record_type not in ['income', 'expense']:
        return jsonify({"error": "Type must be exactly 'income' or 'expense'."}), 400
    if not category or not date:
        return jsonify({"error": "Category and date are required fields."}), 400

    # Insert into Database
    try:
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO records (amount, type, category, date, note) VALUES (?, ?, ?, ?, ?)',
            (amount, record_type, category, date, note)
        )
        conn.commit()
        conn.close()
        return jsonify({"message": "Record added successfully!"}), 201
    except Exception as e:
        return jsonify({"error": "Database error: " + str(e)}), 500

# ==========================================
# 2. Get All Records API (with Filtering)
# Endpoint: GET /records?role=viewer&type=income&category=food
# ==========================================
@app.route('/records', methods=['GET'])
def get_records():
    # Viewers and Admins can access this
    role = request.args.get('role')
    if role not in ['admin', 'viewer']:
         return jsonify({"error": "Unauthorized. Role must be 'admin' or 'viewer'."}), 403

    type_filter = request.args.get('type')
    category_filter = request.args.get('category')

    query = 'SELECT * FROM records WHERE 1=1'
    params = []

    # Apply filters if provided
    if type_filter:
        query += ' AND type = ?'
        params.append(type_filter)
    if category_filter:
        query += ' AND category = ?'
        params.append(category_filter)

    try:
        conn = get_db_connection()
        rows = conn.execute(query, params).fetchall()
        conn.close()

        records_list = []
        for row in rows:
            records_list.append({
                "id": row['id'],
                "amount": row['amount'],
                "type": row['type'],
                "category": row['category'],
                "date": row['date'],
                "note": row['note']
            })
        
        return jsonify(records_list), 200
    except Exception as e:
        return jsonify({"error": "Database error: " + str(e)}), 500

# ==========================================
# 3. Update Record API
# Endpoint: PUT /update/<id>?role=admin
# ==========================================
@app.route('/update/<int:record_id>', methods=['PUT'])
def update_record(record_id):
    if not is_admin():
        return jsonify({"error": "Unauthorized. Admin role required to update records."}), 403

    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid data format. Please send JSON."}), 400

    try:
        conn = get_db_connection()
        record = conn.execute('SELECT * FROM records WHERE id = ?', (record_id,)).fetchone()
        
        if not record:
            conn.close()
            return jsonify({"error": "Record not found."}), 404

        # Extract values or fallback to existing values
        amount = data.get('amount', record['amount'])
        record_type = data.get('type', record['type'])
        category = data.get('category', record['category'])
        date = data.get('date', record['date'])
        note = data.get('note', record['note'])

        # Validate new values
        if amount <= 0:
            return jsonify({"error": "Amount must be a positive number."}), 400
        if record_type not in ['income', 'expense']:
            return jsonify({"error": "Type must be exactly 'income' or 'expense'."}), 400

        # Update database
        conn.execute(
            'UPDATE records SET amount = ?, type = ?, category = ?, date = ?, note = ? WHERE id = ?',
            (amount, record_type, category, date, note, record_id)
        )
        conn.commit()
        conn.close()
        
        return jsonify({"message": f"Record {record_id} updated successfully!"}), 200
    except Exception as e:
        return jsonify({"error": "Database error: " + str(e)}), 500

# ==========================================
# 4. Delete Record API
# Endpoint: DELETE /delete/<id>?role=admin
# ==========================================
@app.route('/delete/<int:record_id>', methods=['DELETE'])
def delete_record(record_id):
    if not is_admin():
        return jsonify({"error": "Unauthorized. Admin role required to delete records."}), 403

    try:
        conn = get_db_connection()
        record = conn.execute('SELECT * FROM records WHERE id = ?', (record_id,)).fetchone()
        
        if not record:
            conn.close()
            return jsonify({"error": "Record not found."}), 404

        conn.execute('DELETE FROM records WHERE id = ?', (record_id,))
        conn.commit()
        conn.close()
        
        return jsonify({"message": f"Record {record_id} deleted successfully!"}), 200
    except Exception as e:
        return jsonify({"error": "Database error: " + str(e)}), 500

# ==========================================
# 5. Summary API
# Endpoint: GET /summary?role=viewer
# ==========================================
@app.route('/summary', methods=['GET'])
def get_summary():
    role = request.args.get('role')
    if role not in ['admin', 'viewer']:
         return jsonify({"error": "Unauthorized. Role must be 'admin' or 'viewer'."}), 403

    try:
        conn = get_db_connection()
        
        # Calculate totals using SUM()
        income_data = conn.execute("SELECT SUM(amount) as total FROM records WHERE type = 'income'").fetchone()
        expense_data = conn.execute("SELECT SUM(amount) as total FROM records WHERE type = 'expense'").fetchone()
        
        conn.close()

        # Handle null values (when tables are empty)
        total_income = income_data['total'] if income_data['total'] else 0.0
        total_expense = expense_data['total'] if expense_data['total'] else 0.0
        current_balance = total_income - total_expense

        return jsonify({
            "total_income": total_income,
            "total_expense": total_expense,
            "current_balance": current_balance
        }), 200

    except Exception as e:
        return jsonify({"error": "Database error: " + str(e)}), 500


if __name__ == '__main__':
    # Starts the development server on http://127.0.0.1:8080/
    app.run(host='127.0.0.1', port=8080, debug=True)
