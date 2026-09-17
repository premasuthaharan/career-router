"use client";

import { useState, useTransition } from "react";

import { saveOpportunity } from "@/app/path/[profileId]/actions";

export function SaveButton({
  profileId,
  sourceUrl,
}: {
  profileId: string;
  sourceUrl: string;
}) {
  const [isPending, startTransition] = useTransition();
  const [saved, setSaved] = useState(false);

  return (
    <button
      type="button"
      disabled={isPending || saved}
      onClick={() =>
        startTransition(async () => {
          await saveOpportunity(profileId, sourceUrl);
          setSaved(true);
        })
      }
      className="text-[13px] font-extrabold text-indigo disabled:opacity-60 sm:mt-1"
    >
      {saved ? "Saved" : isPending ? "Saving…" : "Save"}
    </button>
  );
}
