from pydantic import BaseModel, field_validator
import json

class SaveRequest(BaseModel):
    save: str

    @field_validator('save')
    def validate_json(cls, v):
        try:
            json.loads(v)
            return v
        except json.JSONDecodeError:
            raise ValueError('Invalid JSON format')