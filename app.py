from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
from datetime import datetime, date
import csv
from io import StringIO

app = Flask(__name__)
app.secret_key = "mahakelectronic_secret"

def init_db():
    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    mobile TEXT,
    address TEXT,
    item TEXT,
    price INTEGER,
    date TEXT
    )
    """)

    conn.commit()
    conn.close()

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]

        if user == "admin" and pwd == "1234":
            session["login"] = True
            return redirect("/")
        else:
            return "Login Failed"

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/", methods=["GET","POST"])
def index():

    if "login" not in session:
        return redirect("/login")

    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        mobile = request.form["mobile"]
        address = request.form["address"]
        item = request.form["item"]
        price = request.form["price"]
        d = datetime.now().strftime("%Y-%m-%d")

        cursor.execute(
        "INSERT INTO customers(name,mobile,address,item,price,date) VALUES(?,?,?,?,?,?)",
        (name,mobile,address,item,price,d))

        conn.commit()

    cursor.execute("SELECT * FROM customers")
    data = cursor.fetchall()

    cursor.execute("SELECT SUM(price) FROM customers WHERE date=?", (date.today(),))
    total = cursor.fetchone()[0]

    conn.close()

    if total == None:
        total = 0

    return render_template("index.html", data=data, total=total)

@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):

    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM customers WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/export")
def export():

    conn = sqlite3.connect("shop.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM customers")
    rows = cursor.fetchall()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["ID","Name","Mobile","Address","Item","Price","Date"])

    for r in rows:
        writer.writerow(r)

    output.seek(0)

    return send_file(
        StringIO(output.getvalue()),
        mimetype="text/csv",
        as_attachment=True,
        download_name="mahak_data.csv"
    )

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
