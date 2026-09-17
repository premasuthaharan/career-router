"use server";

import { revalidatePath } from "next/cache";

import { markNotRelevant as postNotRelevant, saveOpportunity as postSaveOpportunity } from "@/lib/api";

// R7. Called directly from NotRelevantButton (a client component) rather than via
// <form action>, matching app/intake/actions.ts's pattern.
export async function markNotRelevant(
  profileId: string,
  opportunitySourceUrl: string
): Promise<void> {
  await postNotRelevant(profileId, opportunitySourceUrl);
  revalidatePath(`/path/${profileId}`);
}

// R9. Same shape as markNotRelevant — called from SaveButton (a client
// component). No auth needed on this call itself (POST /interactions doesn't
// require it); it only becomes "this user's saved opportunity" once they've
// claimed the profile (see claimProfileIfSignedIn below).
export async function saveOpportunity(
  profileId: string,
  opportunitySourceUrl: string
): Promise<void> {
  await postSaveOpportunity(profileId, opportunitySourceUrl);
  revalidatePath(`/path/${profileId}`);
}
