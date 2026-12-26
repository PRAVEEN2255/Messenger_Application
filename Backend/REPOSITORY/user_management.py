import sqlite3 as sql
from datetime import datetime
from zoneinfo import ZoneInfo

def data_insert(name, user_name, password, email, mobile, profile_picture):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO Users(full_name, user_name, email, password, phone, profile_picture)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (name, user_name, email, password, str(mobile), profile_picture)
        )
        conn.commit()
        return {"message": "Sign-up successful!"}
    except sql.IntegrityError:
        return {"message": "Username or email already exists."}
    finally:
        conn.close()

def user_verification(username, password):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            SELECT id, full_name, user_name, email, phone
            FROM Users
            WHERE user_name = ? AND password = ?
            """,
            (username, password),
        )
        r = cursor.fetchone()
        return r
    finally:
        conn.close()



def save_message(
    sender_id: int,
    receiver_id: int,
    message_type: str = "text",
    text_content: str |None = None,
    media_data: bytes | None = None,
    file_name: str | None = None,
    mime_type: str | None = None,
    tz_name: str = "Asia/Kolkata",
):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    current_time = datetime.now(ZoneInfo(tz_name)).strftime("%Y-%m-%d %H:%M:%S")

    try:
        cursor.execute(
            """
            INSERT INTO Messages (
                sender_id, receiver_id, message_type,
                text_content, media_data, file_name, mime_type,created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?,?)
            """,
            (
                sender_id,
                receiver_id,
                message_type,
                text_content,
                media_data,
                file_name,
                mime_type,
                current_time
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_chat_history(user1_id: int, user2_id: int):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT message_id, sender_id, receiver_id, message_type,
                   text_content, file_name, mime_type, is_read, created_at
            FROM Messages
            WHERE (sender_id = ? AND receiver_id = ?)
               OR (sender_id = ? AND receiver_id = ?)
            ORDER BY created_at ASC
            """,
            (user1_id, user2_id, user2_id, user1_id),
        )
        rows = cursor.fetchall()
        return [
            {
                "message_id": r[0],
                "sender_id": r[1],
                "receiver_id": r[2],
                "message_type": r[3],
                "text_content": r[4],
                "file_name": r[5],
                "mime_type": r[6],
                "is_read": bool(r[7]),
                "created_at": r[8],
                "media_url": f"/messages/{r[0]}/media" if r[5] else None,
            }
            for r in rows
        ]
    finally:
        conn.close()


def get_recent_chats(user_id: int):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            WITH RankedMessages AS (
                SELECT
                    message_id,
                    CASE
                        WHEN sender_id = ? THEN receiver_id
                        ELSE sender_id
                    END AS other_user_id,
                    message_type,
                    text_content,
                    file_name,
                    created_at,
                    is_read,
                    sender_id,
                    ROW_NUMBER() OVER (
                        PARTITION BY CASE
                            WHEN sender_id = ? THEN receiver_id
                            ELSE sender_id
                        END
                        ORDER BY message_id DESC
                    ) AS rn
                FROM Messages
                WHERE sender_id = ? OR receiver_id = ?
            )
            SELECT
                u.id,
                u.full_name,
                u.user_name,
                r.message_id,
                r.message_type,
                r.text_content,
                r.file_name,
                r.created_at,
                (
                    SELECT COUNT(*)
                    FROM Messages m
                    WHERE m.sender_id = u.id
                      AND m.receiver_id = ?
                      AND m.is_read = 0
                ) AS unread_count
            FROM RankedMessages r
            JOIN Users u ON u.id = r.other_user_id
            WHERE r.rn = 1
            ORDER BY r.message_id DESC
            """,
            (user_id, user_id, user_id, user_id, user_id),
        )
        rows = cursor.fetchall()
        return [
            {
                "user_id": row[0],
                "full_name": row[1],
                "user_name": row[2],
                "last_message_id": row[3],
                "last_message_type": row[4],
                "last_message": row[5] if row[5] else f"Sent a {row[4]}" + (f": {row[6]}" if row[6] else ""),
                "last_message_time": row[7],
                "unread_count": row[8],
            }
            for row in rows
        ]
    finally:
        conn.close()


def search_users_by_username(query: str, current_user_id: int):
    conn = sql.connect("./DATABASE/Messenger.db")
    cursor = conn.cursor()

    try:
        search_term = f"%{query}%"
        cursor.execute(
            """
            SELECT id, full_name, user_name
            FROM Users
            WHERE (user_name LIKE ? OR full_name LIKE ?)
              AND id != ?
            LIMIT 20
            """,
            (search_term, search_term, current_user_id),
        )
        rows = cursor.fetchall()
        return [
            {
                "user_id": row[0],
                "full_name": row[1],
                "user_name": row[2],
            }
            for row in rows
        ]
    finally:
        conn.close()
