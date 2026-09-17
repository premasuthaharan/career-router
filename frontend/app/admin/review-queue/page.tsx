import Link from "next/link";
import { redirect } from "next/navigation";

import { getReviewQueue } from "@/lib/api";
import { formatDeadline, verifiedAge } from "@/lib/format";
import type { CatalogEntry, FlaggedOpportunity } from "@/lib/types";
import { getAccessToken, getCurrentUser } from "@/lib/supabase/server";

// R8, reframed for v0's curated-only catalog: the original mockup (design/boards/
// Admin-Review.dc.html) assumes a live ingestion pipeline — per-listing confidence
// scores, failed link checks, "last ingest run" stats. None of that exists (R4's
// daily ingest is skipped by design; see CLAUDE.md's "Recurring programs first"),
// so this shows only real signals: listings expiring soon, listings missing both a
// deadline and a cycle_window, and listings users have flagged not relevant (R7).
// Read-only — curated content is edited via a PR to catalog/*.yaml, not here.
// R9a: gated behind sign-in + the backend's admin allowlist (app/auth.py's
// ADMIN_EMAILS). The frontend doesn't duplicate that allowlist — it just asks
// the backend and redirects on 401/403.
export default async function AdminReviewQueuePage() {
  const [user, accessToken] = await Promise.all([getCurrentUser(), getAccessToken()]);
  if (!user || !accessToken) redirect("/sign-in");

  let queue;
  try {
    queue = await getReviewQueue(accessToken);
  } catch {
    redirect("/");
  }

  return (
    <>
      <header className="flex h-[64px] items-center gap-3.5 bg-indigo px-6 sm:px-8">
        <Link href="/intake" className="flex items-center gap-3.5">
          <span
            aria-hidden="true"
            className="flex h-[24px] w-[24px] items-center justify-center rounded-[6px] bg-butter"
          >
            <svg
              width="13"
              height="13"
              viewBox="0 0 24 24"
              fill="none"
              stroke="#3E4C80"
              strokeWidth="3"
              strokeLinecap="round"
              strokeLinejoin="round"
            >
              <path d="M4 18 L12 6 L20 18" />
            </svg>
          </span>
          <span className="font-display text-[14px] tracking-[0.04em] text-white uppercase">
            [Product Name]
          </span>
        </Link>
        <span className="rounded-pill bg-periwinkle px-2.5 py-1 text-[10px] font-extrabold tracking-[0.12em] text-white uppercase">
          Admin
        </span>
        <Link
          href="/admin/review-all"
          className="ml-auto text-[12px] font-bold text-white no-underline"
        >
          All opportunities
        </Link>
      </header>

      <section className="flex flex-wrap gap-3 bg-butter px-6 py-5 sm:px-8">
        <StatCard count={queue.expiring_soon.length} label="Expiring within 14 days" />
        <StatCard count={queue.missing_data.length} label="Missing deadline and window" />
        <StatCard count={queue.flagged.length} label="Flagged by users" highlight />
      </section>

      <main className="flex flex-col gap-8 bg-cream px-6 py-8 sm:px-8">
        <QueueSection
          title="Expiring soon"
          empty="Nothing expires in the next 14 days."
          entries={queue.expiring_soon}
          renderMeta={(e) => (e.deadline ? `Due ${formatDeadline(e.deadline)}` : "")}
        />
        <QueueSection
          title="Missing deadline and cycle window"
          empty="Every active listing has either a deadline or a cycle window."
          entries={queue.missing_data}
          renderMeta={() => "No timing information — check the source"}
        />
        <QueueSection
          title="Flagged by users"
          empty="No one has marked a listing not relevant yet."
          entries={queue.flagged}
          renderMeta={(e) => {
            const flagged = e as FlaggedOpportunity;
            return `${flagged.not_relevant_count} ${flagged.not_relevant_count === 1 ? "flag" : "flags"}`;
          }}
        />
      </main>
    </>
  );
}

function StatCard({
  count,
  label,
  highlight,
}: {
  count: number;
  label: string;
  highlight?: boolean;
}) {
  return (
    <div
      className={
        highlight
          ? "min-w-[170px] rounded-card border-2 border-indigo bg-periwinkle p-4"
          : "min-w-[170px] rounded-card border-2 border-periwinkle bg-cream p-4"
      }
    >
      <span
        className={
          highlight
            ? "block font-display text-[30px] leading-none text-butter"
            : "block font-display text-[30px] leading-none text-indigo"
        }
      >
        {count}
      </span>
      <span
        className={
          highlight
            ? "mt-1.5 block text-[10px] font-extrabold tracking-[0.1em] text-white uppercase"
            : "mt-1.5 block text-[10px] font-extrabold tracking-[0.1em] text-ink-body uppercase"
        }
      >
        {label}
      </span>
    </div>
  );
}

function QueueSection({
  title,
  empty,
  entries,
  renderMeta,
}: {
  title: string;
  empty: string;
  entries: CatalogEntry[];
  renderMeta: (entry: CatalogEntry) => string;
}) {
  return (
    <section className="rounded-panel border-2 border-rule-cream bg-white p-5">
      <h2 className="m-0 mb-4 font-display text-[18px] tracking-[-0.01em] text-ink uppercase">
        {title}
      </h2>
      {entries.length === 0 ? (
        <p className="m-0 text-[13px] text-text-muted">{empty}</p>
      ) : (
        <ul className="m-0 flex list-none flex-col gap-0 p-0">
          {entries.map((e) => (
            <li
              key={e.source_url}
              className="flex flex-col gap-1 border-b-[1.5px] border-rule-cream py-3 last:border-b-0 sm:flex-row sm:items-center sm:gap-4"
            >
              <a
                href={e.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex-grow text-[14px] font-bold text-ink-body no-underline"
              >
                {e.title}
              </a>
              <span className="text-[12px] font-semibold tracking-[0.04em] text-text-faint uppercase">
                {e.org}
              </span>
              <span className="text-[12px] font-semibold tracking-[0.04em] text-indigo uppercase">
                {renderMeta(e)}
              </span>
              {e.last_verified && (
                <span className="text-[11px] text-text-faint">{verifiedAge(e.last_verified)}</span>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
