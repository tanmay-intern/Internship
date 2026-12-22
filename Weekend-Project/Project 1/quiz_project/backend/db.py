import json
import os
import mysql.connector

def connect():
    return mysql.connector.connect(
        host="localhost",
        user=os.getenv("DB_USER", "quiz_user"),
        password=os.getenv("DB_PASSWORD", "quiz_pass"),
        database="quiz_db",
    )

def query(sql, params=()):
    """SELECT: returns a list of rows as dictionaries."""
    con = connect()
    try:
        cur = con.cursor(dictionary=True)
        cur.execute(sql, params)
        return cur.fetchall()
    finally:
        con.close()

def run(sql, params=()):
    """INSERT/UPDATE/DELETE: returns the new row id."""
    con = connect()
    try:
        cur = con.cursor()
        cur.execute(sql, params)
        con.commit()
        return cur.lastrowid
    finally:
        con.close()

def upgrade():
    """Brings an older database up to date. Safe to run every time the app starts."""
    def columns(table):
        rows = query("""SELECT COLUMN_NAME AS name, CHARACTER_MAXIMUM_LENGTH AS size
                        FROM information_schema.COLUMNS
                        WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s""", (table,))
        return {row["name"]: row["size"] for row in rows}

    try:
        found = columns("questions")
        if not found:
            return  # tables are not created yet (run setup_db.py first)
        if "options_json" not in found:
            run("""ALTER TABLE questions
                   ADD COLUMN question_type VARCHAR(10) NOT NULL DEFAULT 'single',
                   ADD COLUMN options_json TEXT NULL,
                   ADD COLUMN correct_answers VARCHAR(30) NULL""")
        if "option_a" in columns("questions"):
            for q in query("""SELECT id, option_a, option_b, option_c, option_d, correct_option
                              FROM questions WHERE options_json IS NULL"""):
                options = [q["option_a"], q["option_b"], q["option_c"], q["option_d"]]
                run("UPDATE questions SET options_json=%s, correct_answers=%s WHERE id=%s",
                    (json.dumps(options), q["correct_option"], q["id"]))
            run("""ALTER TABLE questions DROP COLUMN option_a, DROP COLUMN option_b,
                   DROP COLUMN option_c, DROP COLUMN option_d, DROP COLUMN correct_option""")
        if (columns("student_answers").get("selected_option") or 0) < 30:
            run("ALTER TABLE student_answers MODIFY selected_option VARCHAR(30) NULL")
    except mysql.connector.Error as problem:
        print("Could not update the database:", problem)
