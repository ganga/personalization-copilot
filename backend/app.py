from typing import Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from dotenv import load_dotenv

from services.member_service import MemberService
from services.trigger_service import TriggerService
from services.interaction_service import InteractionService
from models.preference_engine import PreferenceEngine
from models.message_generator import MessageGenerator
from llm.factory import create_llm_client

# Load .env (for LLM_PROVIDER, LLM_MODEL_PATH, etc.)
load_dotenv()

app = FastAPI(title="Apree Personalization Copilot")

# --- CORS for Next.js UI on localhost:3000 ---

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Services & engines ---

member_service = MemberService()
trigger_service = TriggerService()
interaction_service = InteractionService()
preference_engine = PreferenceEngine()

llm_client = create_llm_client()
llm_provider_name = llm_client.__class__.__name__
message_generator = MessageGenerator(llm_client)


class PersonalizeRequest(BaseModel):
    member_id: str
    trigger_id: str


# --- Endpoints ---


@app.get("/members")
def list_members():
    """
    Return all demo members.
    """
    return member_service.list_members()


@app.get("/triggers")
def list_triggers():
    """
    Return all available outreach triggers.
    """
    return trigger_service.list_triggers()


@app.post("/personalize")
def personalize(req: PersonalizeRequest) -> Dict:
    """
    Main endpoint:
    - Look up member & trigger
    - Pull historical email events
    - Infer preferences (channel, tone, send time, etc.)
    - Ask the LLM to generate a personalized message
    - Return generic vs personalized + explanation
    """
    # 1) Fetch member
    member = member_service.get_member(req.member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    # 2) Fetch trigger
    trigger = trigger_service.get_trigger(req.trigger_id)
    if not trigger:
        raise HTTPException(status_code=404, detail="Trigger not found")

    # 3) Fetch historical email events for feature engineering
    email_events = interaction_service.get_email_events_for_member(req.member_id)

    # 4) Infer preferences + explanation
    pref_result = preference_engine.infer(member, email_events, trigger)

    # New contract: PreferenceEngine returns {"preferences": {...}, "explanation": [...]}
    if isinstance(pref_result, dict) and "preferences" in pref_result:
        preferences = pref_result["preferences"]
        explanation = pref_result.get("explanation", [])
    else:
        # Backward-compatible fallback in case infer() returns plain preferences
        preferences = pref_result
        explanation = []

    # 5) Generate personalized message
    personalized_message = message_generator.generate(member, trigger, preferences)

    # 6) Generic message from trigger
    generic_message = trigger["defaultGenericMessage"]

    # 7) Response payload
    return {
        "member": member,
        "trigger": trigger,
        "preferences": preferences,
        "generic_message": generic_message,
        "personalized_message": personalized_message,
        "explanation": explanation,
        "llm_provider": llm_provider_name,
    }


@app.get("/health")
def health():
    """
    Simple health check.
    """
    return {"status": "ok", "llm_provider": llm_provider_name}
