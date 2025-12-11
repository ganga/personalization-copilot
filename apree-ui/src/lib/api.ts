// src/lib/api.ts

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

// --------------------
// Types
// --------------------

export interface Member {
  id: string;
  name: string;
  age?: number;
  risk_level?: number;
  conditions?: string[];
  has_mobile?: boolean;
  has_app?: boolean;
  preferred_channel?: string | null;
}

export interface Trigger {
  id: string;
  name: string;
  description?: string;
  defaultGenericMessage: string;
  recommendedAction?: string;
}

export interface Preferences {
  tone: string;
  length: string;
  channel: string;
  send_time: string;
  motivation_style: string;
}

export interface EmailBody {
  greeting: string;
  paragraphs: string[];
  signature: string[];
}

export interface EmailMessage {
  subject: string;
  body: EmailBody;
}

export interface NonEmailMessage {
  body: {
    text: string;
  };
}

export interface PersonalizeResponse {
  member: Member;
  trigger: Trigger;
  preferences: Preferences;
  generic_message: string;
  personalized_message: EmailMessage | NonEmailMessage;
  explanation: string[];
  llm_provider: string;
}

// --------------------
// API functions
// --------------------

export async function getMembers(): Promise<Member[]> {
  const res = await fetch(`${API_BASE_URL}/members`);
  if (!res.ok) throw new Error("Failed to load members");
  return res.json();
}

export async function getTriggers(): Promise<Trigger[]> {
  const res = await fetch(`${API_BASE_URL}/triggers`);
  if (!res.ok) throw new Error("Failed to load triggers");
  return res.json();
}

export async function personalize(
  memberId: string,
  triggerId: string
): Promise<PersonalizeResponse> {
  const res = await fetch(`${API_BASE_URL}/personalize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      member_id: memberId,
      trigger_id: triggerId,
    }),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`Personalization failed: ${text}`);
  }

  return res.json();
}
