// Server-only fetch helpers against the FastAPI backend. Called from Server
// Components and Server Actions, never from the browser — so the backend needs no
// CORS config and API_BASE_URL never ships to the client.
import "server-only";

import type {
  AdminOpportunity,
  CatalogEntry,
  ClaimProfileResponse,
  FitQuizQuestion,
  FitQuizResult,
  PathResponse,
  ProfileCreateRequest,
  ProfileCreateResponse,
  ResumeParseResult,
  ReviewQueueResponse,
  Skill,
} from "./types";

const API_BASE_URL = process.env.API_BASE_URL ?? "http://localhost:8000";

export async function getSkills(): Promise<Skill[]> {
  const res = await fetch(`${API_BASE_URL}/skills`, { cache: "no-store" });
  if (!res.ok) throw new Error(`GET /skills failed: ${res.status}`);
  return res.json();
}

export async function createProfile(
  payload: ProfileCreateRequest
): Promise<ProfileCreateResponse> {
  const res = await fetch(`${API_BASE_URL}/profiles`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`POST /profiles failed: ${res.status}`);
  return res.json();
}

// R10: one-shot best-effort extraction from pasted resume text. The resume text
// is never persisted — only the parsed draft comes back, pre-filling Step 1's
// already-editable controls.
export async function parseResume(resumeText: string): Promise<ResumeParseResult> {
  const res = await fetch(`${API_BASE_URL}/profiles/parse`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ resume_text: resumeText }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`POST /profiles/parse failed: ${res.status}`);
  return res.json();
}

// R14: static per-request quiz content — fetched server-side alongside skills
// (see app/intake/page.tsx), no client-triggered fetch needed.
export async function getFitQuizQuestions(): Promise<FitQuizQuestion[]> {
  const res = await fetch(`${API_BASE_URL}/fit-quiz`, { cache: "no-store" });
  if (!res.ok) throw new Error(`GET /fit-quiz failed: ${res.status}`);
  return res.json();
}

export async function submitFitQuiz(
  answers: Record<string, string>
): Promise<FitQuizResult> {
  const res = await fetch(`${API_BASE_URL}/fit-quiz`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ answers }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`POST /fit-quiz failed: ${res.status}`);
  return res.json();
}

export async function getPath(profileId: string): Promise<PathResponse | null> {
  const res = await fetch(`${API_BASE_URL}/paths/${profileId}`, { cache: "no-store" });
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`GET /paths/${profileId} failed: ${res.status}`);
  return res.json();
}

export async function markNotRelevant(
  profileId: string,
  opportunitySourceUrl: string
): Promise<void> {
  const res = await fetch(`${API_BASE_URL}/interactions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      profile_id: profileId,
      opportunity_source_url: opportunitySourceUrl,
      kind: "not_relevant",
    }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`POST /interactions failed: ${res.status}`);
}

export async function getReviewQueue(accessToken: string): Promise<ReviewQueueResponse> {
  const res = await fetch(`${API_BASE_URL}/admin/review-queue`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`GET /admin/review-queue failed: ${res.status}`);
  return res.json();
}

export async function saveOpportunity(
  profileId: string,
  opportunitySourceUrl: string
): Promise<void> {
  const res = await fetch(`${API_BASE_URL}/interactions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      profile_id: profileId,
      opportunity_source_url: opportunitySourceUrl,
      kind: "save",
    }),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`POST /interactions failed: ${res.status}`);
}

// R9: attaches an anonymously-created profile to the signed-in user so it
// survives past the browser session (backend/app/main.py's claim_profile).
export async function claimProfile(
  profileId: string,
  accessToken: string
): Promise<ClaimProfileResponse> {
  const res = await fetch(`${API_BASE_URL}/profiles/${profileId}/claim`, {
    method: "POST",
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`POST /profiles/${profileId}/claim failed: ${res.status}`);
  return res.json();
}

export async function getSavedOpportunities(accessToken: string): Promise<CatalogEntry[]> {
  const res = await fetch(`${API_BASE_URL}/me/saved`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`GET /me/saved failed: ${res.status}`);
  return res.json();
}

// Full catalog (every status) for the /admin/review-all board — filtering happens
// client-side in AdminOpportunityBoard, same read-only, admin-gated shape as
// getReviewQueue.
export async function getAdminOpportunities(accessToken: string): Promise<AdminOpportunity[]> {
  const res = await fetch(`${API_BASE_URL}/admin/opportunities`, {
    headers: { Authorization: `Bearer ${accessToken}` },
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`GET /admin/opportunities failed: ${res.status}`);
  return res.json();
}
