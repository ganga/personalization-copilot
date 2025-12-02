from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict

from services.member_service import MemberService
from services.trigger_service import TriggerService
from services.interaction_service import InteractionService
from models.preference_engine import PreferenceEngine
from models.message_generator import MessageGenerator
from dotenv import load_dotenv
load_dotenv()

from llm.factory import create_llm_client

app = FastAPI(title="Apree Personalization Copilot")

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

@app.get("/members")
def list_members():
    return member_service.list_members()

@app.get("/triggers")
def list_triggers():
    return trigger_service.list_triggers()

@app.post("/personalize")
def personalize(req: PersonalizeRequest) -> Dict:
    member = member_service.get_member(req.member_id)
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")

    trigger = trigger_service.get_trigger(req.trigger_id)
    if not trigger:
        raise HTTPException(status_code=404, detail="Trigger not found")

    email_events = interaction_service.get_email_events_for_member(req.member_id)

    pref_result = preference_engine.infer(member, email_events, trigger)
    if isinstance(pref_result, dict) and "preferences" in pref_result:
        preferences = pref_result["preferences"]
        shap_explanation = pref_result.get("shap_explanation")
    else:
        preferences = pref_result
        shap_explanation = None
    personalized_message = message_generator.generate(member, trigger, preferences)
    generic_message = trigger["defaultGenericMessage"]

    explanation = [
        f"Chosen channel: {preferences['channel']}",
        f"Tone: {preferences['tone']}",
        f"Send time: {preferences['send_time']}",
        f"Length: {preferences['length']}",
        f"Motivation style: {preferences['motivation_style']}"
    ]

    return {
        "member": member,
        "trigger": trigger,
        "preferences": preferences,
        "generic_message": generic_message,
        "personalized_message": personalized_message,
        "explanation": explanation,
        "llm_provider": llm_provider_name,
    }

