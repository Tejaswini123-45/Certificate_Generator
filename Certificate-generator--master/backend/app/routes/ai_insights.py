from fastapi import APIRouter, Depends, HTTPException
from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import List, Dict, Any
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage

from app.database import get_database
from app.models.admin import AdminInDB
from app.middleware.auth_middleware import get_current_active_admin
from app.config import get_settings

router = APIRouter(prefix="/ai-insights", tags=["AI Insights"])
settings = get_settings()

class AIInsightsService:
    """AI-powered insights for admin dashboard"""
    
    def __init__(self):
        self.llm = ChatGroq(
            groq_api_key=settings.groq_api_key,
            model_name=settings.groq_model,
            temperature=0.3
        )
    
    async def generate_event_insights(self, event_data: Dict, participants_data: List[Dict]) -> str:
        """Generate AI insights for event performance"""
        
        system_prompt = """You are an expert data analyst for certificate generation platforms.
        Analyze event performance and provide actionable insights for event organizers.
        Focus on: participation rates, engagement patterns, optimization suggestions."""
        
        human_prompt = f"""
        Analyze this event data and provide insights:
        
        Event: {event_data.get('name')}
        Total Participants: {event_data.get('total_participants', 0)}
        Claimed Certificates: {event_data.get('claimed_count', 0)}
        Claim Rate: {(event_data.get('claimed_count', 0) / max(event_data.get('total_participants', 1), 1)) * 100:.1f}%
        
        Recent Participants Sample: {participants_data[:10]}
        
        Provide 3-5 key insights and actionable recommendations.
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        response = await self.llm.ainvoke(messages)
        return response.content
    
    async def analyze_processing_logs(self, logs: List[Dict]) -> str:
        """Analyze processing logs for optimization insights"""
        
        system_prompt = """You are a data processing optimization expert.
        Analyze Excel processing logs and identify patterns, issues, and improvement opportunities."""
        
        human_prompt = f"""
        Analyze these processing logs:
        
        Recent Processing Results: {logs}
        
        Identify:
        1. Common data quality issues
        2. Processing efficiency patterns
        3. Recommendations for better data preparation
        4. Potential automation improvements
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        response = await self.llm.ainvoke(messages)
        return response.content

ai_service = AIInsightsService()

@router.get("/event/{event_id}")
async def get_event_insights(
    event_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Get AI-powered insights for a specific event"""
    
    # Verify event ownership
    event = await db.events.find_one({
        "_id": ObjectId(event_id),
        "admin_id": current_admin.id
    })
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    # Get participants data
    participants_cursor = db.participants.find({"event_id": event_id}).limit(50)
    participants = await participants_cursor.to_list(length=50)
    
    try:
        insights = await ai_service.generate_event_insights(
            {**event, "_id": str(event["_id"])},
            participants
        )
        
        return {
            "event_id": event_id,
            "insights": insights,
            "generated_at": "now"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI insights generation failed: {str(e)}")

@router.get("/processing-analysis")
async def get_processing_analysis(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Get AI analysis of recent processing logs"""
    
    # Get recent processing logs for admin's events
    admin_events = await db.events.find({"admin_id": current_admin.id}).to_list(length=100)
    event_ids = [str(event["_id"]) for event in admin_events]
    
    logs_cursor = db.processing_logs.find({
        "event_id": {"$in": event_ids}
    }).sort("processed_at", -1).limit(20)
    
    logs = await logs_cursor.to_list(length=20)
    
    if not logs:
        return {
            "analysis": "No processing logs available yet. Upload some Excel files to get AI insights!",
            "generated_at": "now"
        }
    
    try:
        analysis = await ai_service.analyze_processing_logs(logs)
        
        return {
            "analysis": analysis,
            "logs_analyzed": len(logs),
            "generated_at": "now"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing analysis failed: {str(e)}")

@router.get("/dashboard-summary")
async def get_dashboard_summary(
    db: AsyncIOMotorDatabase = Depends(get_database),
    current_admin: AdminInDB = Depends(get_current_active_admin)
):
    """Get AI-powered dashboard summary"""
    
    # Get admin's events and stats
    events = await db.events.find({"admin_id": current_admin.id}).to_list(length=100)
    
    total_events = len(events)
    total_participants = sum(event.get("total_participants", 0) for event in events)
    total_claimed = sum(event.get("claimed_count", 0) for event in events)
    
    # Get recent activity
    recent_logs = await db.processing_logs.find({
        "event_id": {"$in": [str(event["_id"]) for event in events]}
    }).sort("processed_at", -1).limit(5).to_list(length=5)
    
    system_prompt = """You are an executive dashboard analyst. 
    Create a concise, professional summary highlighting key metrics and trends."""
    
    human_prompt = f"""
    Generate an executive summary for this admin's certificate platform:
    
    Total Events: {total_events}
    Total Participants: {total_participants}
    Total Certificates Claimed: {total_claimed}
    Overall Claim Rate: {(total_claimed / max(total_participants, 1)) * 100:.1f}%
    
    Recent Activity: {len(recent_logs)} processing sessions
    
    Provide a brief, actionable summary with key insights.
    """
    
    try:
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=human_prompt)
        ]
        
        response = await ai_service.llm.ainvoke(messages)
        
        return {
            "summary": response.content,
            "metrics": {
                "total_events": total_events,
                "total_participants": total_participants,
                "total_claimed": total_claimed,
                "claim_rate": round((total_claimed / max(total_participants, 1)) * 100, 1)
            },
            "generated_at": "now"
        }
    
    except Exception as e:
        return {
            "summary": f"Dashboard overview: {total_events} events, {total_participants} participants, {total_claimed} certificates claimed.",
            "metrics": {
                "total_events": total_events,
                "total_participants": total_participants,
                "total_claimed": total_claimed,
                "claim_rate": round((total_claimed / max(total_participants, 1)) * 100, 1)
            },
            "generated_at": "now"
        }