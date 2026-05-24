# ==============================
# FILE: app.py
# ==============================

from flask import Flask, render_template, request
import mysql.connector

app = Flask(__name__)

# ==============================
# MYSQL CONNECTION
# ==============================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="123456",
    database="real_estate",
    port=3307

)

cursor = db.cursor()

# ==============================
# HOME PAGE
# ==============================
@app.route('/')
def home():
    return render_template("home.html")


# ==============================
# CUSTOMER PROPERTY FINDER
# ==============================
@app.route('/finder', methods=['GET', 'POST'])
def finder():
    properties = []

    cursor.execute("SELECT DISTINCT Locality FROM surat_real_estate")
    localities = cursor.fetchall()

    if request.method == 'POST':
        min_budget = request.form['min_budget']
        max_budget = request.form['max_budget']
        locality = request.form['locality']
        furnishing = request.form['furnishing']

        query = """
        SELECT Property_Name, Locality, Clean_total_price, Clean_sqft, Furnishing, Status
        FROM surat_real_estate
        WHERE Clean_total_price BETWEEN %s AND %s
        """

        values = [min_budget, max_budget]

        if locality:
            query += " AND Locality = %s"
            values.append(locality)

        if furnishing:
            query += " AND Furnishing = %s"
            values.append(furnishing)

        cursor.execute(query, tuple(values))
        properties = cursor.fetchall()

    return render_template(
        "property_finder.html",
        properties=properties,
        localities=localities
    )


# ==============================
# MARKET DASHBOARD
# ==============================
@app.route('/market')
def market():
    cursor = db.cursor(dictionary=True)

    # KPI Cards
    cursor.execute("SELECT COUNT(*) AS total FROM surat_real_estate")
    total_properties = cursor.fetchone()["total"]

    cursor.execute("SELECT ROUND(AVG(Calculated_price_sqft),0) AS avg_sqft FROM surat_real_estate")
    avg_sqft_price = cursor.fetchone()["avg_sqft"]

    cursor.execute("SELECT ROUND(AVG(Clean_sqft),0) AS avg_area FROM surat_real_estate")
    avg_area = cursor.fetchone()["avg_area"]

    cursor.execute("SELECT COUNT(DISTINCT Locality) AS total_localities FROM surat_real_estate")
    total_localities = cursor.fetchone()["total_localities"]

    # Table Data
    query = """
    SELECT 
        Locality,
        COUNT(*) AS total_properties,
        ROUND(AVG(Clean_total_price),0) AS avg_price,
        ROUND(AVG(Calculated_price_sqft),0) AS avg_sqft_price
    FROM surat_real_estate
    GROUP BY Locality
    LIMIT 20
    """
    cursor.execute(query)
    market_data = cursor.fetchall()

    return render_template(
        "market_dashboard.html",
        total_properties=total_properties,
        avg_sqft_price=avg_sqft_price,
        avg_area=avg_area,
        total_localities=total_localities,
        market_data=market_data
    )

    # ================================
# RECOMMENDATION PAGE ROUTE
# Add this in app.py
# ================================

@app.route('/recommendations', methods=['GET', 'POST'])
def recommendations():
    recommended_properties = []

    if request.method == 'POST':
        min_budget = request.form['min_budget']
        max_budget = request.form['max_budget']

        query = """
        SELECT 
            Property_Name,
            Locality,
            Clean_total_price,
            Clean_sqft,
            Furnishing,
            Status,
            Reliability_Category,
            Price_Deviation_Percent,

            ROUND(
                (1 - (Price_Deviation_Percent / 100)) * 50 +
                (CASE WHEN Reliability_Category = 'Reliable' THEN 30 ELSE 10 END) +
                (CASE WHEN Status = 'Ready To Move' THEN 20 ELSE 10 END)
            ,1) AS Value_Score

        FROM surat_real_estate
        WHERE Clean_total_price BETWEEN %s AND %s
        ORDER BY Value_Score DESC
        LIMIT 20
        """

        cursor.execute(query, (min_budget, max_budget))
        recommended_properties = cursor.fetchall()

    return render_template(
        "recommendations.html",
        recommended_properties=recommended_properties
    )


# ==============================
# RUN APP
# ==============================
if __name__ == "__main__":
    app.run(debug=True)