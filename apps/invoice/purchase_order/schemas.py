import os
import magic
from pydantic import BaseModel
from fastapi import Form, UploadFile, File, HTTPException
from datetime import date


def validate_mime_type(file: UploadFile) -> str:
    ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "application/pdf"}
    mime = magic.from_buffer(file.file.read(2048), mime=True)
    file.file.seek(0)  # Reset file pointer after reading
    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid file type: {mime}")
    return mime


class PurchaseOrderCreate(BaseModel):
    estimate_id: int 
    po_date: date
    po_number: str
    po_file: UploadFile
    filename: str
    extension: str
    po_amount: float

    @classmethod
    def as_form( cls, estimate_id: int = Form(...), po_date: date = Form(...), po_number: str = Form(...),
                po_amount: float = Form(...), po_file: UploadFile = File(...)):
        validate_mime_type(po_file)
        filename = po_file.filename
        _, extension = os.path.splitext(filename)
        extension = extension.lower()
        if extension not in {".jpg", ".jpeg", ".png", ".pdf"}:
            raise HTTPException(status_code=400, detail="Allowed extensions for "
                                                        "upload file are jpg, jpeg, png & pdf")
        return cls(estimate_id=estimate_id,po_date=po_date, po_number=po_number, po_amount=po_amount,
                   po_file=po_file, filename=filename, extension=extension)
       