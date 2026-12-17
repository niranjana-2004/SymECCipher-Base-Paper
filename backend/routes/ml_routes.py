
from fastapi import APIRouter, HTTPException

from backend.ml_schemas import (
    AttritionPredictionRequest,
    AttritionPredictionResponse
)

from ml.predict import AttritionPredictor


router = APIRouter(
    prefix="/ml",
    tags=["Machine Learning"]
)


# Load the trained prediction pipeline
try:
    predictor = AttritionPredictor()
except Exception as error:
    predictor = None
    model_loading_error = str(error)
else:
    model_loading_error = None


@router.post(
    "/predict",
    response_model=AttritionPredictionResponse
)
def predict_attrition(
    request: AttritionPredictionRequest
):

    if predictor is None:
        raise HTTPException(
            status_code=503,
            detail=f"ML models could not be loaded: {model_loading_error}"
        )

    try:
        employee_data = request.model_dump()

        result = predictor.predict(employee_data)

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(error)}"
        )
