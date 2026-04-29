import json
import os
from datetime import datetime
from pathlib import Path
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.analyzer import analyze_review_text, summarize_reviews
from backend.database import init_db, save_review, get_all_reviews

app = FastAPI(title="Google Review Analyzer", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def create_dashboard_from_reviews(reviews: List[dict]) -> dict:
    counts = {"positive": 0, "negative": 0, "neutral": 0}
    for item in reviews:
        sentiment = item.get("sentiment", "neutral").lower()
        if sentiment in counts:
            counts[sentiment] += 1
    total = len(reviews)
    overall_score = round((counts["positive"] / total) * 100, 1) if total else 0.0

    return {
        "total_reviews": total,
        "counts": counts,
        "overall_score": overall_score,
    }


class AnalyzeRequest(BaseModel):
    reviews: List[str] = Field(..., description="A list of review texts to analyze")


class ReviewItem(BaseModel):
    text: str
    sentiment: str
    reason: str
    timestamp: str


class AnalyzeResponse(BaseModel):
    reviews: List[ReviewItem]
    total_reviews: int
    counts: dict
    overall_score: float
    summary: str


@app.on_event("startup")
def startup_event():
    init_db()


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze_reviews(request: AnalyzeRequest):
    if not request.reviews:
        raise HTTPException(status_code=400, detail="No reviews were provided for analysis.")

    cleaned_reviews = [text.strip() for text in request.reviews if text.strip()]
    if not cleaned_reviews:
        raise HTTPException(status_code=400, detail="Please provide at least one valid review text.")

    analysis_results = []
    for review_text in cleaned_reviews:
        try:
            result = analyze_review_text(review_text)
        except Exception as error:
            raise HTTPException(status_code=500, detail=str(error))

        timestamp = datetime.utcnow().isoformat()
        save_review(
            text=review_text,
            sentiment=result["sentiment"],
            reason=result["reason"],
            timestamp=timestamp,
        )

        analysis_results.append(
            {
                "text": review_text,
                "sentiment": result["sentiment"],
                "reason": result["reason"],
                "timestamp": timestamp,
            }
        )

    summary = summarize_reviews(cleaned_reviews)
    dashboard = create_dashboard_from_reviews(analysis_results)

    return {
        "reviews": analysis_results,
        "total_reviews": dashboard["total_reviews"],
        "counts": dashboard["counts"],
        "overall_score": dashboard["overall_score"],
        "summary": summary,
    }


@app.get("/reviews")
def get_reviews():
    reviews = get_all_reviews()
    dashboard = create_dashboard_from_reviews(reviews)
    return {
        "reviews": reviews,
        "total_reviews": dashboard["total_reviews"],
        "counts": dashboard["counts"],
        "overall_score": dashboard["overall_score"],
    }


@app.exception_handler(HTTPException)
def http_exception_handler(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(Exception)
def global_exception_handler(request, exc):
    return JSONResponse(status_code=500, content={"error": "Server error: {}".format(str(exc))})


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if not FRONTEND_DIR.exists():
    raise RuntimeError(f"Frontend directory not found: {FRONTEND_DIR}")

app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
