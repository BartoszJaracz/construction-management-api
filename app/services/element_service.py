from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Any

def get_top5_elements(
     db: Session
     ) -> list[dict[str, Any]]:
     result = db.execute(
          text("""SELECT TOP 5 *
               FROM StructuralElement se
               ORDER BY se.CreatedAt DESC;""")
     )
     
     return [
          dict(row._mapping)
          for row in result.all()
     ]
     
def get_elements_without_calculations(
     db: Session
) -> list[dict[str, Any]]:
     result = db.execute(
          text("""SELECT * FROM vw_ElementsWithoutCalculations vewc;""")
     )
     
     return [
          dict(row._mapping)
          for row in result.all()
     ]
     
def get_element(
     db: Session,
     element_id: int
) -> Optional[dict[str, Any]]:
     result = db.execute(
          text("""
               SELECT * FROM StructuralElement se
               WHERE se.ElementId = :element_id;
          """),
          {"element_id": element_id}
     )
     row = result.fetchone()
     
     if row is None:
          return None
     
     return dict(row._mapping)

def create_element(
     db: Session,
     element_data: dict
) -> int:
     try:
          result = db.execute(
               text("""
                    EXEC sp_AddStructuralElement
                         @ProjectId = :ProjectId,
                         @ElementTypeId = :ElementTypeId,
                         @Name = :Name,
                         @Dimensions = :Dimensions,
                         @TechnicalParameters = :TechnicalParameters;
               """),
               element_data
          )
          element_id = result.scalar()
          db.commit()
          return element_id
     
     except Exception:
          db.rollback()
          raise
     
def delete_element(
     db: Session,
     element_id: int
) -> int:
     try:
          result = db.execute(
               text("""
                    DELETE FROM StructuralElement
                    WHERE ElementId = :element_id;
               """),
               {"element_id": element_id}
          )
          db.commit()
          return result.rowcount
     
     except Exception:
          db.rollback()
          raise
     
def update_element_dimensions(
     db: Session,
     element_id: int,
     new_dimensions_data: str
) -> int:
     try:
          result = db.execute(
               text("""
                    UPDATE StructuralElement
                    SET Dimensions = :new_dimensions
                    WHERE ElementId = :element_id
               """),
               {
                    "element_id": element_id,
                    "new_dimensions": new_dimensions_data
               }
          )
          db.commit()
          return result.rowcount
          
     except Exception:
          db.rollback()
          raise