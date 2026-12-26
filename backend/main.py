from backend.schemas.response_schema import CustomerResponse
from fastapi import FastAPI, HTTPException

from backend.schemas.request_schemas import CustomerQuery
from backend.services.rag_services import generate_safe_rag_response
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
app = FastAPI(
    title="ResolveAI API",
    description="Intelligent Customer Support Automation Platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to ResolveAI API!",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "ResolveAI"
    }
@app.post("/query", response_model=CustomerResponse)
def customer_query(request: CustomerQuery):
    logger.info("Received customer query")

    try:
        answer = generate_safe_rag_response(request.query)

        logger.info("Customer query processed successfully")

        return {
            "customer_query": request.query,
            "resolveai_response": answer,
            "status": "success"
        }

    except Exception:
        logger.exception("Error while processing customer query")

        raise HTTPException(
            status_code=500,
            detail="Unable to process your query. Please try again later."
        )