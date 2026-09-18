"use client";

import { useState, useTransition } from "react";

import { parseResumeAction } from "@/app/intake/actions";
import type { ResumeParseResult } from "@/lib/types";

// R10: "Have a CV handy?" card from the approved mockup
// (design/boards/Intake-Start.dc.html:141-146), wired to POST /profiles/parse.
// Paste-text only for v1 — no PDF upload UI exists in any mockup (see docs/spec.md's
// R10a for the deferred PDF half). Privacy notice copy is taken directly from the
// mockup, per CLAUDE.md's Privacy rule: say so where the upload happens.
export function ResumePasteAside({
  onParsed,
}: {
  onParsed: (result: ResumeParseResult) => void;
}) {
  const [expanded, setExpanded] = useState(false);
  const [resumeText, setResumeText] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  function handleParse() {
    setError(null);
    startTransition(async () => {
      try {
        const result = await parseResumeAction(resumeText);
        onParsed(result);
        setExpanded(false);
        setResumeText("");
      } catch {
        setError(
          "Couldn't read that — try pasting just the text, or fill this in manually below."
        );
      }
    });
  }

  if (!expanded) {
    return (
      <div className="rounded-panel border-2 border-rule-cream bg-white p-5">
        <span className="block text-[15px] font-extrabold text-ink">Have a CV handy?</span>
        <p className="my-1.5 text-[13px] leading-[1.55] text-text-mid">
          Paste it and we fill this in for you to check. Parsed and discarded, never
          stored.
        </p>
        <button
          type="button"
          onClick={() => setExpanded(true)}
          className="w-full rounded-pill border-2 border-periwinkle px-3 py-3 text-[12px] font-extrabold tracking-[0.06em] text-indigo uppercase"
        >
          Paste CV instead
        </button>
      </div>
    );
  }

  return (
    <div className="rounded-panel border-2 border-rule-cream bg-white p-5">
      <span className="block text-[15px] font-extrabold text-ink">Paste your CV</span>
      <p className="my-1.5 text-[13px] leading-[1.55] text-text-mid">
        Parsed and discarded, never stored.
      </p>
      <label htmlFor="resume-text" className="sr-only">
        Resume text
      </label>
      <textarea
        id="resume-text"
        value={resumeText}
        onChange={(e) => setResumeText(e.target.value)}
        rows={8}
        className="w-full rounded-[9px] border-2 border-rule-cream p-3 text-[13px] text-ink-body"
      />
      {error && <p className="mt-2 text-[12px] text-red-600">{error}</p>}
      <div className="mt-3 flex items-center gap-3">
        <button
          type="button"
          disabled={isPending || !resumeText.trim()}
          onClick={handleParse}
          className="rounded-pill bg-periwinkle px-5 py-2.5 text-[12px] font-extrabold tracking-[0.06em] text-white uppercase disabled:opacity-40"
        >
          {isPending ? "Parsing…" : "Parse"}
        </button>
        <button
          type="button"
          onClick={() => {
            setExpanded(false);
            setError(null);
          }}
          className="text-[13px] font-bold text-text-soft"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}
