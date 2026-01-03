from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import uvicorn
import os
from .routers import auth, invoices
from . import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="TechInvoice Manager", version="1.0.0")

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Text templates
templates = Jinja2Templates(directory="app/templates")

app.include_router(auth.router)
app.include_router(invoices.router)

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/invoices/upload", response_class=HTMLResponse)
async def upload_invoice(request: Request):
    return templates.TemplateResponse("invoice_upload.html", {"request": request})

@app.get("/architecture", response_class=HTMLResponse)
async def architecture(request: Request):
    return templates.TemplateResponse("architecture.html", {"request": request})

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
