import sqlite3

# Подключение к базе данных (создаётся файл users.db)
conn = sqlite3.connect('users.db', check_same_thread=False)
cursor = conn.cursor()

# Создаём таблицу пользователей, если её нет
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    first_name TEXT,
    username TEXT,
    age INTEGER,
    weight REAL,
    height REAL,
    gender TEXT,
    goal TEXT
)
''')
conn.commit()

def user_exists(user_id):
    """Проверяет, есть ли пользователь в базе"""
    cursor.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
    return cursor.fetchone() is not None

def add_user(user_id, first_name, username):
    """Добавляет нового пользователя"""
    cursor.execute("INSERT OR IGNORE INTO users (user_id, first_name, username) VALUES (?, ?, ?)",
                   (user_id, first_name, username))
    conn.commit()

def save_user_data(user_id, field, value):
    """Сохраняет любое поле пользователя"""
    cursor.execute(f"UPDATE users SET {field} = ? WHERE user_id = ?", (value, user_id))
    conn.commit()

def get_user_data(user_id, field):
    """Получает значение поля пользователя"""
    cursor.execute(f"SELECT {field} FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    return row[0] if row else None

def get_full_user(user_id):
    """Получает все данные пользователя"""
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    return cursor.fetchone()
