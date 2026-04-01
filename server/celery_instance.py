# celery_instance.py
from celery import Celery
from generate_pdf.estimate.generate import generate_estimate_pdf
from generate_pdf.release_order.generate import generate_release_order_pdf
from generate_pdf.insertion_order.generate import generate_insertion_order_pdf
from server.settings import CELERY_BROKER_URL

celery = Celery(__name__, broker=CELERY_BROKER_URL)

@celery.task(name="celery_worker.generate_estimate_task")
def generate_estimate_task(estimate_id: int):
    """
    Celery task to generate and store a PDF for the given estimate.
    """
    return generate_estimate_pdf(estimate_id)


@celery.task(name="celery_worker.generate_ro_task")
def generate_ro_task(release_order_id: int, approval_status):
    return generate_release_order_pdf(release_order_id, approval_status)


@celery.task(name="celery_worker.generate_io_task")
def generate_io_task(insertion_order_id: int):
    return generate_insertion_order_pdf(insertion_order_id)


__all__ = ["celery", "generate_estimate_task", "generate_ro_task", "generate_io_task"]

