import { notFound } from "next/navigation";

import { Header } from "@/components/Header";
import { GapColumn } from "@/components/GapColumn";
import { RoadmapStage } from "@/components/RoadmapStage";
import { OpportunityCard } from "@/components/OpportunityCard";
import { LaterRow } from "@/components/LaterRow";
import { claimProfile, getPath, getSkills } from "@/lib/api";
import { PERSONAS, TRACKS } from "@/lib/catalog";
import { getAccessToken, getCurrentUser } from "@/lib/supabase/server";

export default async function PathPage({
  params,
}: {
  params: Promise<{ profileId: string }>;
}) {
  const { profileId } = await params;
  const [path, skills, user, accessToken] = await Promise.all([
    getPath(profileId),
    getSkills(),
    getCurrentUser(),
    getAccessToken(),
  ]);
  if (!path) notFound();

  // R9: a profile created anonymously (during /intake) is claimed under the
  // signed-in user the first time they land on its path page. claimProfile()
  // no-ops if it's already claimed, so this is safe to call on every visit.
  if (user && accessToken) {
    await claimProfile(profileId, accessToken);
  }

  const skillLabel = (id: string) => skills.find((s) => s.id === id)?.label ?? id;
  const personaLabel = PERSONAS.find((p) => p.id === path.persona)?.label ?? path.persona;
  const trackLabel = TRACKS.find((t) => t.id === path.target_track)?.label ?? path.target_track;

  const have = path.gap_analysis.filter((g) => g.status === "have");
  const partial = path.gap_analysis.filter((g) => g.status === "partial");
  const missing = path.gap_analysis.filter((g) => g.status === "missing");

  const applyNow = path.opportunities.apply_now ?? [];
  const stretch = path.opportunities.stretch ?? [];
  const later = path.opportunities.later ?? [];
  const totalMatches = applyNow.length + stretch.length + later.length;

  return (
    <>
      <Header user={user} />

      <section className="bg-butter px-6 py-11 sm:px-[72px]">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-start lg:gap-14">
          <div className="flex-grow">
            <span className="mb-3.5 block text-[11px] font-extrabold tracking-[0.16em] text-indigo uppercase">
              Your path
            </span>
            <h1 className="m-0 font-display text-[36px] leading-[1.04] tracking-[-0.02em] text-ink uppercase sm:text-[54px]">
              {personaLabel} <span className="text-periwinkle">→</span> {trackLabel}
            </h1>
            <p className="mt-5 max-w-[520px] text-[15px] leading-[1.6] text-text-mid">
              {path.summary}. What follows is what people who made this move usually did —
              not a requirement.
            </p>
          </div>

          <div className="w-full lg:w-[300px]">
            <div className="rounded-card border-2 border-periwinkle bg-cream p-5">
              <span className="block font-display text-[30px] leading-none text-indigo">
                {have.length} / {path.gap_analysis.length}
              </span>
              <span className="mt-1.5 block text-[10px] font-extrabold tracking-[0.12em] text-ink-body uppercase">
                Skills you have
              </span>
            </div>
          </div>
        </div>

        <div className="mt-7 flex flex-wrap items-center gap-2 border-t-2 border-rule-butter pt-5">
          {path.gap_analysis.length > 0 && (
            <span className="rounded-pill border-[1.5px] border-periwinkle px-3.5 py-1.5 text-[12px] font-semibold text-indigo">
              {path.gap_analysis
                .filter((g) => g.status === "have")
                .map((g) => skillLabel(g.skill))
                .join(" · ") || "No skills listed yet"}
            </span>
          )}
          <a href="/intake" className="ml-1.5 text-[13px] font-bold text-indigo">
            Edit answers
          </a>
        </div>
      </section>

      <section className="bg-cream px-6 py-11 sm:px-[72px]">
        <span className="mb-2.5 block text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
          Where you stand
        </span>
        <h2 className="m-0 mb-1.5 font-display text-[28px] tracking-[-0.015em] text-ink uppercase sm:text-[36px]">
          The gap
        </h2>
        <p className="mb-6 text-[14px] text-text-muted">
          Measured against the typical skills for this route.
        </p>

        <div className="flex flex-col gap-4 sm:flex-row sm:items-stretch">
          <GapColumn
            count={have.length}
            label="You already have"
            skills={have.map((g) => skillLabel(g.skill))}
            variant="have"
          />
          <GapColumn
            count={partial.length}
            label="Partly there"
            skills={partial.map((g) => skillLabel(g.skill))}
            variant="partial"
            caption="Coursework and adjacent experience count, but reviewers look for something you ran."
          />
          <GapColumn
            count={missing.length}
            label="Still missing — the work ahead"
            skills={missing.map((g) => skillLabel(g.skill))}
            variant="missing"
          />
        </div>
      </section>

      <section className="bg-periwinkle px-6 py-11 sm:px-[72px]">
        <div className="mb-7 flex flex-col gap-2 sm:flex-row sm:items-end sm:gap-6">
          <div>
            <span className="mb-2.5 block text-[11px] font-extrabold tracking-[0.16em] text-butter uppercase">
              {path.roadmap_stages.length} stages
            </span>
            <h2 className="m-0 font-display text-[28px] tracking-[-0.015em] text-white uppercase sm:text-[36px]">
              The usual route
            </h2>
          </div>
          <p className="flex-grow text-[14px] text-on-blue-soft">
            What people commonly did to get from here to there — not a guarantee.
          </p>
        </div>

        <div className="flex flex-col gap-3">
          {path.roadmap_stages.map((stage, i) => (
            <RoadmapStage
              key={stage.name}
              stage={stage}
              index={i}
              isTarget={i === path.roadmap_stages.length - 1}
            />
          ))}
        </div>
      </section>

      <section className="bg-cream px-6 py-11 sm:px-[72px]">
        <div className="mb-6 flex flex-col gap-2 sm:flex-row sm:items-end sm:gap-6">
          <div>
            <span className="mb-2.5 block text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
              {totalMatches} matches
            </span>
            <h2 className="m-0 font-display text-[28px] tracking-[-0.015em] text-ink uppercase sm:text-[36px]">
              Open to you now
            </h2>
          </div>
          <p className="flex-grow text-[14px] text-text-muted">
            Recurring programs first. Dates are approximate windows — the source page has
            the exact one.
          </p>
        </div>

        {applyNow.length > 0 && (
          <>
            <TierHeading label="Apply now" note="Built for people at your level" />
            <div className="mb-3 flex flex-col gap-3">
              {applyNow.map((m) => (
                <OpportunityCard
                  key={m.source_url}
                  match={m}
                  variant="apply_now"
                  profileId={profileId}
                  signedIn={!!user}
                />
              ))}
            </div>
          </>
        )}

        {stretch.length > 0 && (
          <>
            <TierHeading
              label="Stretch"
              note="One step up — worth applying as you work through the route"
              outline
            />
            <div className="mb-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
              {stretch.map((m) => (
                <OpportunityCard
                  key={m.source_url}
                  match={m}
                  variant="stretch"
                  profileId={profileId}
                  signedIn={!!user}
                />
              ))}
            </div>
          </>
        )}

        {later.length > 0 && (
          <>
            <TierHeading label="Later" note="Where the route leads — not yet, and that is fine" muted />
            <div>
              {later.map((m) => (
                <LaterRow key={m.source_url} match={m} />
              ))}
            </div>
          </>
        )}

        {totalMatches === 0 && (
          <p className="text-[14px] text-text-muted">
            No open programs match your constraints right now — check back as the catalog
            grows, or loosen a constraint on the intake form.
          </p>
        )}
      </section>

      <footer className="bg-butter px-6 py-9 sm:px-[72px]">
        <p className="m-0 max-w-[820px] text-[13px] leading-[1.65] text-text-mid">
          Routes here are what people commonly did, not a guarantee — this is triage,
          not advice. Every listing links back to its original source and shows when it
          was last verified.
        </p>
      </footer>
    </>
  );
}

function TierHeading({
  label,
  note,
  outline,
  muted,
}: {
  label: string;
  note: string;
  outline?: boolean;
  muted?: boolean;
}) {
  return (
    <div className="mb-3.5 flex flex-wrap items-center gap-3">
      <span
        className={
          muted
            ? "rounded-pill border-2 border-rule-dashed px-4 py-2 text-[12px] font-extrabold tracking-[0.1em] text-text-faint uppercase"
            : outline
              ? "rounded-pill border-2 border-periwinkle px-4 py-2 text-[12px] font-extrabold tracking-[0.1em] text-indigo uppercase"
              : "rounded-pill bg-periwinkle px-4 py-2 text-[12px] font-extrabold tracking-[0.1em] text-white uppercase"
        }
      >
        {label}
      </span>
      <span className="text-[13px] text-text-muted">{note}</span>
      <span className="h-0.5 flex-grow bg-rule-cream" />
    </div>
  );
}
