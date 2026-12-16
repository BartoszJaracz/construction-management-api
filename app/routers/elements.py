from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import ProgrammingError
from sqlalchemy import text
from app.database import get_db
from app.schemas.element import (
          ElementResponse,
          ElementCreate,
          ElementWithoutCalculationsResponse,
          ElementMessageResponse
     )
from app.schemas.calculation import CalculationResponse
from app.schemas.exceptions import (
          element_not_found,
          latest_calculation_not_found,
          project_not_found,
          database_error
     )
from app.services.element_service import (
     get_top5_elements as get_top5_elements_service,
     get_elements_without_calculations as get_elements_without_calculations_service,
     get_element as get_element_service,
     create_element as create_element_service,
     delete_element as delete_element_service,
     update_element_dimensions as update_element_dimensions_service
)
from app.services.calculation_service import (
     get_latest_calculation as get_latest_calculation_service
)
from app.schemas.common import MessageResponse
from app.dependencies import get_current_user, require_admin
import logging

logger = logging.getLogger(__name__)


router = APIRouter(
     prefix="/elements",
     tags=["Elements"]
)

#get top 5 elements
@router.get(
     "",
     response_model=list[ElementResponse],
     status_code=status.HTTP_200_OK
)
def get_top5_elements(
     db: Session = Depends(get_db)
     ) -> list[ElementResponse]:
     
     return get_top5_elements_service(db)
     
#get elements without calculations
@router.get(
     "/without-calcs",
     response_model=list[ElementWithoutCalculationsResponse],
     status_code=status.HTTP_200_OK
)
def get_elements_without_calculations(
     db: Session = Depends(get_db)
) -> list[ElementWithoutCalculationsResponse]:
     
     return get_elements_without_calculations_service(db)
          
#get element with ElementId
@router.get(
     "/{element_id}",
     response_model=ElementResponse,
     status_code=status.HTTP_200_OK
)
def get_element(
     element_id: int,
     db: Session = Depends(get_db)
     ) -> ElementResponse:
     
     result = get_element_service(db, element_id)
     
     if result is None:
          element_not_found(element_id) 
     
     return ElementResponse(**result)

#get LATEST calculations with ElementId
@router.get(
     "/{element_id}/calculations/latest",
     status_code=status.HTTP_200_OK,
     response_model=CalculationResponse
)
def get_latest_calculation(
     element_id: int,
     db: Session= Depends(get_db)
) -> CalculationResponse:
     result = get_latest_calculation_service(db, element_id)
      
     if result is None:
          latest_calculation_not_found(element_id)
     
     return CalculationResponse(**result)

#create new element
@router.post(
     "",
     response_model=ElementMessageResponse,
     status_code=status.HTTP_201_CREATED
)
def create_element(
     element: ElementCreate,
     current_user = Depends(get_current_user),
     db: Session = Depends(get_db)
) -> ElementMessageResponse:
     try:
          element_data = element.model_dump(mode="json")
          element_id = create_element_service(db, element_data)
          
     except ProgrammingError as e:
          if "50001" in str(e):
               project_not_found(element.ProjectId)
          logger.exception("Database error")
          database_error("Cannot create new element")
     
     except Exception:
          logger.exception("Database error")
          database_error("Cannot create new element")
          
     return ElementMessageResponse(
          ElementId=element_id,
          message="Element created successfully"
     )
        
#delete element
@router.delete(
     "/{element_id}",
     status_code=status.HTTP_204_NO_CONTENT
)
def delete_element(
     element_id: int,
     current_user = Depends(require_admin),
     db: Session = Depends(get_db)
) -> None:
     try:
          deleted = delete_element_service(db, element_id)
     
     except Exception:
          logger.exception("Database error")
          raise HTTPException(
               status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
               detail= f"Cannot delete Element with ID {element_id}"
          )
          
     if deleted == 0:
          element_not_found(element_id)
          
     
#update element dimensions
@router.put(
     "/{element_id}/dimensions",
     response_model=MessageResponse,
     status_code=status.HTTP_200_OK
)
def update_element_dimensions(
     element_id: int,
     new_dimensions: str,
     current_user = Depends(get_current_user),
     db: Session = Depends(get_db)
) -> MessageResponse:
     try:
          updated = update_element_dimensions_service(
               db,
               element_id,
               new_dimensions
          )
               
     except Exception:
          logger.exception("Database error")
          raise HTTPException(
               status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
               detail=f"Cannot update element with ID {element_id}"
          )
     
     if updated == 0:
          element_not_found(element_id)
     
     return MessageResponse(
          message=f"Dimensions of element {element_id} updated successfully."
     )