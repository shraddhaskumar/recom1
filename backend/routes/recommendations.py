from fastapi import APIRouter
from ..models import RecommendationRequest
from recom.backend.recommendations.recommender import recommend_activities
from recom.backend.routes.history_store import log_recommendation

router = APIRouter()

@router.post("/recommendations")
def recommend(payload: RecommendationRequest):
    recommendations = recommend_activities(
        top_k=payload.top_k,
        preferred_modality=payload.modality,
        username=payload.username
    )
    log_recommendation(payload.username, recommendations)
    return {
        "username": payload.username,
        "recommendations": recommendations
    }
