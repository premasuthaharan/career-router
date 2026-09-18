// Mirrors backend/app/schemas.py — the FastAPI response models for the v0 API
// (docs/spec.md:385-396). Keep in sync by hand; there is no shared codegen yet.

export type Persona =
  | "undergraduate"
  | "grad_student"
  | "swe_ml_engineer"
  | "policy_professional";

export type Track = "technical_research" | "lab_safety" | "governance";

export type Commitment = "full_switch" | "exploring";

export interface Skill {
  id: string;
  label: string;
  category: string;
}

export interface ProfileCreateRequest {
  persona: Persona;
  years_experience?: number | null;
  skills: string[];
  target_track: Track;
  country?: string | null;
  needs_visa: boolean;
  remote_only: boolean;
  paid_only: boolean;
  commitment?: Commitment | null;
  seniority_override?: number | null;
}

export interface ProfileCreateResponse {
  profile_id: string;
}

export interface SkillGap {
  skill: string;
  status: "have" | "partial" | "missing";
}

export interface RoadmapAction {
  text: string;
  resource_url: string | null;
}

export interface RoadmapStage {
  name: string;
  duration: string | null;
  actions: RoadmapAction[];
}

export interface Match {
  title: string;
  org: string;
  type: string;
  source: string;
  source_url: string;
  location: string | null;
  remote: boolean | null;
  deadline: string | null;
  cycle_window: string | null;
  last_verified: string | null;
  reason: string;
  score: number;
}

export type Tier = "apply_now" | "stretch" | "later";

export interface PathResponse {
  profile_id: string;
  persona: string;
  target_track: string;
  seniority: number;
  summary: string;
  gap_analysis: SkillGap[];
  roadmap_stages: RoadmapStage[];
  opportunities: Record<Tier, Match[]>;
}

export interface CatalogEntry {
  source_url: string;
  title: string;
  org: string;
  deadline: string | null;
  cycle_window: string | null;
  last_verified: string | null;
}

export interface ClaimProfileResponse {
  claimed: boolean;
}

// R10: best-effort draft parsed from pasted resume text — pre-fills Step 1's
// already-editable controls, never auto-submitted as-is.
export interface ResumeParseResult {
  persona: Persona | null;
  years_experience: number | null;
  skills: string[];
}

// R14: the "unsure" fit quiz. An option's `track` is submitted straight back as
// the answer for its question id.
export interface FitQuizOption {
  track: Track;
  text: string;
}

export interface FitQuizQuestion {
  id: string;
  text: string;
  options: FitQuizOption[];
}

export interface FitQuizResult {
  tracks: Track[]; // tracks tied for the most picks; usually length 1
}

// For the /admin/review-all board — full catalog, every status, read-only.
export interface AdminOpportunity {
  source_url: string;
  title: string;
  org: string;
  type: string;
  tracks: string[];
  seniority_min: number | null;
  seniority_max: number | null;
  location: string | null;
  remote: boolean | null;
  paid: boolean | null;
  visa_sponsorship: boolean | null;
  deadline: string | null;
  cycle_window: string | null;
  recurring: boolean;
  is_bridge: boolean;
  status: string;
  last_verified: string | null;
}

export interface FlaggedOpportunity extends CatalogEntry {
  not_relevant_count: number;
}

// R8, reframed: no ingestion pipeline in v0, so no confidence scores or link-check
// failures to show (see backend/app/schemas.py's ReviewQueueResponse docstring).
export interface ReviewQueueResponse {
  expiring_soon: CatalogEntry[];
  missing_data: CatalogEntry[];
  flagged: FlaggedOpportunity[];
}
