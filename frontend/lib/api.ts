// Server-only fetch helpers against the FastAPI backend. Called from Server
// Components and Server Actions, never from the browser — so the backend needs no
// CORS config and API_BASE_URL never ships to the client.
import "server-only";

import type {
  PathResponse,
  ProfileCreateRequest,
  ProfileCreateResponse,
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

export async function getReviewQueue(): Promise<ReviewQueueResponse> {
  const res = await fetch(`${API_BASE_URL}/admin/review-queue`, { cache: "no-store" });
  if (!res.ok) throw new Error(`GET /admin/review-queue failed: ${res.status}`);
  return res.json();
}
