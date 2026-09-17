"use client";

import { useTransition } from "react";

import { markNotRelevant } from "@/app/path/[profileId]/actions";

export function NotRelevantButton({
  profileId,
  sourceUrl,
}: {
  profileId: string;
  sourceUrl: string;
}) {
  const [isPending, startTransition] = useTransition();

  return (
    <button
      type="button"
      disabled={isPending}
      onClick={() => startTransition(() => markNotRelevant(profileId, sourceUrl))}
      className="text-[12px] text-text-faint underline disabled:opacity-50 sm:mt-auto"
    >
      {isPending ? "Removing…" : "Not relevant to me"}
    </button>
  );
}
