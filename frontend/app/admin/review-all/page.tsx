import Link from "next/link";
import { redirect } from "next/navigation";

import { AdminOpportunityBoard } from "@/components/AdminOpportunityBoard";
import { getAdminOpportunities } from "@/lib/api";
import { getAccessToken, getCurrentUser } from "@/lib/supabase/server";

// R9a extension: a Notion-style board view of the full catalog for admins — every
// opportunity, every status, filterable and grouped by track. Purely a visual
// aid; read-only, same gating as /admin/review-queue (app/auth.py's require_admin).
export default async function AdminReviewAllPage() {
  const [user, accessToken] = await Promise.all([getCurrentUser(), getAccessToken()]);
  if (!user || !accessToken) redirect("/sign-in");

  let opportunities;
  try {
    opportunities = await getAdminOpportunities(accessToken);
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
          href="/admin/review-queue"
          className="ml-auto text-[12px] font-bold text-white no-underline"
        >
          Review queue
        </Link>
      </header>

      <main className="flex flex-col gap-6 bg-cream px-6 py-8 sm:px-8">
        <div>
          <span className="mb-2.5 block text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
            {opportunities.length} listings
          </span>
          <h1 className="m-0 font-display text-[28px] tracking-[-0.015em] text-ink uppercase sm:text-[36px]">
            All opportunities
          </h1>
          <p className="mt-2 max-w-[640px] text-[13px] text-text-muted">
            Every catalog listing, any status, grouped by track. Read-only — edits to
            catalog content go through a PR to catalog/*.yaml, not this page.
          </p>
        </div>

        <AdminOpportunityBoard opportunities={opportunities} />
      </main>
    </>
  );
}
