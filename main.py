from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List
import sqlite3

app = FastAPI(title="Employee Management API", version="1.0")

# ---------------- Database ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            position TEXT NOT NULL,
            salary REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ---------------- Models ----------------
class EmployeeIn(BaseModel):
    name: str = Field(..., min_length=2)
    position: str = Field(..., min_length=2)
    salary: float = Field(..., gt=0)

class EmployeeOut(EmployeeIn):
    id: int

# ---------------- Routes ----------------
@app.get("/")
def root():
    return {"status": "Employee API running"}

@app.get("/employees", response_model=List[EmployeeOut])
def get_employees():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.post("/employees", status_code=201)
def create_employee(employee: EmployeeIn):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO employees (name, position, salary) VALUES (?, ?, ?)",
        (employee.name, employee.position, employee.salary)
    )
    conn.commit()
    conn.close()
    return {"message": "Employee created successfully"}

@app.put("/employees/{emp_id}")
def update_employee(emp_id: int, employee: EmployeeIn):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE employees SET name=?, position=?, salary=? WHERE id=?",
        (employee.name, employee.position, employee.salary, emp_id)
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Employee not found")

    conn.close()
    return {"message": "Employee updated successfully"}

@app.delete("/employees/{emp_id}")
def delete_employee(emp_id: int):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employees WHERE id=?", (emp_id,))
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        raise HTTPException(status_code=404, detail="Employee not found")

    conn.close()
    return {"message": "Employee deleted successfully"}
