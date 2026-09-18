"use client";

import { useState, useTransition } from "react";

import { submitFitQuizAction } from "@/app/intake/actions";
import { TRACKS } from "@/lib/catalog";
import type { FitQuizQuestion, Track } from "@/lib/types";

// R14: "unsure" fit quiz (docs/spec.md:93, :119, :172), replacing the disabled
// "Not sure yet" placeholder from the approved mockup
// (design/boards/Intake-Destination.dc.html:85-88). Deterministic — POST /fit-quiz
// just tallies picks, no LLM. A single winning track calls onResult to select it
// directly; a tie leaves the existing track cards above for the user to pick from,
// rather than guessing on their behalf.
export function FitQuiz({
  questions,
  onResult,
}: {
  questions: FitQuizQuestion[];
  onResult: (track: Track) => void;
}) {
  const [expanded, setExpanded] = useState(false);
  const [answers, setAnswers] = useState<Record<string, Track>>({});
  const [message, setMessage] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  const allAnswered = questions.every((q) => answers[q.id]);

  function trackLabel(track: Track): string {
    return TRACKS.find((t) => t.id === track)?.label ?? track;
  }

  function handleSubmit() {
    startTransition(async () => {
      const result = await submitFitQuizAction(answers);
      setExpanded(false);
      if (result.tracks.length === 1) {
        onResult(result.tracks[0]);
        setMessage(`Fit quiz suggests: ${trackLabel(result.tracks[0])}`);
      } else {
        setMessage(
          `You're close between ${result.tracks.map(trackLabel).join(" and ")} — pick whichever sounds right above.`
        );
      }
    });
  }

  if (!expanded) {
    return (
      <div className="flex flex-grow items-center gap-3 rounded-pill border-2 border-dashed border-rule-dashed px-5 py-4">
        <button
          type="button"
          onClick={() => {
            setMessage(null);
            setExpanded(true);
          }}
          className="text-left text-[14px] font-semibold text-indigo"
        >
          Not sure yet? Take the 8-question fit quiz.
        </button>
        {message && <span className="ml-auto text-[13px] text-text-mid">{message}</span>}
      </div>
    );
  }

  return (
    <div className="w-full rounded-panel border-2 border-periwinkle bg-white p-5">
      <span className="block text-[15px] font-extrabold text-ink">Fit quiz</span>
      <p className="my-1.5 text-[13px] leading-[1.55] text-text-mid">
        Answer all {questions.length} — there&apos;s no wrong answer, it just points you
        at a track to start with.
      </p>

      <div className="flex flex-col gap-4">
        {questions.map((q) => (
          <fieldset key={q.id} className="m-0 border-0 p-0">
            <legend className="mb-2 p-0 text-[13px] font-bold text-ink">{q.text}</legend>
            <div className="flex flex-col gap-1.5">
              {q.options.map((opt) => (
                <label
                  key={opt.track}
                  className="flex cursor-pointer items-start gap-2.5 text-[13px] text-ink-body"
                >
                  <input
                    type="radio"
                    name={q.id}
                    value={opt.track}
                    checked={answers[q.id] === opt.track}
                    onChange={() => setAnswers((prev) => ({ ...prev, [q.id]: opt.track }))}
                    className="mt-0.5 h-3.5 w-3.5"
                  />
                  {opt.text}
                </label>
              ))}
            </div>
          </fieldset>
        ))}
      </div>

      <div className="mt-4 flex items-center gap-3">
        <button
          type="button"
          disabled={!allAnswered || isPending}
          onClick={handleSubmit}
          className="rounded-pill bg-periwinkle px-5 py-2.5 text-[12px] font-extrabold tracking-[0.06em] text-white uppercase disabled:opacity-40"
        >
          {isPending ? "Scoring…" : "See my track"}
        </button>
        <button
          type="button"
          onClick={() => setExpanded(false)}
          className="text-[13px] font-bold text-text-soft"
        >
          Cancel
        </button>
      </div>
    </div>
  );
}
