from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import List, Dict, Any
import google.generativeai as genai

from app.database import get_database
from app.models.admin import AdminInDB
from app.middleware.auth_middleware import get_current_active_admin
from app.config import get_settings

router = APIRouter(prefix="/ai-insights", tags=["AI Insights"])
settings = get_settings()

if settings.gemini_api_key:
    genai.configure(api_key=settings.gemini_api_key)


class AIInsightsService:
    """AI-powered insights using Gemini"""

    def _get_model(self):
        return genai.GenerativeModel(settings.gemini_model)

    async def generate_event_insights(self, event_data: Dict, participants_data: List[Dict]) -> str:
        model = self._get_model()
        prompt = f"""You are an expert data analyst for certificate generation platforms.
Analyze this event data and provide 3-5 key insights and actionable recommendations.

Event: {event_data.get('name')}
Total Participants: {event_data.get('total_participants', 0)}
Claimed Certificates: {event_data.get('claimed_count', 0)}
Claim Rate: {(event_data.get('claimed_count', 0) / max(event_data.get('total_participants', 1), 1)) * 100:.1f}%
Recent Participants Sample: {participants_data[:10]}"""

        response = model.generate_content(prompt)
        return response.text

    async def analyze_processing_logs(self, logs: List[Dict]) -> str:
        model = self._get_model()
        prompt = f"""You are a data processing optimization expert.
Analyze these Excel processing logs and identify:
1. Common data quality issues
2. Processing efficiency patterns
3. Recommendations for better data preparation

Logs: {logs}"""

        response = model.generate_content(prompt)
        return response.text


ai_service = AIInsightsService()


@router.get("/event/{event_id}")
async def get_event_insights(
    event_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    event = await db.events.find_one({"_id": ObjectId(event_id), "admin_id": current_admin.id})
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    participants_cursor = db.participants.find({"event_id": event_id}).limit(50)
    participants = await participants_cursor.to_list(length=50)

    try:
        insights = await ai_service.generate_event_insights(
            {**event, "_id": str(event["_id"])}, participants
        )
        return {"event_id": event_id, "insights": insights, "generated_at": "now"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI insights generation failed: {str(e)}")


@router.get("/processing-analysis")
async def get_processing_analysis(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    admin_events = await db.events.find({"admin_id": current_admin.id}).to_list(length=100)
    event_ids = [str(event["_id"]) for event in admin_events]

    logs_cursor = db.processing_logs.find({"event_id": {"$in": event_ids}}).sort("processed_at", -1).limit(20)
    logs = await logs_cursor.to_list(length=20)

    if not logs:
        return {"analysis": "No processing logs available yet.", "generated_at": "now"}

    try:
        analysis = await ai_service.analyze_processing_logs(logs)
        return {"analysis": analysis, "logs_analyzed": len(logs), "generated_at": "now"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing analysis failed: {str(e)}")


@router.get("/dashboard-summary")
async def get_dashboard_summary(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    events = await db.events.find({"admin_id": current_admin.id}).to_list(length=100)
    total_events = len(events)
    total_participants = sum(e.get("total_participants", 0) for e in events)
    total_claimed = sum(e.get("claimed_count", 0) for e in events)
    claim_rate = round((total_claimed / max(total_participants, 1)) * 100, 1)

    try:
        model = ai_service._get_model()
        prompt = f"""Generate a brief executive summary for a certificate platform admin:
Total Events: {total_events}
Total Participants: {total_participants}
Certificates Claimed: {total_claimed}
Claim Rate: {claim_rate}%

Keep it concise and actionable."""
        response = model.generate_content(prompt)
        summary = response.text
    except Exception:
        summary = f"Dashboard: {total_events} events, {total_participants} participants, {total_claimed} certificates claimed."

    return {
        "summary": summary,
        "metrics": {
            "total_events": total_events,
            "total_participants": total_participants,
            "total_claimed": total_claimed,
            "claim_rate": claim_rate
        },
        "generated_at": "now"
    }
