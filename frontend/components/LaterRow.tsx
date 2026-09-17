import type { Match } from "@/lib/types";

export function LaterRow({ match }: { match: Match }) {
  return (
    <div className="flex flex-col gap-2 border-b-[1.5px] border-rule-cream py-4 sm:flex-row sm:items-center sm:gap-5">
      <span className="flex-grow text-[15px] font-semibold text-text-soft">{match.title}</span>
      <span className="text-[12px] font-semibold tracking-[0.04em] text-text-faint uppercase">
        {match.reason}
      </span>
      <a
        href={match.source_url}
        target="_blank"
        rel="noopener noreferrer"
        className="text-[13px] font-bold text-indigo"
      >
        View
      </a>
    </div>
  );
}
