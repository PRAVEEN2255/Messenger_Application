import sqlite3 as sql
def data_insert(name,user_name,password,email,mobile):
    conn = sql.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users(full_name,user_name,email,password,phone) VALUES (?,?,?,?,?,?,?)",
                   (name,user_name,email,password,mobile))
    conn.commit()
    conn.close()

def user_verification(username,password):
    conn = sql.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_name = ? AND password = ?",
                   (username,password))
    conn.commit()
    conn.close()