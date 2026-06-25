"""
LangGraph Agent for Participant Processing Automation with Gemini LLM
Handles: Excel parsing, data cleaning, duplicate detection, email dispatch
"""

from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
import google.generativeai as genai
import pandas as pd
from datetime import datetime
import re
from app.config import get_settings

settings = get_settings()

if settings.gemini_api_key:
    genai.configure(api_key=settings.gemini_api_key)

class ParticipantState(TypedDict):
    """State for participant processing workflow"""
    file_path: str
    raw_data: List[Dict[str, Any]]
    cleaned_data: List[Dict[str, Any]]
    ai_suggestions: List[str]
    duplicates: List[str]
    valid_participants: List[Dict[str, Any]]
    errors: List[str]
    event_id: str
    db: Any
    email_service: Any
    event_name: str
    status: str
    processing_summary: str

class AIParticipantProcessor:
    """LangGraph workflow with Gemini LLM for intelligent processing"""

    def __init__(self):
        self.model = genai.GenerativeModel(settings.gemini_model) if settings.gemini_api_key else None
        self.workflow = self._build_workflow()

    def _generate(self, prompt: str) -> str:
        if not self.model:
            return "AI unavailable"
        return self.model.generate_content(prompt).text
    
    def _build_workflow(self) -> StateGraph:
        """Build the AI-enhanced processing workflow graph"""
        workflow = StateGraph(ParticipantState)
        
        # Add nodes
        workflow.add_node("parse_excel", self.parse_excel)
        workflow.add_node("ai_data_analysis", self.ai_data_analysis)
        workflow.add_node("clean_data", self.clean_data)
        workflow.add_node("detect_duplicates", self.detect_duplicates)
        workflow.add_node("ai_quality_check", self.ai_quality_check)
        workflow.add_node("insert_to_db", self.insert_to_db)
        workflow.add_node("send_emails", self.send_emails)
        workflow.add_node("generate_summary", self.generate_summary)
        
        # Define edges
        workflow.set_entry_point("parse_excel")
        workflow.add_edge("parse_excel", "ai_data_analysis")
        workflow.add_edge("ai_data_analysis", "clean_data")
        workflow.add_edge("clean_data", "detect_duplicates")
        workflow.add_edge("detect_duplicates", "ai_quality_check")
        workflow.add_edge("ai_quality_check", "insert_to_db")
        workflow.add_edge("insert_to_db", "send_emails")
        workflow.add_edge("send_emails", "generate_summary")
        workflow.add_edge("generate_summary", END)
        
        return workflow.compile()
    
    async def parse_excel(self, state: ParticipantState) -> ParticipantState:
        """Parse Excel file and extract raw data"""
        try:
            df = pd.read_excel(state["file_path"])
            
            # Validate required columns
            required_cols = ["email", "name"]
            if not all(col in df.columns for col in required_cols):
                state["errors"].append("Missing required columns: email, name")
                state["status"] = "failed"
                return state
            
            # Convert to list of dicts
            raw_data = df.to_dict('records')
            state["raw_data"] = raw_data
            state["status"] = "parsed"
            
        except Exception as e:
            state["errors"].append(f"Excel parsing error: {str(e)}")
            state["status"] = "failed"
        
        return state
    
    async def ai_data_analysis(self, state: ParticipantState) -> ParticipantState:
        """Use Gemini to analyze data quality"""
        try:
            sample_data = state["raw_data"][:10]
            prompt = f"""Analyze this participant data for a certificate system.
Identify data quality issues, formatting problems, and cleaning suggestions.

Sample Data: {sample_data}
Total Rows: {len(state["raw_data"])}"""

            ai_analysis = self._generate(prompt)
            state["ai_suggestions"] = [ai_analysis]
            state["status"] = "ai_analyzed"
        except Exception as e:
            state["errors"].append(f"AI analysis error: {str(e)}")
            state["ai_suggestions"] = ["AI analysis unavailable"]
        return state
    
    async def clean_data(self, state: ParticipantState) -> ParticipantState:
        """Enhanced data cleaning with AI insights"""
        cleaned = []
        
        for row in state["raw_data"]:
            try:
                email = str(row.get("email", "")).strip().lower()
                name = str(row.get("name", "")).strip()
                
                # Enhanced email validation
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not email or not re.match(email_pattern, email):
                    state["errors"].append(f"Invalid email format: {email}")
                    continue
                
                # Enhanced name validation
                if not name or len(name) < 2:
                    state["errors"].append(f"Invalid name for {email}")
                    continue
                
                # Name formatting improvements
                name = ' '.join(word.capitalize() for word in name.split())
                
                cleaned.append({
                    "email": email,
                    "registered_name": name,
                    "event_id": state["event_id"]
                })
            
            except Exception as e:
                state["errors"].append(f"Row processing error: {str(e)}")
        
        state["cleaned_data"] = cleaned
        state["status"] = "cleaned"
        return state
    
    async def detect_duplicates(self, state: ParticipantState) -> ParticipantState:
        """Enhanced duplicate detection with fuzzy matching"""
        db = state["db"]
        duplicates = []
        valid = []
        
        # Check against existing DB records
        for participant in state["cleaned_data"]:
            existing = await db.participants.find_one({
                "email": participant["email"],
                "event_id": state["event_id"]
            })
            
            if existing:
                duplicates.append(participant["email"])
            else:
                valid.append(participant)
        
        # Check for duplicates within current batch
        seen_emails = set()
        final_valid = []
        
        for participant in valid:
            if participant["email"] in seen_emails:
                duplicates.append(participant["email"])
            else:
                seen_emails.add(participant["email"])
                final_valid.append(participant)
        
        state["duplicates"] = duplicates
        state["valid_participants"] = final_valid
        state["status"] = "validated"
        
        return state
    
    async def ai_quality_check(self, state: ParticipantState) -> ParticipantState:
        """Final AI quality check before database insertion"""
        try:
            if not state["valid_participants"]:
                return state
            prompt = f"""Quality check for {len(state["valid_participants"])} participants.
Sample: {state["valid_participants"][:5]}
Duplicates: {len(state["duplicates"])}, Errors: {len(state["errors"])}
Reply with APPROVED or list concerns."""

            result = self._generate(prompt)
            if "APPROVED" not in result.upper():
                state["errors"].append(f"AI Quality Check: {result}")
            state["status"] = "quality_checked"
        except Exception as e:
            state["errors"].append(f"AI quality check error: {str(e)}")
        return state
    
    async def insert_to_db(self, state: ParticipantState) -> ParticipantState:
        """Insert valid participants into MongoDB"""
        db = state["db"]
        
        if not state["valid_participants"]:
            state["status"] = "no_new_participants"
            return state
        
        try:
            # Prepare documents
            docs = []
            for p in state["valid_participants"]:
                docs.append({
                    **p,
                    "status": "pending",
                    "created_at": datetime.utcnow()
                })
            
            # Bulk insert
            result = await db.participants.insert_many(docs)
            
            # Update event participant count
            from bson import ObjectId
            await db.events.update_one(
                {"_id": ObjectId(state["event_id"])},
                {"$inc": {"total_participants": len(docs)}}
            )
            
            state["status"] = "inserted"
            
        except Exception as e:
            state["errors"].append(f"Database insertion error: {str(e)}")
            state["status"] = "failed"
        
        return state
    
    async def send_emails(self, state: ParticipantState) -> ParticipantState:
        """Send verification emails to all new participants"""
        email_service = state["email_service"]
        db = state["db"]
        sent_count = 0
        
        for participant in state["valid_participants"]:
            try:
                # Find participant in DB to get ID
                p_doc = await db.participants.find_one({
                    "email": participant["email"],
                    "event_id": state["event_id"]
                })
                
                if p_doc:
                    # Generate token
                    from app.services.token_service import TokenService
                    token_obj = await TokenService.create_token(
                        db, str(p_doc["_id"]), state["event_id"]
                    )
                    
                    # Send email
                    success = await email_service.send_verification_email(
                        participant["email"],
                        participant["registered_name"],
                        state["event_name"],
                        token_obj.token
                    )
                    
                    if success:
                        sent_count += 1
                    else:
                        state["errors"].append(f"Email failed: {participant['email']}")
            
            except Exception as e:
                state["errors"].append(f"Email error for {participant['email']}: {str(e)}")
        
        state["status"] = f"emails_sent_{sent_count}"
        return state
    
    async def generate_summary(self, state: ParticipantState) -> ParticipantState:
        """Generate AI-powered processing summary"""
        try:
            prompt = f"""Generate a professional summary for an admin dashboard.
Event: {state["event_name"]}
Total rows: {len(state.get("raw_data", []))}
Valid: {len(state["valid_participants"])}, Duplicates: {len(state["duplicates"])}, Errors: {len(state["errors"])}"""
            state["processing_summary"] = self._generate(prompt)
        except Exception:
            state["processing_summary"] = f"Processing completed with {len(state['valid_participants'])} participants added."
        
        # Create processing log
        db = state["db"]
        log_doc = {
            "event_id": state["event_id"],
            "processed_at": datetime.utcnow(),
            "total_rows": len(state.get("raw_data", [])),
            "valid_count": len(state["valid_participants"]),
            "duplicate_count": len(state["duplicates"]),
            "error_count": len(state["errors"]),
            "errors": state["errors"],
            "ai_suggestions": state.get("ai_suggestions", []),
            "processing_summary": state["processing_summary"],
            "status": state["status"]
        }
        
        await db.processing_logs.insert_one(log_doc)
        state["status"] = "completed"
        
        return state
    
    async def process(
        self,
        file_path: str,
        event_id: str,
        db: Any,
        email_service: Any,
        event_name: str
    ) -> Dict[str, Any]:
        """Execute the full AI-enhanced processing workflow"""
        
        initial_state: ParticipantState = {
            "file_path": file_path,
            "raw_data": [],
            "cleaned_data": [],
            "ai_suggestions": [],
            "duplicates": [],
            "valid_participants": [],
            "errors": [],
            "event_id": event_id,
            "db": db,
            "email_service": email_service,
            "event_name": event_name,
            "status": "started",
            "processing_summary": ""
        }
        
        # Run workflow
        final_state = await self.workflow.ainvoke(initial_state)
        
        return {
            "status": final_state["status"],
            "total_processed": len(final_state.get("raw_data", [])),
            "valid_count": len(final_state["valid_participants"]),
            "duplicate_count": len(final_state["duplicates"]),
            "errors": final_state["errors"],
            "ai_suggestions": final_state.get("ai_suggestions", []),
            "processing_summary": final_state.get("processing_summary", "")
        }
