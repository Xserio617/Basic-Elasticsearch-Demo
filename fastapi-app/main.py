from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from rabbitmq_producer import publish_log
from search_es import search_logs
import uvicorn

app = FastAPI(title="Log Processing API", version="1.0.0")

# Static files ve templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


class LogMessage(BaseModel):
    message: str
    level: str = "INFO"


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Ana sayfa - Web arayüzü"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api")
async def api_info():
    """API bilgileri (JSON)"""
    return {
        "service": "FastAPI Log Producer",
        "status": "running",
        "endpoints": {
            "GET /": "Web arayüzü",
            "POST /log": "Send a log message to RabbitMQ",
            "GET /search": "Search logs in Elasticsearch",
            "GET /docs": "API documentation"
        }
    }


@app.post("/log")
async def create_log(log: LogMessage):
    """
    FastAPI receives log request and publishes to RabbitMQ
    Example: { "message": "User logged in", "level": "INFO" }
    """
    try:
        success = publish_log(log.dict())
        if success:
            return {
                "status": "success",
                "message": "Log sent to RabbitMQ",
                "data": log.dict()
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to publish to RabbitMQ")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/search")
async def search(q: str):
    """
    Search logs in Elasticsearch
    Example: GET /search?q=logged
    """
    try:
        results = search_logs(q)
        return {
            "status": "success",
            "query": q,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
