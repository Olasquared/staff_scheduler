from pydantic import BaseModel

class Staff(BaseModel):
    name: str
    role: str

class Shift(BaseModel):
    staff_id: int
    shift_time: str

class AIRequest(BaseModel):
    question: str
