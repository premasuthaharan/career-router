import type { Match } from "@/lib/types";
import { formatDeadline, verifiedAge } from "@/lib/format";
import { NotRelevantButton } from "@/components/NotRelevantButton";
import { SaveButton } from "@/components/SaveButton";

const DAYS_MS = 1000 * 60 * 60 * 24;

function deadlinePill(m: Match): { text: string; urgent: boolean } {
  if (m.deadline) {
    const daysOut = Math.floor((new Date(m.deadline).getTime() - Date.now()) / DAYS_MS);
    return { text: `Due ${formatDeadline(m.deadline)}`, urgent: daysOut >= 0 && daysOut <= 14 };
  }
  if (m.cycle_window) return { text: m.cycle_window, urgent: false };
  return { text: "Rolling", urgent: false };
}

export function OpportunityCard({
  match,
  variant,
  profileId,
  signedIn,
}: {
  match: Match;
  variant: "apply_now" | "stretch";
  profileId: string;
  signedIn: boolean;
}) {
  const pill = deadlinePill(match);
  const age = verifiedAge(match.last_verified);
  const metaParts = [
    match.org,
    match.remote ? "Remote" : match.location ?? "Location varies",
    match.cycle_window ?? undefined,
  ].filter(Boolean);

  const isApplyNow = variant === "apply_now";

  return (
    <article
      className={
        isApplyNow
          ? "flex flex-col gap-5 rounded-card border-2 border-periwinkle bg-white p-5 sm:flex-row sm:p-6"
          : "flex flex-col gap-5 rounded-card border-2 border-dashed border-periwinkle bg-cream p-5 sm:flex-row sm:p-6"
      }
    >
      <div className="flex-grow">
        <div className="flex flex-wrap items-center gap-2.5">
          <a
            href={match.source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="font-extrabold text-ink-body no-underline"
            style={{ fontSize: isApplyNow ? 18 : 17 }}
          >
            {match.title}
          </a>
          <span className="rounded-pill bg-periwinkle px-2.5 py-1 text-[10px] font-extrabold tracking-[0.08em] text-white uppercase">
            {match.type}
          </span>
        </div>
        <p className="mt-2 mb-3 text-[12px] font-semibold tracking-[0.04em] text-text-faint uppercase">
          {metaParts.join(" · ")}
        </p>
        <p
          className={
            isApplyNow
              ? "m-0 rounded-box bg-butter p-3.5 text-[13px] leading-[1.55] text-ink-body"
              : "m-0 rounded-box bg-white p-3.5 text-[13px] leading-[1.55] text-ink-body"
          }
        >
          {match.reason}
        </p>
      </div>
      <div className="flex w-full flex-row items-center gap-3 sm:w-[190px] sm:flex-shrink-0 sm:flex-col sm:items-start">
        <span
          className={
            pill.urgent
              ? "rounded-pill bg-indigo px-3.5 py-2 text-[11px] font-extrabold tracking-[0.06em] text-butter uppercase"
              : "rounded-pill border-2 border-indigo px-3.5 py-2 text-[11px] font-extrabold tracking-[0.06em] text-indigo uppercase"
          }
        >
          {pill.text}
        </span>
        {age && (
          <span className="text-[11px] font-semibold tracking-[0.06em] text-text-faint uppercase">
            {age}
          </span>
        )}
        <a
          href={match.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-[13px] font-extrabold text-indigo sm:mt-1"
        >
          Open program page →
        </a>
        {signedIn && <SaveButton profileId={profileId} sourceUrl={match.source_url} />}
        <NotRelevantButton profileId={profileId} sourceUrl={match.source_url} />
      </div>
    </article>
  );
}
