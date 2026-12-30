import sqlite3
import json
from fastapi import HTTPException

def get_db_connection():
    try:
        connection = sqlite3.connect("qa_insight.db")
        return connection 
    except sqlite3.Error as e:
        raise RuntimeError(f"Error connecting to database: {e}") from e

def create_table():
    connection = get_db_connection()

    cursor =connection.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS api_captures(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    method TEXT NOT NULL,
    url TEXT NOT NULL,
    status INTEGER NOT NULL,
    response_body TEXT,
    captured_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_api_captures_status
    ON api_captures(status)
    """)

    cursor.execute("""CREATE INDEX IF NOT EXISTS idx_api_captures_method 
    ON api_captures(method)""")

    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_api_captures_method_status
    ON api_captures(method, status)""")

    connection.commit()
    connection.close()

def insert_api_capture(capture):
    allowed_methods = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"]
    
    method=capture.method.strip().upper()
    if method not in allowed_methods:
        raise HTTPException(
            status_code=400,
            detail="Invalid HTTP method"
        )
    url = capture.url.strip()
    if not url.startswith(("http://","https://")):
        raise HTTPException(
            status_code=400,
            detail="Invalid API URL"
        )
    if not (100<= capture.status <=599):
        raise HTTPException(
            status_code=400,
            detail="Invalid HTTP response status"
        )
    connection = get_db_connection()
    try:
        request_headers=json.dumps(capture.request_headers)
        response_headers=json.dumps(capture.response_headers)
        cursor = connection.cursor()

        cursor.execute("""INSERT INTO api_captures (method,url,status,response_body,mime_type,
        request_headers,
        response_headers,
        request_body,
        captured_at)VALUES (?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)""", (method,url,capture.status,capture.response_body,capture.mime_type,request_headers,response_headers,capture.request_body))
        connection.commit()
        captured_id=cursor.lastrowid

    except sqlite3.Error as e:
        connection.rollback()
        raise RuntimeError(f"Error inserting API capture: {e}") from e

    finally:
        connection.close()

    return captured_id

def get_api_capture(limit, status=None, offset=0,method=None):
    connection = None
    allowed_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"]

    if method is not None:
        method = method.strip().upper()

    if method not in allowed_methods:
        raise HTTPException(
            status_code=400,
            detail="Invalid HTTP method"
        )
    try:
        if status is not None and not (100 <= status <= 599):
            raise HTTPException(
                status_code=400,
                detail="Invalid HTTP status code"
            )
        if limit < 1:
            raise HTTPException(
                status_code=400,
                detail="Limit must be greater than 0")
        if limit > 100:
            raise HTTPException(
                status_code=400,
                detail="Limit cannot exceed 100")

        if offset < 0:
            raise HTTPException(
                status_code=400,
                detail="Offset cannot be negative")

        connection = get_db_connection()
        cursor = connection.cursor()

        if status is not None:
            cursor.execute(
                """SELECT * FROM api_captures
                WHERE status=? ORDER BY captured_at DESC, id DESC LIMIT ? OFFSET ?""",
                (status, limit, offset)
            )
        else:
            cursor.execute(
                """SELECT * FROM api_captures
                ORDER BY captured_at DESC, id DESC LIMIT ? OFFSET ?""",
                (limit, offset)
            )

        records = cursor.fetchall()
        api_records = []

        for record in records:
            request_headers = json.loads(record[6]) if record[6] is not None else []
            response_headers = json.loads(record[7]) if record[7] is not None else []

            api_data = {
                "id": record[0],
                "method": record[1],
                "url": record[2],
                "status": record[3],
                "response_body": record[4],
                "mime_type": record[5],
                "request_headers": request_headers,
                "response_headers": response_headers,
                "request_body": record[8],
                "captured_at":record[9]
            }

            api_records.append(api_data)

        if status is not None:
            cursor.execute(
                "SELECT COUNT(*) FROM api_captures WHERE status=?",
                (status,)
            )
        else:
            cursor.execute("SELECT COUNT(*) FROM api_captures")

        total_records = cursor.fetchone()[0]

        return {
            "total_records": total_records,
            "limit": limit,
            "offset": offset,
            "data": api_records
        }

    finally:
        if connection is not None:
            connection.close()

    


def get_api_capture_by_id(caputer_id):
    connection =get_db_connection()

    try:
        cursor=connection.cursor()
        cursor.execute("""
SELECT * FROM api_captures where id=?""",(caputer_id,))

        record = cursor.fetchone()

        if record is None:
            return None

        api_data={
            "id":record[0],
            "method":record[1],
            "url":record[2],
            "status":record[3],
            "response_body":record[4],
            "mime_type":record[5],
            "request_headers":json.loads(record[6]) if record[6] else [],
            "request_headers":json.loads(record[7]) if record[7] else [],
            "request_body":record[8],
            "captured_at":record[9]
        }

        return api_data

    finally:
        connection.close()
        
    
def add_new_column():

    connection= get_db_connection()

    cursor=connection.cursor()
    cursor.execute("PRAGMA table_info(api_captures)")
    columns=cursor.fetchall()
    column_names = [column[1] for column in columns]
    if "response_headers" in column_names:
        print("response_headers already exists")
    else:
        cursor.execute("""
        ALTER TABLE api_captures ADD COLUMN response_headers TEXT
    """)
        print("response_headers column added successfully")

    if "captured_at" in column_names:
        print("captured_at already exists")
    else:
        cursor.execute("""
           ALTER TABLE api_captures
           ADD COLUMN captured_at TEXT""")
        print("captured_at column added successfully")

    cursor.execute("""UPDATE api_captures
    SET captured_at = CURRENT_TIMESTAMP
    WHERE captured_at IS NULL""")
    connection.commit()
    connection.close()

add_new_column()
#print("mime_type added successfully")
#print(get_api_capture())

connection = get_db_connection()

cursor = connection.cursor()

cursor.execute("PRAGMA index_list(api_captures)")

indexes = cursor.fetchall()

print(indexes)

connection.close()