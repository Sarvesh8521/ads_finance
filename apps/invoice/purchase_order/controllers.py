import os
import mimetypes
from datetime import datetime
from fastapi import UploadFile
from fastapi.responses import StreamingResponse
from apps.helpers.download_helpers import wait_for_file
from fastapi import HTTPException
from server.settings import PDF_DIRECTORY
from apps.invoice.models import PurchaseOrder, Estimate
from apps.invoice.purchase_order.schemas import PurchaseOrderCreate
from sqlalchemy.orm import Session


def upload_purchase_order(po_data: PurchaseOrderCreate, user, db: Session):
    estimate = db.query(Estimate).filter(Estimate.id == po_data.estimate_id).first()
    if estimate.status == 'uploaded':
        raise HTTPException(status_code=400, detail="Bad Request - Already Uploaded")
    if po_data.po_amount < estimate.gross_total:
        raise HTTPException(status_code=400, detail="Bad Request - PO Amount is less than Estimate Amount")

    dt_now = datetime.now()
    timestamp = dt_now.strftime("%d%m%y_%H%M%S")
    file = po_data.po_file
    filename = f"purchase_order_{po_data.estimate_id}_{timestamp}{po_data.extension}"
    upload_dir = os.path.join(PDF_DIRECTORY, "PurchaseOrders")
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, filename)
    with open(file_path, "wb") as f:
        f.write(file.file.read())

    estimate.po_amount = po_data.po_amount
    estimate.po_number = po_data.po_number
    estimate.po_status = "uploaded"
    estimate.po_date = po_data.po_date
    estimate.po_pdf_path = upload_dir
    estimate.po_filename = filename
    estimate.po_uploaded_by = user["id"]
    db.commit()
    db.refresh(estimate)
    return estimate


async def download_purchase_order(estimate_id: int, db: Session):
    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    if not estimate:
        raise HTTPException(status_code=404, detail="PO not found.")
    if estimate.po_status != "uploaded":
        raise HTTPException(status_code=404, detail="PO not found.")

    upload_dir: str = estimate.po_pdf_path
    filename: str = estimate.po_filename
    pdf_filepath: str = os.path.join(upload_dir, filename)
    print({"pdf_filepath": pdf_filepath, "filename": estimate.filename})
    file_ready = await wait_for_file(pdf_filepath)
    if not file_ready:
        raise HTTPException(status_code=404, detail="PDF file missing from disk.")
    media_type, _ = mimetypes.guess_type(pdf_filepath)
    if media_type is None:
        media_type = "application/octet-stream"  # Fallback for unknown types

    return StreamingResponse(
        open(pdf_filepath, mode="rb"),
        media_type=media_type,
        headers={"Content-Disposition": f'inline; filename="{filename}"'})
