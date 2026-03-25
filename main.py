from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# -----------------------------
# Fake Database
# -----------------------------
doctors = []
appointments = []

# -----------------------------
# Models
# -----------------------------
class Doctor(BaseModel):
    id: int
    name: str
    specialization: str


class Appointment(BaseModel):
    id: int
    patient_name: str
    doctor_id: int
    time: str


# -----------------------------
# Helper Functions
# -----------------------------
def find_doctor(doctor_id: int):
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor
    return None


def find_appointment(appointment_id: int):
    for appt in appointments:
        if appt["id"] == appointment_id:
            return appt
    return None


# -----------------------------
# DOCTOR APIs (CRUD + Search)
# -----------------------------

# CREATE
@app.post("/doctors")
def add_doctor(doctor: Doctor):
    doctors.append(doctor.dict())
    return {"message": "Doctor added", "data": doctor}


# READ ALL (Search + Sorting + Pagination)
@app.get("/doctors")
def get_doctors(
    specialization: Optional[str] = None,
    sort_by: Optional[str] = None,
    skip: int = 0,
    limit: int = 5
):
    result = doctors

    # 🔍 SEARCH
    if specialization:
        result = [d for d in result if d["specialization"] == specialization]

    # 🔽 SORTING
    if sort_by == "name":
        result = sorted(result, key=lambda x: x["name"])
    elif sort_by == "id":
        result = sorted(result, key=lambda x: x["id"])

    # 📄 PAGINATION
    return result[skip: skip + limit]


# READ ONE
@app.get("/doctors/{doctor_id}")
def get_doctor(doctor_id: int):
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor


# UPDATE
@app.put("/doctors/{doctor_id}")
def update_doctor(doctor_id: int, updated: Doctor):
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    doctor.update(updated.dict())
    return {"message": "Doctor updated", "data": doctor}


# DELETE
@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int):
    global doctors
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    doctors = [d for d in doctors if d["id"] != doctor_id]
    return {"message": "Doctor deleted"}


# -----------------------------
# APPOINTMENT APIs (Workflow)
# -----------------------------

# CREATE (Multi-step workflow)
@app.post("/appointments")
def book_appointment(data: Appointment):

    # STEP 1: Check doctor exists
    doctor = find_doctor(data.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    # STEP 2: Prevent double booking
    for appt in appointments:
        if appt["doctor_id"] == data.doctor_id and appt["time"] == data.time:
            raise HTTPException(status_code=400, detail="Slot already booked")

    # STEP 3: Save
    appointments.append(data.dict())

    return {"message": "Appointment booked", "data": data}


# READ ALL
@app.get("/appointments")
def get_appointments():
    return appointments


# READ ONE
@app.get("/appointments/{appointment_id}")
def get_appointment(appointment_id: int):
    appt = find_appointment(appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appt


# DELETE
@app.delete("/appointments/{appointment_id}")
def delete_appointment(appointment_id: int):
    global appointments
    appt = find_appointment(appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")

    appointments = [a for a in appointments if a["id"] != appointment_id]
    return {"message": "Appointment deleted"}