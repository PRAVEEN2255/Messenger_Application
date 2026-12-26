import  sqlite3 as sql
conn = sql.connect("Messenger.db")
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS Users(
    id INTEGER PRIMARY KEY AUTOINCREMENT, 
    full_name TEXT NOT NULL,
    user_name TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    phone TEXT NOT NULL,
    profile_picture BLOB,
    created_at DEFAULT DATE
    )""")
#cursor.execute("""UPDATE Users SET created_at = datetime(created_at, '+5 hours', '+30 minutes')""")


cursor.execute("PRAGMA foreign_keys = ON;")
cursor.execute("""CREATE TABLE IF NOT EXISTS Messages (
    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    receiver_id INTEGER NOT NULL,
    message_type TEXT NOT NULL DEFAULT 'text', 
    text_content TEXT,                           
    media_data BLOB,                             
    file_name TEXT,                             
    mime_type TEXT,                              
    is_read INTEGER DEFAULT 0,                   
    created_at TEXT NOT NULL,
    FOREIGN KEY (sender_id) REFERENCES Users(id),
    FOREIGN KEY (receiver_id) REFERENCES Users(id)
)""")
#cursor.execute("""UPDATE Messages SET created_at = datetime(created_at, '+5 hours', '+30 minutes');""")

conn.commit()
conn.close()