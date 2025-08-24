from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import pymysql
import os

router = APIRouter(
    prefix="/book",
    tags=["Book"],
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

class Book(BaseModel):
    title: str
    price: float

@router.get("/")
async def get_books():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM book_db")
            books = cursor.fetchall()
    return books

@router.get("/{book_id}")
async def get_book(book_id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM book_db WHERE id=%s", (book_id,))
            book = cursor.fetchone()
            if not book:
                raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.post("")
async def create_book(book: Book):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "INSERT INTO book_db (title, price) VALUES (%s, %s)",
                (book.title, book.price)
            )
            conn.commit()
            book_id = cursor.lastrowid
            cursor.execute("SELECT * FROM book_db WHERE id=%s", (book_id,))
            new_book = cursor.fetchone()
    return new_book

@router.put("/{book_id}")
async def edit_book(book_id: int, book: Book):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "UPDATE book_db SET title=%s, price=%s WHERE id=%s",
                (book.title, book.price, book_id)
            )
            conn.commit()
            cursor.execute("SELECT * FROM book_db WHERE id=%s", (book_id,))
            updated_book = cursor.fetchone()
            if not updated_book:
                raise HTTPException(status_code=404, detail="Book not found")
    return updated_book

@router.delete("/{book_id}")
async def delete_book(book_id: int):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM book_db WHERE id=%s", (book_id,))
            book = cursor.fetchone()
            if not book:
                raise HTTPException(status_code=404, detail="Book not found")
            cursor.execute("DELETE FROM book_db WHERE id=%s", (book_id,))
            conn.commit()
    return book
