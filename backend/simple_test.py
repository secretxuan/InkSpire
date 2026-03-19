#!/usr/bin/env python3
"""
简单的数据库测试 - 使用绝对路径
"""
import sqlite3
import os

# 使用绝对路径
db_path = '/Users/bytedance/workspace/InkSpire/backend/data/inkspire.db'

print(f"Database path: {db_path}")
print(f"Directory exists: {os.path.exists('/Users/bytedance/workspace/InkSpire/backend/data/')}")
print(f"File exists: {os.path.exists(db_path)}")

# 创建简单的SQLite连接测试
try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 创建用户表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # 插入测试用户
    hashed_pw = "hashed_password_here"
    cursor.execute(
        "INSERT INTO users (username, email, hashed_password) VALUES (?, ?, ?)",
        ("testuser", "test@example.com", hashed_pw)
    )

    conn.commit()

    # 查询用户
    cursor.execute("SELECT * FROM users WHERE username = ?", ("testuser",))
    user = cursor.fetchone()

    if user:
        print(f"✓ 用户创建成功: {user[1]} (ID: {user[0]})")
        print(f"  Email: {user[2]}")

    conn.close()
    print("✓ SQLite数据库测试成功")

except Exception as e:
    print(f"✗ 错误: {e}")
