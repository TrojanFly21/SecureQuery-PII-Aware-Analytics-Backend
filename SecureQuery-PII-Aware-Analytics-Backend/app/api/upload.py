from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter
from fastapi import Depends
from fastapi import File
from fastapi import UploadFile
from fastapi import HTTPException

from sqlalchemy.orm import Session

from models.dataset import Dataset

from db.session import get_db

from schemas.upload import UploadResponse,DatasetResponse

from services.dataset_service import (
    DatasetService,FileValidation
)

from api.dependencies import (
    get_current_user
)


router = APIRouter(
    prefix="/datasets",
    tags=["Dataset Upload"]
)

dataset_service = DatasetService()
file_validation = FileValidation()


@router.post(
    "/upload",
    # response_model=UploadResponse
)
async def upload_dataset(
    file: UploadFile = File(...),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    allowed_extensions = {
        ".csv",
        ".xlsx",
        ".xls"
    }

    extension = Path(
        file.filename
    ).suffix.lower()

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail="Only CSV and Excel files allowed"
        )
    
    upload_dir = Path(
        "storage/uploads"
    )
    
    upload_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    saved_file_path = (
        upload_dir
        / f"{uuid4()}{extension}"
    )

    with open(saved_file_path,"wb") as buffer:

        content = await file.read()         
        lines = content.splitlines()       
        data = b"\n".join(lines[1:])

        buffer.write(content)
        
    if not file_validation.validate_file(saved_file_path):
        raise HTTPException(detail={"message":f"no valid data found in {file.filename,extension} file"},status_code=400)
        
    if len(data) == 0 or len(content) == 0:
        raise HTTPException(detail={"message":f"no data  found in {file.filename,extension} file"},status_code=400)
    
    result = (
        dataset_service.process_upload(
            db=db,
            owner_id=current_user.id,
            uploaded_file_path=str(
                saved_file_path
            )
        )
    )

    return result



@router.get(
    "/get-dataset-details",
    # response_model=DatasetResponse
)
async def get_dataset(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    data_setid =  db.query(Dataset).filter(Dataset.owner_id == current_user.id).all()
    
    if data_setid:
        data_ids = [i.id for i in data_setid]
    else:
        data_ids = None 
        
    
    if data_ids:
        return {
            "dataset_id": data_ids
        }
    else:
        raise HTTPException(detail={"message":"No uploads found"},status_code=404)
                
        
    