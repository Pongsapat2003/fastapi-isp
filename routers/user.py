from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import pymysql
import os

router = APIRouter(
    prefix="/user",
    tags=["User"],
    responses={404: {"message": "Not found"}}
)

# เชื่อมต่อ MySQL ด้วยค่าจาก .env
def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", ""),
        port=int(os.getenv("DB_PORT", 3306)),
        cursorclass=pymysql.cursors.DictCursor
    )

class User(BaseModel):
    name: str
    age: int

@router.get("/")
async def get_users():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM user_db")
            users = cursor.fetchall()
    return users

@router.get("/{user_id}")
async def get_user(user_id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM user_db WHERE id=%s", (user_id,))
            user = cursor.fetchone()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
    return user

@router.post("/")
async def create_user(user: User):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO user_db (name, age) VALUES (%s, %s)",
                (user.name, user.age)
            )
            conn.commit()
            user_id = cursor.lastrowid
            cursor.execute("SELECT * FROM user_db WHERE id=%s", (user_id,))
            new_user = cursor.fetchone()
    return new_user

@router.put("/{user_id}")
async def edit_user(user_id: int, user: User):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE user_db SET name=%s, age=%s WHERE id=%s",
                (user.name, user.age, user_id)
            )
            conn.commit()
            cursor.execute("SELECT * FROM user_db WHERE id=%s", (user_id,))
            updated_user = cursor.fetchone()
            if not updated_user:
                raise HTTPException(status_code=404, detail="User not found")
    return updated_user

@router.delete("/{user_id}")
async def delete_user(user_id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM user_db WHERE id=%s", (user_id,))
            user = cursor.fetchone()
            if not user:
                raise HTTPException(status_code=404, detail="User not found")
            cursor.execute("DELETE FROM user_db WHERE id=%s", (user_id,))
            conn.commit()
    return user
