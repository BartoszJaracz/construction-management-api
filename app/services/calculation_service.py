from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional, Any

def get_latest_calculation(
     db: Session,
     element_id: int
) -> Optional[dict[str, Any]]:
     
     result = db.execute(
          text("""
               SELECT * FROM vw_LatestCalculationsPerElement vlcpe
               WHERE vlcpe.ElementId = :element_id AND vlcpe.isLatest = 1;    
          """),
          {"element_id": element_id}
     )
     row = result.fetchone()
     
     if row is None:
          return None
     
     return dict(row._mapping)