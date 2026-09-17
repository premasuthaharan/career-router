import { redirect } from "next/navigation";

import { Header } from "@/components/Header";
import { getSavedOpportunities } from "@/lib/api";
import { formatDeadline, verifiedAge } from "@/lib/format";
import { getAccessToken, getCurrentUser } from "@/lib/supabase/server";

export default async function SavedPage() {
  const [user, accessToken] = await Promise.all([getCurrentUser(), getAccessToken()]);
  if (!user || !accessToken) redirect("/sign-in");

  const saved = await getSavedOpportunities(accessToken);

  return (
    <>
      <Header user={user} />
      <main className="flex flex-col gap-6 bg-cream px-6 py-11 sm:px-[72px]">
        <div>
          <span className="mb-2.5 block text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
            {saved.length} saved
          </span>
          <h1 className="m-0 font-display text-[28px] tracking-[-0.015em] text-ink uppercase sm:text-[36px]">
            Your saved programs
          </h1>
        </div>

        {saved.length === 0 ? (
          <p className="text-[14px] text-text-muted">
            Nothing saved yet — use &quot;Save&quot; on any program from your path.
          </p>
        ) : (
          <ul className="m-0 flex list-none flex-col gap-0 rounded-panel border-2 border-rule-cream bg-white p-5">
            {saved.map((entry) => (
              <li
                key={entry.source_url}
                className="flex flex-col gap-1 border-b-[1.5px] border-rule-cream py-3 last:border-b-0 sm:flex-row sm:items-center sm:gap-4"
              >
                <a
                  href={entry.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex-grow text-[14px] font-bold text-ink-body no-underline"
                >
                  {entry.title}
                </a>
                <span className="text-[12px] font-semibold tracking-[0.04em] text-text-faint uppercase">
                  {entry.org}
                </span>
                <span className="text-[12px] font-semibold tracking-[0.04em] text-indigo uppercase">
                  {entry.deadline ? `Due ${formatDeadline(entry.deadline)}` : entry.cycle_window ?? "Rolling"}
                </span>
                {entry.last_verified && (
                  <span className="text-[11px] text-text-faint">{verifiedAge(entry.last_verified)}</span>
                )}
              </li>
            ))}
          </ul>
        )}
      </main>
    </>
  );
}
