from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
import mysql.connector
import json
from datetime import datetime
import os


app = Flask(__name__)
app.secret_key = "supersecretkey"  # Change in production

# MySQL connection configuration
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "Tushar@2000",
    "database": "portfolio"
}

# --------------------------
# Helper functions
# --------------------------
def get_db_connection():
    """Create a new MySQL connection"""
    conn = mysql.connector.connect(**db_config)
    return conn

def fetch_projects():
    """Fetch all projects from MySQL"""
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    # Use id for ordering because year column may not exist
    cursor.execute("SELECT * FROM projects ORDER BY id DESC")
    projects = cursor.fetchall()
    # Convert tech from JSON string to Python list if it exists
    for p in projects:
        if "tech" in p and isinstance(p["tech"], str):
            try:
                p["tech"] = json.loads(p["tech"])
            except:
                p["tech"] = []
    conn.close()
    return projects

def save_message(name, email, subject, message, ip):
    """Save contact message into MySQL"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO messages (name, email, subject, message, ip, timestamp)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (name, email, subject, message, ip, datetime.now()))
    conn.commit()
    conn.close()


# --------------------------
# Routes
# --------------------------
@app.route("/")
def home():
    projects = fetch_projects()
    return render_template("index.html", projects=projects, year=datetime.now().year)

@app.route("/projects")
def projects():
    projects = fetch_projects()
    return render_template("projects.html", projects=projects, year=datetime.now().year)


@app.route("/about")
def about():
    return render_template("about.html", year=datetime.now().year)


@app.route("/resume")
def resume():
    resume_filename = "Tushar_T_Blogic_Resume.pdf"
    resume_path = os.path.join(app.root_path, "static", resume_filename)
    
    if os.path.exists(resume_path):
        # This will trigger file download
        return send_from_directory(
            directory=os.path.join(app.root_path, "static"),
            path=resume_filename,
            as_attachment=True
        )
    else:
        flash("Resume file not found!", "error")
        return render_template("resume.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not name or not email or not message:
            flash("Please fill in your name, email, and message.", "error")
            return redirect(url_for("contact"))

        try:
            save_message(name, email, subject, message, request.remote_addr)
            flash("Thanks! Your message was received. I'll get back to you shortly.", "success")
        except Exception as e:
            print("Error saving message:", e)  # <-- This prints the actual MySQL error
            flash(f"Something went wrong. ({e})", "error")  # Show the error for debugging

        return redirect(url_for("contact"))

    return render_template("contact.html", year=datetime.now().year)
if __name__ == '__main__':
    app.run(debug = True)