from pydantic import BaseModel

class SaveRequest(BaseModel):
    save: str