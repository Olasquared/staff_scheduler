from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import SessionLocal, staff_table, shift_table
from models import Staff, Shift, AIRequest
import os
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

app = FastAPI(title="Staff Scheduling + AI Recommendations")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Add staff member
@app.post("/staff")
def add_staff(staff: Staff, db: Session = Depends(get_db)):
    ins = staff_table.insert().values(name=staff.name, role=staff.role)
    db.execute(ins)
    db.commit()
    return {"message": f"Staff {staff.name} added successfully."}

# Assign shift
@app.post("/shift")
def assign_shift(shift: Shift, db: Session = Depends(get_db)):
    ins = shift_table.insert().values(staff_id=shift.staff_id, shift_time=shift.shift_time)
    db.execute(ins)
    db.commit()
    return {"message": f"Shift assigned to staff ID {shift.staff_id} at {shift.shift_time}"}

# AI Recommendation Endpoint using OpenRouter

@app.post("/recommend_shift")
def recommend_shift(request: AIRequest, db: Session = Depends(get_db)):
    # 1️⃣ Retrieve staff and shift data from DB
    staff = db.execute(staff_table.select()).fetchall()
    shifts = db.execute(shift_table.select()).fetchall()

    # Convert to simple lists for the AI prompt
    staff_names = [s.name for s in staff]
    shift_assignments = [f"{s.staff_id}: {s.shift_time}" for s in shifts]

    # 2️⃣ Build prompt for AI
    prompt = f"""
    Provide shift recommendations for this week.
    Staff: {', '.join(staff_names)}
    Current shifts assigned: {', '.join(shift_assignments)}
    """
    
    # 3️⃣ Call OpenRouter API
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "gpt-3.5-turbo",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 200
    }

    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail=response.text)
        result = response.json()
        ai_reply = result["choices"][0]["message"]["content"].strip()
        return {"recommendation": ai_reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
