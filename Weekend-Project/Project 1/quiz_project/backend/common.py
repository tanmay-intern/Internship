"""Small helpers shared by app.py, features.py and trivia.py."""
import json
from datetime import datetime, timedelta
from functools import wraps

from flask import abort, jsonify, request, session

from db import connect, query, run

GRACE = timedelta(seconds=15)  # allowance for network delay
LETTERS = "ABCDEF"  # an option can be A to F (2 to 6 options)
QUESTION_TYPES = ("single", "multiple", "truefalse")


def error(message, code=400):
    return jsonify(error=message), code


def text(data, key):
    return str(data.get(key) or "").strip()


def body():
    """The JSON object sent by the browser."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400)
    return data


def login_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            role = session.get("role")
            table = "admins" if role == "admin" else "students"
            # A deleted or deactivated account is logged out at once
            active = "" if role == "admin" else " AND is_active"
            if role not in roles or not query(
                    f"SELECT id FROM {table} WHERE id=%s{active}", (session.get("user_id"),)):
                return jsonify(error="Please log in"), 401
            return view(*args, **kwargs)
        return wrapper
    return decorator


def run_all(statements, value):
    """Runs several deletes together: either all succeed or none."""
    con = connect()
    try:
        cur = con.cursor()
        for sql in statements:
            cur.execute(sql, (value,))
        con.commit()
    finally:
        con.close()


def being_attempted(quiz_id):
    return query("""SELECT a.id FROM quiz_attempts a JOIN quizzes q ON q.id=a.quiz_id
        WHERE a.quiz_id=%s AND a.status='in_progress'
        AND a.started_at > NOW() - INTERVAL q.duration_minutes MINUTE""", (quiz_id,))


def shape(row):
    """Turns the stored option text and answer letters into lists."""
    row["options"] = json.loads(row.pop("options_json"))
    row["correct"] = row.pop("correct_answers").split(",")
    return row


def picked(raw, letters=LETTERS):
    """The valid, sorted option letters a student chose (one letter or a list of letters)."""
    if isinstance(raw, str):
        raw = [raw]
    if not isinstance(raw, list):
        return []
    return sorted({x for x in raw if isinstance(x, str) and len(x) == 1 and x in letters})


def read_question(data):
    """Returns (fields, None) if the question is valid, else (None, message)."""
    question = text(data, "question")
    kind = data.get("question_type")
    if kind not in QUESTION_TYPES:
        return None, "Choose a question type"
    if kind == "truefalse":
        options = ["True", "False"]
    else:
        raw = data.get("options")
        options = [str(o).strip() for o in raw] if isinstance(raw, list) else []
    correct = data.get("correct")
    correct = sorted(set(correct)) if isinstance(correct, list) else []
    try:
        marks = int(data.get("marks"))
    except (TypeError, ValueError):
        marks = 0
    if not question:
        return None, "Enter the question"
    if not 2 <= len(options) <= len(LETTERS) or not all(options) or any(len(o) > 255 for o in options):
        return None, f"Enter between 2 and {len(LETTERS)} options and fill in every one"
    if len({o.lower() for o in options}) != len(options):
        return None, "Every option must be different"
    if not correct or any(c not in LETTERS[:len(options)] for c in correct):
        return None, "Mark the correct answer"
    if kind != "multiple" and len(correct) != 1:
        return None, "Choose exactly one correct answer"
    if kind == "multiple" and len(correct) < 2:
        return None, "A multiple-answer question needs at least two correct answers"
    if data.get("difficulty") not in ("Easy", "Medium", "Hard") or marks < 1:
        return None, "Check the marks and difficulty"
    return (question, kind, options, correct, marks, data["difficulty"]), None


def insert_question(subject_id, fields):
    """Adds a validated question (from read_question) to the bank and returns its id."""
    question, kind, options, correct, marks, difficulty = fields
    return run("""INSERT INTO questions (subject_id,question,question_type,options_json,
        correct_answers,marks,difficulty) VALUES (%s,%s,%s,%s,%s,%s,%s)""",
        (subject_id, question, kind, json.dumps(options), ",".join(correct), marks, difficulty))


# ---------- Attempts ----------
def get_attempt(attempt_id):
    """The logged-in student's own attempt, or 404."""
    rows = query("""SELECT a.*, q.title, q.duration_minutes, q.passing_percentage, q.end_date
                    FROM quiz_attempts a JOIN quizzes q ON q.id=a.quiz_id
                    WHERE a.id=%s AND a.student_id=%s""", (attempt_id, session["user_id"]))
    if not rows:
        abort(404)
    return rows[0]


def deadline(a):
    return a["started_at"] + timedelta(minutes=a["duration_minutes"])


def is_late(a):
    return datetime.now() > deadline(a) + GRACE


def clean_answers(answers):
    """Keeps only {"question id": ["A", "C"]} pairs. A single letter is accepted too."""
    if not isinstance(answers, dict):
        return {}
    cleaned = {str(k): picked(v) for k, v in answers.items() if str(k).isdigit()}
    return {k: v for k, v in cleaned.items() if v}


def saved_answers(attempt_id):
    rows = query("SELECT answers FROM attempt_drafts WHERE attempt_id=%s", (attempt_id,))
    return clean_answers(json.loads(rows[0]["answers"])) if rows else {}


def finalize(a, answers):
    """Marks an attempt. After the deadline only the answers saved in time are counted."""
    late = is_late(a)
    if late:
        answers = saved_answers(a["id"])
    answers = clean_answers(answers)
    con = connect()
    try:
        cur = con.cursor(dictionary=True)
        # Only the first submission can change the status
        cur.execute("""UPDATE quiz_attempts SET status=%s, submitted_at=%s
                       WHERE id=%s AND status='in_progress'""",
                    ("expired" if late else "submitted",
                     deadline(a) if late else datetime.now(), a["id"]))
        if cur.rowcount == 1:
            cur.execute("""SELECT q.id, q.correct_answers, qq.marks FROM quiz_questions qq
                           JOIN questions q ON q.id=qq.question_id WHERE qq.quiz_id=%s""", (a["quiz_id"],))
            total = obtained = 0
            for q in cur.fetchall():
                chosen = answers.get(str(q["id"]), [])
                # All or nothing: exactly the right set of options must be chosen
                correct = ",".join(chosen) == q["correct_answers"]
                marks = q["marks"] if correct else 0
                total += q["marks"]
                obtained += marks
                cur.execute("INSERT INTO student_answers VALUES (%s,%s,%s,%s,%s)",
                            (a["id"], q["id"], ",".join(chosen) or None, correct, marks))
            percentage = round(obtained * 100 / total, 2) if total else 0
            result_text = "Pass" if percentage >= a["passing_percentage"] else "Fail"
            cur.execute("""UPDATE quiz_attempts SET total_marks=%s, obtained_marks=%s,
                           percentage=%s, result=%s WHERE id=%s""",
                        (total, obtained, percentage, result_text, a["id"]))
        con.commit()
    finally:
        con.close()
