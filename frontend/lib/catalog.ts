// UI copy for the fixed v0 personas/tracks (backend/app/catalog.py's V0_PERSONAS /
// V0_TRACKS). Ids must match those sets exactly — this is display copy only, not a
// second source of truth for what's valid.
import type { Commitment, Persona, Track } from "./types";

export const PERSONAS: { id: Persona; label: string; description: string }[] = [
  { id: "undergraduate", label: "Undergraduate", description: "Currently studying, any major" },
  { id: "grad_student", label: "Grad student", description: "Master's or PhD in progress" },
  {
    id: "swe_ml_engineer",
    label: "Software or ML engineer",
    description: "Working in industry",
  },
  {
    id: "policy_professional",
    label: "Lawyer or policy professional",
    description: "Legal, government, think tank",
  },
];

export const COMING_SOON_PERSONAS = ["Postdoc or faculty", "At an AI lab, outside safety"];

export const TRACKS: { id: Track; label: string; description: string }[] = [
  {
    id: "technical_research",
    label: "Technical safety research",
    description:
      "Alignment, interpretability, evaluations, control — in academia, non-profits, or independent research.",
  },
  {
    id: "lab_safety",
    label: "Safety at a frontier lab",
    description:
      "Research engineering, safety teams, red-teaming and evaluations inside a lab.",
  },
  {
    id: "governance",
    label: "AI governance and policy",
    description: "Government, think tanks, standards bodies, and policy teams inside labs.",
  },
];

// R14 shipped the fit quiz — see components/FitQuiz.tsx, no longer "coming soon".
export const COMING_SOON_TRACKS = ["Field-building and operations"];

export const COMMITMENTS: { id: Commitment; label: string }[] = [
  { id: "exploring", label: "Exploring alongside school or work" },
  { id: "full_switch", label: "Ready for a full switch" },
];

export const COUNTRIES = ["United States", "United Kingdom", "Elsewhere"];

// Shown as quick-pick chips before the "+N more" expansion; the rest of the ~40-tag
// vocabulary comes from GET /skills. A representative id from each category so the
// visible defaults aren't all ML-flavored.
export const QUICK_SKILL_IDS = [
  "ml_research",
  "pytorch",
  "software_engineering",
  "ml_engineering",
  "policy_writing",
  "legal_analysis",
  "infosec",
  "program_mgmt",
  "research_writing",
];
