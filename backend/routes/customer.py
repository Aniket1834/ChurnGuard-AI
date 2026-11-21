
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    UploadFile,
    File,
)
from sqlalchemy.orm import Session

import pandas as pd

from backend.database.dependencies import get_db
from backend.models.customer import Customer
from backend.models.prediction import Prediction
from backend.models.user import UserRole
from backend.core.dependencies import require_roles
from backend.schemas.customer import CustomerCreate, CustomerResponse

from backend.services.customer_import_service import (
    read_import_file,
    validate_import_dataframe,
    filter_existing_customers,
)

from backend.services.prediction_service import (
    customer_to_model_input,
    predict_churn,
)


router = APIRouter(
    prefix="/api/customers",
    tags=["Customers"]
)

MODEL_VERSION = "churnguard_xgboost_v1"

IMPORT_MAX_SIZE = 10 * 1024 * 1024  # 10 MB


# ==========================================================
# CREATE CUSTOMER + AUTOMATIC CHURN PREDICTION
# Admin and Data Scientist
# ==========================================================

@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(
            require_roles(
                UserRole.ADMIN,
                UserRole.DATA_SCIENTIST
            )
        )
    ]
)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db)
):
    existing_customer = db.query(Customer).filter(
        Customer.customer_id == customer_data.customer_id
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer ID already exists"
        )

    try:
        # STEP 1: Create customer
        new_customer = Customer(
            **customer_data.model_dump()
        )

        db.add(new_customer)

        # Generate database ID without committing
        db.flush()

        # STEP 2: Prepare model input
        model_input = customer_to_model_input(new_customer)

        # STEP 3: Generate churn prediction
        prediction_results = predict_churn(model_input)

        if len(prediction_results) != 1:
            raise ValueError(
                "Expected exactly one prediction for the customer."
            )

        result = prediction_results[0]

        # STEP 4: Save prediction
        prediction_record = Prediction(
            customer_id=new_customer.id,
            predicted_churn=result["predicted_churn"],
            churn_probability=result["churn_probability"],
            risk_level=result["risk_level"],
            model_version=MODEL_VERSION,
        )

        db.add(prediction_record)

        # STEP 5: Commit customer and prediction together
        db.commit()

        db.refresh(new_customer)

        return new_customer

    except Exception as exc:
        db.rollback()

        if isinstance(exc, HTTPException):
            raise

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Customer creation and prediction failed: {str(exc)}"
        )


# ==========================================================
# BULK CUSTOMER IMPORT
# CSV and XLSX
# Admin and Data Scientist
# ==========================================================

@router.post(
    "/import",
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            require_roles(
                UserRole.ADMIN,
                UserRole.DATA_SCIENTIST
            )
        )
    ]
)
async def import_customers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    filename = file.filename or ""

    extension = filename.lower().rsplit(".", 1)[-1]

    if extension not in {"csv", "xlsx"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV and XLSX files are supported."
        )

    try:
        file_content = await file.read(IMPORT_MAX_SIZE + 1)

        if len(file_content) > IMPORT_MAX_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size must not exceed 10 MB."
            )

        if not file_content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty."
            )

        # STEP 1: Read uploaded file
        dataframe = read_import_file(
            filename,
            file_content
        )

        # STEP 2: Validate uploaded records
        valid_records, invalid_records, file_duplicates = (
            validate_import_dataframe(dataframe)
        )

        # STEP 3: Check database duplicates
        new_records, database_duplicates = (
            filter_existing_customers(
                valid_records,
                db
            )
        )

        if not new_records:
            return {
                "message": "No new customers available for import.",
                "filename": filename,
                "total_rows": len(dataframe),
                "imported_customers": 0,
                "predictions_generated": 0,
                "invalid_rows": len(invalid_records),
                "file_duplicates": len(file_duplicates),
                "database_duplicates": len(database_duplicates),
                "invalid_records": invalid_records,
                "duplicate_ids_in_file": file_duplicates,
                "database_duplicate_records": database_duplicates,
            }

        # STEP 4: Insert customers
        new_customers = [
            Customer(**record)
            for record in new_records
        ]

        db.add_all(new_customers)

        # Generate database IDs without committing
        db.flush()

        # STEP 5: Prepare batch model input
        model_inputs = [
            customer_to_model_input(customer)
            for customer in new_customers
        ]

        batch_input = pd.concat(
            model_inputs,
            ignore_index=True
        )

        # STEP 6: Generate batch predictions
        prediction_results = predict_churn(batch_input)

        if len(prediction_results) != len(new_customers):
            raise ValueError(
                "Prediction count does not match imported customer count."
            )

        # STEP 7: Save predictions
        prediction_records = []

        for customer, result in zip(
            new_customers,
            prediction_results
        ):
            prediction_records.append(
                Prediction(
                    customer_id=customer.id,
                    predicted_churn=result["predicted_churn"],
                    churn_probability=result["churn_probability"],
                    risk_level=result["risk_level"],
                    model_version=MODEL_VERSION,
                )
            )

        db.add_all(prediction_records)

        # STEP 8: Commit customers and predictions together
        db.commit()

        return {
            "message": "Customer import and predictions completed successfully.",
            "filename": filename,
            "total_rows": len(dataframe),
            "imported_customers": len(new_customers),
            "predictions_generated": len(prediction_records),
            "invalid_rows": len(invalid_records),
            "file_duplicates": len(file_duplicates),
            "database_duplicates": len(database_duplicates),
            "invalid_records": invalid_records,
            "duplicate_ids_in_file": file_duplicates,
            "database_duplicate_records": database_duplicates,
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Customer import failed: {str(exc)}"
        )

    finally:
        await file.close()


# ==========================================================
# GET ALL CUSTOMERS WITH PAGINATION
# Admin, Data Scientist and Retention Manager
# ==========================================================

@router.get(
    "/",
    response_model=list[CustomerResponse],
    dependencies=[
        Depends(
            require_roles(
                UserRole.ADMIN,
                UserRole.DATA_SCIENTIST,
                UserRole.RETENTION_MANAGER
            )
        )
    ]
)
def get_customers(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skip cannot be negative"
        )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Limit must be between 1 and 100"
        )

    customers = (
        db.query(Customer)
        .filter(Customer.is_active == True)
        .order_by(Customer.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return customers


# ==========================================================
# GET CUSTOMER BY DATABASE ID
# Admin, Data Scientist and Retention Manager
# ==========================================================

@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    dependencies=[
        Depends(
            require_roles(
                UserRole.ADMIN,
                UserRole.DATA_SCIENTIST,
                UserRole.RETENTION_MANAGER
            )
        )
    ]
)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_active == True
    ).first()

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    return customer


# ==========================================================
# UPDATE CUSTOMER
# Admin and Retention Manager
# ==========================================================

@router.put(
    "/{customer_id}",
    response_model=CustomerResponse,
    dependencies=[
        Depends(
            require_roles(
                UserRole.ADMIN,
                UserRole.RETENTION_MANAGER
            )
        )
    ]
)
def update_customer(
    customer_id: int,
    customer_data: CustomerCreate,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_active == True
    ).first()

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    duplicate = db.query(Customer).filter(
        Customer.customer_id == customer_data.customer_id,
        Customer.id != customer_id
    ).first()

    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer ID already exists"
        )

    try:
        for key, value in customer_data.model_dump().items():
            setattr(customer, key, value)

        db.commit()
        db.refresh(customer)

        return customer

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Customer update failed: {str(exc)}"
        )


# ==========================================================
# DELETE CUSTOMER (SOFT DELETE)
# Admin only
# ==========================================================

@router.delete(
    "/{customer_id}",
    dependencies=[
        Depends(
            require_roles(
                UserRole.ADMIN
            )
        )
    ]
)
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.id == customer_id,
        Customer.is_active == True
    ).first()

    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )

    customer.is_active = False

    db.commit()

    return {
        "message": "Customer deactivated successfully"
    }
