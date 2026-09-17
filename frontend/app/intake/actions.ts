"use server";

import { redirect } from "next/navigation";

import { createProfile } from "@/lib/api";
import type { Commitment, Persona, Track } from "@/lib/types";

export async function submitIntake(formData: FormData): Promise<void> {
  const persona = formData.get("persona") as Persona | null;
  const targetTrack = formData.get("target_track") as Track | null;
  if (!persona || !targetTrack) {
    throw new Error("Missing persona or target_track");
  }

  const skills = formData.getAll("skills").map(String);
  const country = formData.get("country");
  const commitment = formData.get("commitment") as Commitment | null;

  const { profile_id } = await createProfile({
    persona,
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
