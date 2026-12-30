from pydantic import BaseModel


class AIAnalysis(BaseModel):
    purpose: str
    status: str
    status_explanation:str
    observations:list[str]
    qa_recommendations: list[str]

class AIExplanationResponse(BaseModel):
    success:bool
    analysis:AIAnalysis