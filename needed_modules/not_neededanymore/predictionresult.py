from dataclasses import dataclass,field
from typing import Optional
from datetime import datetime
from pydantic import BaseModel,
@dataclass
class predictionresult(BaseModel):
    filename:Optional[str]=None
    status:str
    request_id:Optional[str]=None
    prediction:Optional[AnalysisDetails]=None
    execution_time:float
    created_at:str=field(default_factory=lambda:datetime.now().isoformat())
    error_message:Optional[str]=None

