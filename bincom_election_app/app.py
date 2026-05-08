from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# Database connection function
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password='Lollydee01.', 
        database="bincom_test"
    )

# QUESTION 1: Individual Polling Unit Results
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Fetching results for polling unit with ID 8 as an example
    cursor.execute("SELECT * FROM announced_pu_results WHERE polling_unit_uniqueid = 8")
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', results=results)

# QUESTION 2: Summed Results by LGA
@app.route('/lga', methods=['GET', 'POST'])
def lga():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Get list of LGAs for the dropdown
    cursor.execute("SELECT lga_id, lga_name FROM lga")
    lgas = cursor.fetchall()
    
    selected_results = None
    if request.method == 'POST':
        lga_id = request.form.get('lga_id')
        # Logic to sum results from all polling units in that LGA
        query = """
            SELECT party_abbreviation, SUM(party_score) as total_score 
            FROM announced_pu_results 
            JOIN polling_unit ON announced_pu_results.polling_unit_uniqueid = polling_unit.uniqueid 
            WHERE polling_unit.lga_id = %s 
            GROUP BY party_abbreviation
        """
        cursor.execute(query, (lga_id,))
        selected_results = cursor.fetchall()
        
    cursor.close()
    conn.close()
    return render_template('lga.html', lgas=lgas, selected_results=selected_results)

# QUESTION 3: Add New Results
@app.route('/add-result', methods=['GET', 'POST'])
def add_result():
    if request.method == 'POST':
        pu_id = request.form.get('pu_id')
        party = request.form.get('party')
        score = request.form.get('score')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        query = "INSERT INTO announced_pu_results (polling_unit_uniqueid, party_abbreviation, party_score, entered_by_user, date_entered) VALUES (%s, %s, %s, 'Ololade', NOW())"
        cursor.execute(query, (pu_id, party, score))
        conn.commit()
        cursor.close()
        conn.close()
        return redirect(url_for('index'))
        
    return render_template('add_result.html')

if __name__ == '__main__':
    app.run(debug=True)