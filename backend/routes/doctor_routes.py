from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database.database import get_db
from backend.schemas import DoctorRecordsRequest
from backend.services.user_service import authenticate_user
from backend.services.cloud_storage_service import retrieve_patient_records

router = APIRouter(prefix="/doctors", tags=["Doctor Module"])


@router.post("/patients/{patient_id}/records")
def retrieve_patient_records_endpoint(
    patient_id: str,
    request: DoctorRecordsRequest,
    db: Session = Depends(get_db)
):
    # Step 1: Authenticate the doctor.
    try:
        doctor = authenticate_user(
            db,
            request.username,
            request.password
        )
    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password."
        )

    # Step 2: Verify the user's role.
    if doctor.user_type != "Doctor":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Only doctors can retrieve patient records."
        )

    # Step 3: Retrieve patient records.
    try:
        records = retrieve_patient_records(patient_id)

        return {
            "message": "Patient records retrieved successfully.",
            "patient_id": patient_id,
            "total_records": len(records),
            "records": records
        }

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))