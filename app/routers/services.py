import sqlite3
from fastapi import APIRouter , Depends, HTTPException, status
from app.database import get_db
from app.schemas import ServiceCreate, ServiceResponse

router = APIRouter(prefix = "/services" , tags = ["services"])

@router.get("", response_model=list[ServiceResponse])
def list_services(db: sqlite3.Connection = Depends(get_db)):
    rows = db.execute("SELECT id, name, owner_team, created_at FROM services ORDER BY id").fetchall()
    return [dict(row) for row in rows]

@router.post("", response_model = ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(payload: ServiceCreate, db: sqlite3.Connection = Depends(get_db)):
    try:
        with db:
            cursor = db.execute(
                "INSERT INTO services (name, owner_team) VALUES ( ?, ?)",
                (payload.name, payload.owner_team),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Service name already exists",
        )
    row = db.execute(
        "SELECT id, name, owner_team, created_at FROM services WHERE id = ?",
        (cursor.lastrowid,),
    ).fetchone()
    return dict(row) 