from pydantic import BaseModel,Field
from models.header_model import ApiHeader
class APICapture(BaseModel):
    method : str
    url : str
    status : int
    mime_type : str | None=None
    request_headers : list[ApiHeader] = Field(default_factory=list)
    response_headers : list[ApiHeader] = Field(default_factory=list)
    request_body    : str | None=None
    response_body   : str | None=None



