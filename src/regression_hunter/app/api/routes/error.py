from sqlmodel import Session
from fastapi import APIRouter, Depends, status
from regression_hunter.app.db.session import get_session
from regression_hunter.app.models.error import ErrorEvent
from src.regression_hunter.app.schemas.error import ErrorEventRead, ErrorEventCreate
from regression_hunter.app.workers.connection import error_queue
from regression_hunter.app.workers.tasks import process_error_event

error_router = APIRouter()

@error_router.post("",response_model=ErrorEventRead,status_code=status.HTTP_201_CREATED)
async def create_error(payload:ErrorEventCreate,session:Session = Depends(get_session)):
    error = ErrorEvent(**payload.model_dump()) 
    session.add(error)
    session.commit()
    session.refresh(error)

    job = error_queue.enqueue(process_error_event,error.id)

    return error


