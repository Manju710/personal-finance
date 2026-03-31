from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret"

# -------- DATABASE CREATE --------
def init_db():
    conn = sqlite3.connect("finance.db")
    cur = conn.cursor()

    cur.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    password TEXT)''')

    cur.execute('''CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    title TEXT,
                    amount REAL,
                    category TEXT,
                    date TEXT)''')

    # default user
    cur.execute("INSERT INTO users (username, password) VALUES ('admin','1234')")

    conn.commit()
    conn.close()

init_db()

# -------- LOGIN --------
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        conn = sqlite3.connect("finance.db")
        cur = conn.cursor()

        username = request.form["username"]
        password = request.form["password"]

        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username,password))
        user = cur.fetchone()

        if user:
            session["user_id"] = user[0]
            return redirect("/dashboard")
        else:
            return "Invalid Login"

    return render_template("login.html")


# -------- DASHBOARD --------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


# -------- ADD --------
@app.route("/add", methods=["POST"])
def add():
    conn = sqlite3.connect("finance.db")
    cur = conn.cursor()

    cur.execute("INSERT INTO expenses(user_id,title,amount,category,date) VALUES (?,?,?,?,?)",
                (session["user_id"],
                 request.form["title"],
                 request.form["amount"],
                 request.form["category"],
                 request.form["date"]))

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# -------- VIEW --------
@app.route("/view")
def view():
    conn = sqlite3.connect("finance.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM expenses WHERE user_id=?", (session["user_id"],))
    data = cur.fetchall()

    conn.close()

    return render_template("view.html", data=data)


# -------- DELETE --------
@app.route("/delete/<int:id>")
def delete(id):
    conn = sqlite3.connect("finance.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM expenses WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/view")


# -------- EDIT --------
@app.route("/edit/<int:id>")
def edit(id):
    conn = sqlite3.connect("finance.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM expenses WHERE id=?", (id,))
    expense = cur.fetchone()

    conn.close()

    return render_template("edit.html", expense=expense)


# -------- UPDATE --------
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    conn = sqlite3.connect("finance.db")
    cur = conn.cursor()

    cur.execute("""UPDATE expenses 
                   SET title=?, amount=?, category=?, date=? 
                   WHERE id=?""",
                (request.form["title"],
                 request.form["amount"],
                 request.form["category"],
                 request.form["date"],
                 id))

    conn.commit()
    conn.close()

    return redirect("/view")


if __name__ == "__main__":
    app.run(debug=True)