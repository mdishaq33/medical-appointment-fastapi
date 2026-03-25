from pydantic import BaseModel

class Doctor(BaseModel):
    id: int
    name: str
    specialization: str

class Appointment(BaseModel):
    id: int
    patient_name: str
    doctor_id: int
    time: str