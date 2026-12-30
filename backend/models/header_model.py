from pydantic import BaseModel

class ApiHeader(BaseModel):
    name : str
    value : str