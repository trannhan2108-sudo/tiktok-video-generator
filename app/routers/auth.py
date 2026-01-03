from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from .. import models, database
from pydantic import BaseModel

router = APIRouter(
    prefix="/auth",
    tags=["authentication"]
)

class UserLogin(BaseModel):
    email: str
    password: str

@router.post("/login")
async def login(email: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    # Simple mock login for now until password hashing is fully set up
    # In production, use bcrypt and JWT tokens
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        # For demo purposes, create the user if not exists (Auto Register)
        user = models.User(email=email, hashed_password=password, full_name="Admin User")
        db.add(user)
        db.commit()
        db.refresh(user)
        return {"status": "success", "message": "User created and logged in", "user": user.email}
    
    if user.hashed_password != password:
         raise HTTPException(status_code=400, detail="Incorrect email or password")

    return {"status": "success", "message": "Login successful", "user": user.email}
