import base64
import os
import face_recognition
from flask import Flask, render_template, request, redirect, session, url_for

app = Flask(__name__)
app.secret_key = "secret_key_change_later"

# Allow large base64 images
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024

# Directories
FACE_DIR = os.path.join("uploads", "faces")
TEMP_DIR = os.path.join("uploads", "temp")

os.makedirs(FACE_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("home.html")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        roll = request.form.get("roll")

        if not roll:
            return "Roll number is required"

        session["temp_roll"] = roll
        session["registered_roll"] = roll

        return redirect(url_for("face_capture"))

    return render_template("register.html")


# ---------------- FACE CAPTURE (REGISTRATION) ----------------
@app.route("/face-capture", methods=["GET", "POST"])
def face_capture():
    if request.method == "POST":
        image_data = request.form.get("image_data")

        if not image_data:
            return "Face not captured. Please try again."

        roll = session.get("temp_roll")
        if not roll:
            return redirect(url_for("register"))

        image_bytes = base64.b64decode(image_data.split(",")[1])
        image_path = os.path.join(FACE_DIR, f"{roll}.jpg")

        with open(image_path, "wb") as f:
            f.write(image_bytes)

        session.pop("temp_roll", None)

        return redirect(url_for("login"))

    return render_template("face_capture.html")


# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        roll = session.get("registered_roll")

        if not roll:
            return "No registered user found. Please register first."

        session["user"] = {
            "name": "Rahul Kumar",
            "roll": roll
        }

        return redirect(url_for("dashboard"))

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template(
        "dashboard.html",
        name=session["user"]["name"],
        roll=session["user"]["roll"]
    )


# ---------------- PROFILE ----------------
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect(url_for("login"))

    return render_template(
        "student_profile.html",
        name=session["user"]["name"],
        roll=session["user"]["roll"],
        email="rahul.kumar@university.edu",
        reg_date="January 15, 2024",
        face_status="Captured",
        email_verified="Yes",
        status="Active"
    )


# ---------------- FACE VERIFY (BEFORE EXAM) ----------------
@app.route("/face-verify", methods=["GET", "POST"])
def face_verify():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        image_data = request.form.get("image_data")
        if not image_data:
            return "Face not captured"

        live_path = os.path.join(TEMP_DIR, "live.jpg")
        with open(live_path, "wb") as f:
            f.write(base64.b64decode(image_data.split(",")[1]))

        roll = session["user"]["roll"]
        stored_path = os.path.join(FACE_DIR, f"{roll}.jpg")

        if not os.path.exists(stored_path):
            return "Registered face not found"

        stored_img = face_recognition.load_image_file(stored_path)
        live_img = face_recognition.load_image_file(live_path)

        stored_enc = face_recognition.face_encodings(stored_img)
        live_enc = face_recognition.face_encodings(live_img)

        if not stored_enc or not live_enc:
            return "Face not detected properly"

        match = face_recognition.compare_faces(
            [stored_enc[0]],
            live_enc[0],
            tolerance=0.5
        )

        if match[0]:
            session["face_verified"] = True
            return redirect(url_for("exam_instructions"))

        return "Face verification failed. Access denied."

    return render_template("face_verify.html")


# ---------------- EXAM INSTRUCTIONS ----------------
@app.route("/exam-instructions")
def exam_instructions():
    if "user" not in session:
        return redirect(url_for("login"))

    if not session.get("face_verified"):
        return redirect(url_for("face_verify"))

    exam = {
        "name": "Data Structures Test",
        "duration": 30,
        "total_questions": 3,
        "marks": 3
    }

    return render_template("exam_instructions.html", exam=exam)


# ---------------- EXAM (MCQ + TIMER) ----------------
@app.route("/exam", methods=["GET", "POST"])
def exam():
    if "user" not in session:
        return redirect(url_for("login"))

    if not session.get("face_verified"):
        return redirect(url_for("face_verify"))

    questions = [
        {
            "q": "What is the time complexity of binary search?",
            "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
            "answer": "O(log n)"
        },
        {
            "q": "Which data structure follows FIFO?",
            "options": ["Stack", "Queue", "Tree", "Graph"],
            "answer": "Queue"
        },
        {
            "q": "Which keyword is used to define a function in Python?",
            "options": ["func", "define", "def", "function"],
            "answer": "def"
        }
    ]

    if request.method == "POST":
        score = 0
        for i, q in enumerate(questions):
            user_ans = request.form.get(f"q{i}")
            if user_ans == q["answer"]:
                score += 1

        session["score"] = score
        session["total"] = len(questions)

        # One-time face verification per exam
        session.pop("face_verified", None)

        return redirect(url_for("result"))

    return render_template("exam.html", questions=questions)


# ---------------- RESULT ----------------
@app.route("/result")
def result():
    if "score" not in session:
        return redirect(url_for("dashboard"))

    return render_template(
        "result.html",
        score=session["score"],
        total=session["total"]
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
