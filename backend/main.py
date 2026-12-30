from fastapi import FastAPI,Query,HTTPException
import sqlite3
from utils.sanitizer import sanitize_headers,sanitize_url,sanitize_body
from fastapi.middleware.cors import CORSMiddleware
from models.api_models import APICapture
from database import create_table,insert_api_capture,get_api_capture,get_db_connection,get_api_capture_by_id
from ai.api_explainer import explain_api_call
from models.ai_models import AIExplanationResponse

app=FastAPI(title="API Visualizer Backend")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
create_table()

@app.get("/")
def get_api():
    return{
        "message":"API Visualizer Backend is running"
}

@app.post("/api/captures")
def api_capture(capture:APICapture):
    response_headers=[header.model_dump() for header in capture.response_headers]
    sanitize_response=sanitize_headers(response_headers)
    request_headers=[header.model_dump() for header in capture.request_headers]
    sanitize_request=sanitize_headers(request_headers)
    sanitize_capture_url =sanitize_url(capture.url)
    sanitize_request_body=sanitize_body(capture.request_body)
    sanitize_response_body=sanitize_body(capture.response_body)
    sanitize_capture=capture.model_copy(
        update={
            "url":sanitize_capture_url,
            "request_headers": sanitize_request,
            "response_headers": sanitize_response,
            "request_body":sanitize_request_body,
            "response_body": sanitize_response_body
            
        }
    )
    capture_id = insert_api_capture(sanitize_capture)

    return {
        "id":capture_id,
        **sanitize_capture.model_dump()
    }

@app.get("/api/captures")
def get_all_captures(limit: int=Query(default=10, ge=1,le=100),status :int | None=None,offset : int=Query(default=0,ge=0)):
    records = get_api_capture(limit,status,offset)
    return records

@app.get("/health")
def health_check():
    connection = get_db_connection()

    try:
        connection.execute("SELECT 1")
        return {
            "status": "healthy",
            "database": "connected"
        }
    except (sqlite3.Error, RuntimeError):
        return{
            "status": "unhealthy",
            "database": "disconnected"
        }
    finally:
        if "connection" in locals():
            connection.close()

@app.post("/api/ai/explain",response_model=AIExplanationResponse)
def explain_captured_api(capture: APICapture):
    analysis=explain_api_call(capture.model_dump())

    return{
        "success":True,
        "analysis": analysis
    }

@app.post("/api/ai/explain/{capture_id}",response_model=AIExplanationResponse)
def explain_saved_api(capture_id: int):

    capture= get_api_capture_by_id(capture_id)

    if capture is None:
        raise HTTPException(
            status_code=404,
            detail="API capture not found"
        )

    analysis=explain_api_call(capture)

    return{
        "success":True,
        "analysis":analysis
    }