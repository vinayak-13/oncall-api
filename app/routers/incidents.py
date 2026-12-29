import sqlite3
from fastapi import APIRouter, Depends, HTTPException, Query, status
from app.database import get_db
from app.schemas import IncidentCreate, IncidentResponse, IncidentStatus, SeverityLevel

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.post("", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
def create_incident(payload: IncidentCreate, db: sqlite3.Connection = Depends(get_db)):
    service = db.execute("SELECT id FROM services WHERE id = ?", (payload.service_id,)).fetchone()
    if service is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Service not found",
        )
    with db:
        cursor = db.execute(
            "INSERT INTO incidents (service_id, title, severity) VALUES (?, ?, ?)",
            (payload.service_id, payload.title, payload.severity),
        )
    row = db.execute(
        "SELECT id, service_id, title, severity, status, created_at, resolved_at FROM incidents WHERE id =?",
        (cursor.lastrowid,),
    ).fetchone()
    return dict(row)        
    


@router.get("", response_model=list[IncidentResponse])
def list_incidents(
    status_filter: IncidentStatus | None = Query(default=None, alias="status"),
    severity: SeverityLevel | None = Query(default=None),
    db: sqlite3.Connection = Depends(get_db),
):
    query = "SELECT id, service_id, title, severity, status, created_at, resolved_at FROM incidents WHERE 1=1"
    params: list = []

    if status_filter is not None:
        query += " AND status =?"
        params.append(status_filter)
    if severity is not None:
        query += " AND severity =?"
        params.append(severity)    

    query += " ORDER BY id"
    rows = db.execute(query, params).fetchall()
    return [dict(row) for row in rows]

@router.patch("/{incident_id}/acknowledge", response_model=IncidentResponse)
def acknowledge_incident(incident_id: int, db: sqlite3.Connection = Depends(get_db)):
    with db:
        cursor = db.execute(
            "UPDATE incidents SET status = 'acknowledged' WHERE id = ? AND status = 'open'",
            (incident_id,),
        )

    if cursor.rowcount == 0:
        existing = db.execute(
            "SELECT status FROM incidents WHERE id = ?",
            (incident_id,),
        ).fetchone()
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found",
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot acknowledge incident with status '{existing['status']}'",
        )

    updated = db.execute(
        "SELECT id, service_id, title, severity, status, created_at, resolved_at FROM incidents WHERE id = ?",
        (incident_id,),
    ).fetchone()
    return dict(updated)


@router.patch("/{incident_id}/resolve", response_model=IncidentResponse)
def resolve_incident(incident_id: int, db: sqlite3.Connection = Depends(get_db)):
    with db:
        cursor = db.execute(
            "UPDATE incidents SET status = 'resolved', resolved_at = datetime('now') WHERE id = ? AND status != 'resolved'",
            (incident_id,),
        )

    if cursor.rowcount == 0:
        existing = db.execute(
            "SELECT status FROM incidents WHERE id = ?",
            (incident_id,),
        ).fetchone()
        if existing is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Incident not found",
            )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Incident is already resolved",
        )

    updated = db.execute(
        "SELECT id, service_id, title, severity, status, created_at, resolved_at FROM incidents WHERE id = ?",
        (incident_id,),
    ).fetchone()
    return dict(updated)    

        