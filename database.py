import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'database', 'spam_history.db')


@contextmanager
def db_session(db_path=None):
    """Context manager that guarantees connection is committed and closed."""
    target_path = db_path or DB_PATH
    os.makedirs(os.path.dirname(target_path), exist_ok=True)
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path=None, seed_if_empty=True):
    """Initializes the database schema if it doesn't already exist and seeds realistic sample data."""
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS detection_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                prediction TEXT NOT NULL,
                spam_probability REAL NOT NULL,
                ham_probability REAL NOT NULL,
                confidence REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_detection_created ON detection_history(created_at DESC);')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_detection_pred ON detection_history(prediction);')

        if seed_if_empty:
            cursor.execute("SELECT COUNT(*) FROM detection_history")
            count = cursor.fetchone()[0]
            if count == 0:
                seed_initial_history(conn)


def seed_initial_history(conn):
    """Seeds diverse real-world sample messages evaluated with the trained model."""
    try:
        from utils.ml_utils import load_model, predict_message
        pipeline = load_model()
    except Exception as e:
        print(f"Warning: Could not load model for initial DB seed: {e}")
        return

    sample_messages = [
        ("URGENT! Your bank account has been temporarily locked. Verify your credentials immediately at http://secure-banking-alert.com to prevent termination.", 5, 2),
        ("Hey Sarah, are we still meeting at the library for group study today around 4 PM?", 5, 6),
        ("WINNER!! As a valued customer you have been selected to receive a £900 prize reward! Call 09061701461 to claim your reward.", 4, 3),
        ("Your Amazon order #402-8921-1192 has shipped and is scheduled for delivery tomorrow. Track your package in the app.", 4, 8),
        ("Congratulations! You have won a $1,000 Walmart Gift Card! Click here immediately to claim before offer expires: bit.ly/free-card", 3, 1),
        ("Hi team, please find attached the revised project specifications for the upcoming sprint. Review before our morning standup.", 3, 5),
        ("FREE entry in 2 a wkly comp to win FA Cup final tkts! Text FA to 87121 to enter now. Std network rates apply.", 2, 4),
        ("Can you pick up some groceries on your way home? Milk, bread, and eggs. Thanks!", 2, 9),
        ("Loan approved! You are eligible for an instant cash loan of up to $50,000 with 0% interest for 6 months. Apply now at quick-loans-now.net", 1, 2),
        ("Hey mom, arrived safely at the hotel. Will call you tonight once settled in.", 1, 7),
        ("ALERT: Suspicious activity detected on your PayPal account. Click the secure link below to verify your identity immediately: paypal-security-check.info", 0, 3),
        ("Hello, your meeting is scheduled for tomorrow at 10 AM. Please join on time using the Google Meet link.", 0, 5)
    ]

    cursor = conn.cursor()
    base_time = datetime.now()

    for msg, days, hours in sample_messages:
        res = predict_message(pipeline, msg)
        msg_time = base_time - timedelta(days=days, hours=hours)
        time_str = msg_time.strftime('%Y-%m-%d %H:%M:%S')

        cursor.execute('''
            INSERT INTO detection_history (message, prediction, spam_probability, ham_probability, confidence, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (msg, res['predicted_class'], res['spam_probability'], res['ham_probability'], res['confidence'], time_str))

    print("Initial detection history seeded successfully.")


def insert_prediction(message, prediction, spam_probability, ham_probability, confidence, db_path=None):
    """Saves a prediction record using parameterized SQL."""
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO detection_history (message, prediction, spam_probability, ham_probability, confidence, created_at)
            VALUES (?, ?, ?, ?, ?, datetime('now', 'localtime'))
        ''', (message, prediction, spam_probability, ham_probability, confidence))
        return cursor.lastrowid


def get_history(limit=10, offset=0, search=None, filter_type=None, sort_order='DESC', db_path=None):
    """
    Fetches paginated records with optional search keyword and classification filter.
    Returns (records_list, total_count).
    """
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        query_conditions = []
        params = []

        if search and search.strip():
            query_conditions.append("message LIKE ?")
            params.append(f"%{search.strip()}%")

        if filter_type:
            ft = filter_type.strip().upper()
            if ft in ['SPAM', 'NOT SPAM', 'HAM']:
                if ft == 'HAM':
                    ft = 'NOT SPAM'
                query_conditions.append("prediction = ?")
                params.append(ft)

        where_clause = f"WHERE {' AND '.join(query_conditions)}" if query_conditions else ""
        order_dir = "ASC" if str(sort_order).upper() == 'ASC' else "DESC"

        count_sql = f"SELECT COUNT(*) FROM detection_history {where_clause}"
        cursor.execute(count_sql, params)
        total_count = cursor.fetchone()[0]

        data_sql = f"""
            SELECT id, message, prediction, spam_probability, ham_probability, confidence, created_at
            FROM detection_history
            {where_clause}
            ORDER BY created_at {order_dir}, id {order_dir}
            LIMIT ? OFFSET ?
        """
        cursor.execute(data_sql, params + [limit, offset])
        rows = [dict(row) for row in cursor.fetchall()]

        return rows, total_count


def get_recent_predictions(limit=5, db_path=None):
    """Returns the latest predictions for the dashboard overview."""
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, message, prediction, spam_probability, ham_probability, confidence, created_at
            FROM detection_history
            ORDER BY created_at DESC, id DESC
            LIMIT ?
        ''', (limit,))
        return [dict(row) for row in cursor.fetchall()]


def get_statistics(db_path=None):
    """Calculates dynamic aggregate statistics from actual database records."""
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM detection_history")
        total_messages = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM detection_history WHERE prediction = 'SPAM'")
        total_spam = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM detection_history WHERE prediction IN ('NOT SPAM', 'HAM')")
        total_ham = cursor.fetchone()[0]

        spam_rate = round((total_spam / total_messages * 100), 2) if total_messages > 0 else 0.0

        cursor.execute('''
            SELECT date(created_at) as activity_date,
                   SUM(CASE WHEN prediction = 'SPAM' THEN 1 ELSE 0 END) as spam_count,
                   SUM(CASE WHEN prediction IN ('NOT SPAM', 'HAM') THEN 1 ELSE 0 END) as ham_count,
                   COUNT(*) as total_count
            FROM detection_history
            GROUP BY date(created_at)
            ORDER BY date(created_at) ASC
            LIMIT 14
        ''')
        activity_rows = [dict(row) for row in cursor.fetchall()]

        return {
            "total_messages": total_messages,
            "total_spam": total_spam,
            "total_ham": total_ham,
            "spam_rate": spam_rate,
            "activity": activity_rows
        }


def delete_record(record_id, db_path=None):
    """Deletes an individual history record by ID."""
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM detection_history WHERE id = ?", (record_id,))
        return cursor.rowcount > 0


def clear_history(db_path=None):
    """Deletes all records from the detection history table."""
    with db_session(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM detection_history")
        return True
