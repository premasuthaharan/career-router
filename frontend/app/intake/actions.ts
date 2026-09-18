"use server";

import { redirect } from "next/navigation";

import { createProfile, parseResume, submitFitQuiz } from "@/lib/api";
import type {
  Commitment,
  FitQuizResult,
  Persona,
  ResumeParseResult,
  Track,
} from "@/lib/types";

export async function submitIntake(formData: FormData): Promise<void> {
  const persona = formData.get("persona") as Persona | null;
  const targetTrack = formData.get("target_track") as Track | null;
  if (!persona || !targetTrack) {
    throw new Error("Missing persona or target_track");
  }

  const skills = formData.getAll("skills").map(String);
  const country = formData.get("country");
  const commitment = formData.get("commitment") as Commitment | null;
  const yearsExperience = formData.get("years_experience");

  const { profile_id } = await createProfile({
    persona,
    years_experience: yearsExperience ? Number(yearsExperience) : null,
    target_track: targetTrack,
    skills,
    country: country && country !== "Elsewhere" ? String(country) : null,
    commitment: commitment ?? null,
    remote_only: formData.get("remote_only") === "on",
    needs_visa: formData.get("needs_visa") === "on",
    paid_only: formData.get("paid_only") === "on",
  });

  redirect(`/path/${profile_id}`);
}

// R10: server action wrapper so the client-side ResumePasteAside can call the
// server-only lib/api.ts without exposing API_BASE_URL to the browser — same
// client-calls-server-action shape as NotRelevantButton/SaveButton, except this
// one returns data to pre-fill the form instead of redirecting/revalidating.
export async function parseResumeAction(resumeText: string): Promise<ResumeParseResult> {
  return parseResume(resumeText);
}

// R14: same client-calls-server-action shape as parseResumeAction, for the "unsure"
// fit quiz's client component.
export async function submitFitQuizAction(
  answers: Record<string, string>
): Promise<FitQuizResult> {
  return submitFitQuiz(answers);
}
