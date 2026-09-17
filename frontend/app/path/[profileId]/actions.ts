"use server";

import { revalidatePath } from "next/cache";

import { markNotRelevant as postNotRelevant } from "@/lib/api";

// R7. Called directly from NotRelevantButton (a client component) rather than via
// <form action>, matching app/intake/actions.ts's pattern.
export async function markNotRelevant(
  profileId: string,
  opportunitySourceUrl: string
): Promise<void> {
  await postNotRelevant(profileId, opportunitySourceUrl);
  revalidatePath(`/path/${profileId}`);
}
