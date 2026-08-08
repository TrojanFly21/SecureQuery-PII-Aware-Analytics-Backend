from pathlib import Path
from uuid import uuid4

import pandas as pd

from sqlalchemy.orm import Session

from models.dataset import Dataset
from services.pii_detector import PIIDetector
import csv 



class DatasetService:

    def __init__(self):
        self.pii_detector = PIIDetector()
        
    def read_dataset(
        self,
        file_path: str
    ) -> pd.DataFrame:
        

        if file_path.endswith(".csv"):
            return pd.read_csv(file_path)

        if (
            file_path.endswith(".xlsx")
            or file_path.endswith(".xls")
        ):
            return pd.read_excel(file_path)

        raise ValueError(
            "Unsupported file format"
        )
    
    def process_upload(
        self,
        db: Session,
        owner_id: int,
        uploaded_file_path: str
    ):
        
        df = self.read_dataset(
            uploaded_file_path
        )

        if df.empty:
            raise ValueError("Dataset is empty")

        if df.columns.duplicated().any():
            raise ValueError("Duplicate column names detected")

        sanitized_df, pii_columns = (
            self.pii_detector
            .sanitize_dataframe(df)
        )
        
        sanitized_dir = Path(
            "storage/sanitized"
        )

        sanitized_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        sanitized_file = (
            sanitized_dir
            / f"{uuid4()}.csv"
        )

        sanitized_df.to_csv(
            sanitized_file,
            index=False
        )
        dataset = Dataset(
            owner_id=owner_id,
            original_file_path=uploaded_file_path,
            sanitized_file_path=str(
                sanitized_file
            ),
            pii_columns=pii_columns
        )

        db.add(dataset)

        db.commit()

        db.refresh(dataset)
        
        return {
            "dataset_id": dataset.id,
            "rows": len(df),
            "columns": len(df.columns),
            "pii_columns": pii_columns
        }


 
class FileValidation:
  
    
    def validate_file(
        self,
        file_path:str):
        
        
        with open(file_path, mode='r', newline='', encoding='utf-8') as f:
              reader = csv.reader(f)
              headers = next(reader)             
        val = None 
        for i in headers:
            t=headers.count(i)
            if t>1:
                val = True
                break  
        if val:
            return False
        else:
            return True