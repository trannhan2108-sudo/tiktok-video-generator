from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models, database
from ..services import xml_parser
from typing import List

router = APIRouter(
    prefix="/invoices",
    tags=["invoices"]
)

@router.post("/fetch/start")
async def start_fetch_process(
    background_tasks: BackgroundTasks,
    username: str = Form(...), 
    password: str = Form(...), 
    tax_code: str = Form(...),
    from_date: str = Form(...),
    to_date: str = Form(...),
    db: Session = Depends(database.get_db)
):
    """
    Initiates the background job to fetch invoices from TCT.
    """
    # In a real app, this should be a BackgroundTask
    # For now, we'll try to instantiate the connector and return a status
    
    from ..services.tct_connector import TCTConnector

    background_tasks.add_task(
        TCTConnector().login_and_fetch, 
        username, password, tax_code, from_date, to_date
    )
    
    return {
        "status": "initiated", 
        "message": "Đã mở trình duyệt! Vui lòng kiểm tra cửa sổ Chrome...", 
        "params": {"tax_code": tax_code}
    }

@router.get("/fetch/status")
async def get_fetch_status():
    from ..services.tct_connector import TCTConnector
    connector = TCTConnector()
    return {
        "status": connector.status,
        "message": connector.message,
        "progress": connector.progress
    }

@router.get("/dashboard/stats")
async def get_dashboard_stats(db: Session = Depends(database.get_db)):
    # Mock data for now, eventually this will query the DB
    # Example logic:
    total_invoices = db.query(models.Invoice).count()
    pending_count = db.query(models.Invoice).filter(models.Invoice.status == "new").count()
    risk_count = db.query(models.Invoice).filter(models.Invoice.risk_level != "none").count()
    
    # Calculate revenue (Total Amount) for current month (Mock logic)
    total_revenue = db.query(func.sum(models.Invoice.total_amount)).scalar() or 0
    
    return {
        "total_invoices": total_invoices,
        "pending_count": pending_count,
        "risk_count": risk_count,
        "total_revenue": total_revenue
    }

@router.get("/", response_model=List[dict])
async def get_invoices(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    invoices = db.query(models.Invoice).offset(skip).limit(limit).all()
    # Simple serialization for now
    return [{"id": i.id, "invoice_number": i.invoice_number, "seller": i.seller_name, "total": i.total_amount, "date": i.date} for i in invoices]
