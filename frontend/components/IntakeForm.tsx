"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import { useSearchParams } from "next/navigation";

import { submitIntake } from "@/app/intake/actions";
import { FitQuiz } from "@/components/FitQuiz";
import { ResumePasteAside } from "@/components/ResumePasteAside";
import {
  COMING_SOON_PERSONAS,
  COMING_SOON_TRACKS,
  COMMITMENTS,
  COUNTRIES,
  PERSONAS,
  QUICK_SKILL_IDS,
  TRACKS,
} from "@/lib/catalog";
import type {
  Commitment,
  FitQuizQuestion,
  Persona,
  ResumeParseResult,
  Skill,
  Track,
} from "@/lib/types";

// Multi-step intake (R1, docs/spec.md:114-124). State mirrors into the URL via
// history.replaceState (not the Next.js router, to avoid a server round trip and a
// GET /skills refetch on every keystroke) so an in-progress form is a shareable link.
export function IntakeForm({
  skills,
  quizQuestions,
}: {
  skills: Skill[];
  quizQuestions: FitQuizQuestion[];
}) {
  const searchParams = useSearchParams();
  const initialized = useRef(false);

  const [step, setStep] = useState<1 | 2>(
    searchParams.get("step") === "2" ? 2 : 1
  );
  const [persona, setPersona] = useState<Persona | null>(
    (searchParams.get("persona") as Persona) || null
  );
  const [skillIds, setSkillIds] = useState<Set<string>>(
    new Set((searchParams.get("skills") || "").split(",").filter(Boolean))
  );
  const [showAllSkills, setShowAllSkills] = useState(false);
  const [yearsExperience, setYearsExperience] = useState<number | null>(
    searchParams.get("years_experience")
      ? Number(searchParams.get("years_experience"))
      : null
  );
  const [track, setTrack] = useState<Track | null>(
    (searchParams.get("track") as Track) || null
  );
  const [country, setCountry] = useState(searchParams.get("country") || COUNTRIES[0]);
  const [commitment, setCommitment] = useState<Commitment>(
    (searchParams.get("commitment") as Commitment) || "exploring"
  );
  const [remoteOnly, setRemoteOnly] = useState(searchParams.get("remote_only") === "1");
  const [needsVisa, setNeedsVisa] = useState(searchParams.get("needs_visa") === "1");
  const [paidOnly, setPaidOnly] = useState(searchParams.get("paid_only") === "1");
  const [isPending, startTransition] = useTransition();

  useEffect(() => {
    if (!initialized.current) {
      initialized.current = true;
      return;
    }
    const params = new URLSearchParams();
    params.set("step", String(step));
    if (persona) params.set("persona", persona);
    if (skillIds.size) params.set("skills", Array.from(skillIds).join(","));
    if (yearsExperience !== null) params.set("years_experience", String(yearsExperience));
    if (track) params.set("track", track);
    if (country) params.set("country", country);
    if (commitment) params.set("commitment", commitment);
    if (remoteOnly) params.set("remote_only", "1");
    if (needsVisa) params.set("needs_visa", "1");
    if (paidOnly) params.set("paid_only", "1");
    window.history.replaceState(null, "", `/intake?${params.toString()}`);
  }, [
    step,
    persona,
    skillIds,
    yearsExperience,
    track,
    country,
    commitment,
    remoteOnly,
    needsVisa,
    paidOnly,
  ]);

  function toggleSkill(id: string) {
    setSkillIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  function handleSubmit() {
    if (!persona || !track) return;
    const formData = new FormData();
    formData.set("persona", persona);
    formData.set("target_track", track);
    skillIds.forEach((id) => formData.append("skills", id));
    if (yearsExperience !== null) formData.set("years_experience", String(yearsExperience));
    formData.set("country", country);
    formData.set("commitment", commitment);
    if (remoteOnly) formData.set("remote_only", "on");
    if (needsVisa) formData.set("needs_visa", "on");
    if (paidOnly) formData.set("paid_only", "on");
    startTransition(() => {
      submitIntake(formData);
    });
  }

  // R10: pre-fills Step 1's already-editable controls from a parsed resume —
  // union skills rather than replace, so nothing the user already checked is
  // clobbered, and reveal the full skill list if a parsed skill is hidden
  // behind "+N more".
  function handleParsed(result: ResumeParseResult) {
    if (result.persona) setPersona(result.persona);
    if (result.years_experience !== null) setYearsExperience(result.years_experience);
    if (result.skills.length) {
      setSkillIds((prev) => new Set([...prev, ...result.skills]));
      if (result.skills.some((id) => !QUICK_SKILL_IDS.includes(id))) {
        setShowAllSkills(true);
      }
    }
  }

  const quickSkills = skills.filter((s) => QUICK_SKILL_IDS.includes(s.id));
  const restSkills = skills.filter((s) => !QUICK_SKILL_IDS.includes(s.id));
  const selectedPersonaSummary = persona
    ? `${PERSONAS.find((p) => p.id === persona)?.label} · ${
        Array.from(skillIds)
          .map((id) => skills.find((s) => s.id === id)?.label ?? id)
          .join(", ") || "No skills yet"
      }`
    : "";

  return (
    <>
      <section className="bg-butter px-6 py-8 sm:px-[72px]">
        <div className="mb-5 flex flex-wrap items-center gap-3">
          <span className="text-[11px] font-extrabold tracking-[0.16em] text-indigo uppercase">
            Step {step} of 2
          </span>
          <span
            className={`h-[5px] w-[70px] rounded-[3px] sm:w-[90px] ${
              step >= 1 ? "bg-periwinkle" : "bg-rule-butter"
            }`}
          />
          <span
            className={`h-[5px] w-[70px] rounded-[3px] sm:w-[90px] ${
              step >= 2 ? "bg-periwinkle" : "bg-rule-butter"
            }`}
          />
          {step === 2 && (
            <>
              <span className="text-[12px] font-semibold tracking-[0.06em] text-text-soft uppercase">
                {selectedPersonaSummary}
              </span>
              <button
                type="button"
                onClick={() => setStep(1)}
                className="text-[13px] font-bold text-indigo"
              >
                Edit
              </button>
            </>
          )}
        </div>

        <div className="flex flex-col items-start gap-6 sm:flex-row sm:items-end sm:gap-12">
          <h1 className="m-0 flex-grow font-display text-[32px] leading-[1.04] tracking-[-0.02em] text-ink uppercase sm:text-[46px]">
            {step === 1 ? (
              <>
                Where are you
                <br />
                right now?
              </>
            ) : (
              <>
                Where do you
                <br />
                want to end up?
              </>
            )}
          </h1>
          <p className="m-0 max-w-[440px] text-[15px] leading-[1.6] text-text-mid">
            {step === 1
              ? "Pick the closest match — you can change any of this later, and nothing here needs an account."
              : "One track for now. Nothing here locks you in, and you can run the router again for a different destination."}
          </p>
        </div>
      </section>

      {step === 1 ? (
        <StepOne
          persona={persona}
          setPersona={setPersona}
          skillIds={skillIds}
          toggleSkill={toggleSkill}
          quickSkills={quickSkills}
          restSkills={restSkills}
          showAllSkills={showAllSkills}
          setShowAllSkills={setShowAllSkills}
          onContinue={() => setStep(2)}
          onParsed={handleParsed}
        />
      ) : (
        <StepTwo
          track={track}
          setTrack={setTrack}
          quizQuestions={quizQuestions}
          country={country}
          setCountry={setCountry}
          commitment={commitment}
          setCommitment={setCommitment}
          remoteOnly={remoteOnly}
          setRemoteOnly={setRemoteOnly}
          needsVisa={needsVisa}
          setNeedsVisa={setNeedsVisa}
          paidOnly={paidOnly}
          setPaidOnly={setPaidOnly}
          onBack={() => setStep(1)}
          onSubmit={handleSubmit}
          isPending={isPending}
        />
      )}
    </>
  );
}

function StepOne({
  persona,
  setPersona,
  skillIds,
  toggleSkill,
  quickSkills,
  restSkills,
  showAllSkills,
  setShowAllSkills,
  onContinue,
  onParsed,
}: {
  persona: Persona | null;
  setPersona: (p: Persona) => void;
  skillIds: Set<string>;
  toggleSkill: (id: string) => void;
  quickSkills: Skill[];
  restSkills: Skill[];
  showAllSkills: boolean;
  setShowAllSkills: (v: boolean) => void;
  onContinue: () => void;
  onParsed: (result: ResumeParseResult) => void;
}) {
  return (
    <section className="flex flex-col gap-8 bg-cream px-6 py-8 sm:px-[72px] lg:flex-row">
      <div className="flex flex-col gap-6 lg:w-[740px]">
        <fieldset className="m-0 border-0 p-0">
          <legend className="mb-3 p-0 text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
            Current role
          </legend>
          <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
            {PERSONAS.map((p) => (
              <label
                key={p.id}
                className={`flex cursor-pointer items-start gap-3 rounded-card border-2 p-4 ${
                  persona === p.id
                    ? "border-indigo bg-butter"
                    : "border-rule-cream bg-white"
                }`}
              >
                <input
                  type="radio"
                  name="persona"
                  value={p.id}
                  checked={persona === p.id}
                  onChange={() => setPersona(p.id)}
                  className="mt-0.5 h-4 w-4"
                />
                <span>
                  <span className="block text-[15px] font-extrabold text-ink">{p.label}</span>
                  <span className="mt-0.5 block text-[12px] text-text-soft">
                    {p.description}
                  </span>
                </span>
              </label>
            ))}
            {COMING_SOON_PERSONAS.map((label) => (
              <div
                key={label}
                className="flex items-center gap-3 rounded-card border-2 border-dashed border-rule-dashed p-4"
              >
                <span className="text-[14px] font-semibold text-text-faint">{label}</span>
                <span className="ml-auto rounded-pill bg-tint-blue px-2.5 py-1 text-[10px] font-extrabold tracking-[0.1em] text-indigo uppercase">
                  v1
                </span>
              </div>
            ))}
          </div>
        </fieldset>

        <fieldset className="m-0 border-0 p-0">
          <legend className="mb-3 p-0 text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
            Skills you&apos;d claim on a CV
          </legend>
          <div className="flex flex-wrap gap-2">
            {quickSkills.map((s) => (
              <SkillChip
                key={s.id}
                skill={s}
                checked={skillIds.has(s.id)}
                onToggle={() => toggleSkill(s.id)}
              />
            ))}
            {!showAllSkills && (
              <button
                type="button"
                onClick={() => setShowAllSkills(true)}
                className="rounded-pill border-2 border-dashed border-rule-dashed px-4 py-2 text-[13px] font-semibold text-text-faint"
              >
                + {restSkills.length} more
              </button>
            )}
            {showAllSkills &&
              restSkills.map((s) => (
                <SkillChip
                  key={s.id}
                  skill={s}
                  checked={skillIds.has(s.id)}
                  onToggle={() => toggleSkill(s.id)}
                />
              ))}
          </div>
        </fieldset>

        <div className="flex flex-wrap items-center gap-4">
          <button
            type="button"
            disabled={!persona}
            onClick={onContinue}
            className="rounded-pill bg-periwinkle px-7 py-3.5 text-[13px] font-extrabold tracking-[0.06em] text-white uppercase disabled:opacity-40"
          >
            Continue
          </button>
          <span className="text-[13px] text-text-muted">No account needed to see your path.</span>
        </div>
      </div>

      <aside className="flex flex-col gap-3 lg:w-[356px]">
        <div className="rounded-panel bg-periwinkle p-5">
          <span className="mb-3 block text-[11px] font-extrabold tracking-[0.16em] text-butter uppercase">
            What you get
          </span>
          <p className="mb-4 text-[14px] leading-[1.6] text-white">
            A path page with the gap between here and there, the route people usually
            take, and open programs split three ways.
          </p>
          <div className="flex flex-col gap-1.5">
            <div className="flex items-center gap-2.5 rounded-pill bg-cream px-3.5 py-2.5">
              <span className="text-[12px] font-extrabold tracking-[0.08em] text-ink-body uppercase">
                Apply now
              </span>
              <span className="ml-auto text-[12px] text-text-soft">at your level</span>
            </div>
            <div className="flex items-center gap-2.5 rounded-pill bg-butter px-3.5 py-2.5">
              <span className="text-[12px] font-extrabold tracking-[0.08em] text-ink-body uppercase">
                Stretch
              </span>
              <span className="ml-auto text-[12px] text-text-soft">one step up</span>
            </div>
            <div className="flex items-center gap-2.5 rounded-pill border-2 border-on-blue-border px-3.5 py-2.5">
              <span className="text-[12px] font-extrabold tracking-[0.08em] text-white uppercase">
                Later
              </span>
              <span className="ml-auto text-[12px] text-on-blue-soft">where it leads</span>
            </div>
          </div>
        </div>

        <ResumePasteAside onParsed={onParsed} />
      </aside>
    </section>
  );
}

function SkillChip({
  skill,
  checked,
  onToggle,
}: {
  skill: Skill;
  checked: boolean;
  onToggle: () => void;
}) {
  return (
    <label
      className={`inline-flex cursor-pointer items-center gap-2 rounded-pill border-2 px-4 py-2 text-[13px] font-semibold ${
        checked
          ? "border-periwinkle bg-periwinkle text-white"
          : "border-rule-blue bg-white text-ink-body"
      }`}
    >
      <input type="checkbox" checked={checked} onChange={onToggle} className="h-3.5 w-3.5" />
      {skill.label}
    </label>
  );
}

function StepTwo({
  track,
  setTrack,
  quizQuestions,
  country,
  setCountry,
  commitment,
  setCommitment,
  remoteOnly,
  setRemoteOnly,
  needsVisa,
  setNeedsVisa,
  paidOnly,
  setPaidOnly,
  onBack,
  onSubmit,
  isPending,
}: {
  track: Track | null;
  setTrack: (t: Track) => void;
  quizQuestions: FitQuizQuestion[];
  country: string;
  setCountry: (c: string) => void;
  commitment: Commitment;
  setCommitment: (c: Commitment) => void;
  remoteOnly: boolean;
  setRemoteOnly: (v: boolean) => void;
  needsVisa: boolean;
  setNeedsVisa: (v: boolean) => void;
  paidOnly: boolean;
  setPaidOnly: (v: boolean) => void;
  onBack: () => void;
  onSubmit: () => void;
  isPending: boolean;
}) {
  return (
    <>
      <section className="bg-cream px-6 py-7 sm:px-[72px]">
        <fieldset className="m-0 border-0 p-0">
          <legend className="sr-only">Where you want to end up</legend>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            {TRACKS.map((t) => (
              <label
                key={t.id}
                className={`block cursor-pointer rounded-panel border-2 p-5 ${
                  track === t.id ? "border-indigo bg-periwinkle" : "border-rule-cream bg-white"
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <input
                    type="radio"
                    name="target_track"
                    value={t.id}
                    checked={track === t.id}
                    onChange={() => setTrack(t.id)}
                    className="h-4 w-4"
                  />
                  <span
                    className={`text-[17px] font-extrabold ${
                      track === t.id ? "text-white" : "text-ink"
                    }`}
                  >
                    {t.label}
                  </span>
                </span>
                <span
                  className={`mt-3 block text-[13px] leading-[1.55] ${
                    track === t.id ? "text-on-blue-soft" : "text-text-soft"
                  }`}
                >
                  {t.description}
                </span>
              </label>
            ))}
          </div>

          <div className="mt-3 flex flex-col gap-3 sm:flex-row">
            {COMING_SOON_TRACKS.map((label) => (
              <div
                key={label}
                className="flex flex-grow items-center gap-3 rounded-pill border-2 border-dashed border-rule-dashed px-5 py-4"
              >
                <span className="text-[14px] font-semibold text-text-faint">{label}</span>
                <span className="ml-auto rounded-pill bg-tint-blue px-2.5 py-1 text-[10px] font-extrabold tracking-[0.1em] text-indigo uppercase">
                  v1
                </span>
              </div>
            ))}
            <FitQuiz questions={quizQuestions} onResult={setTrack} />
          </div>
        </fieldset>
      </section>

      <section className="bg-butter px-6 py-7 sm:px-[72px]">
        <div className="flex flex-col gap-8 lg:flex-row lg:items-start">
          <div className="lg:w-[740px]">
            <span className="block pb-3.5 text-[11px] font-extrabold tracking-[0.16em] text-indigo uppercase">
              Constraints
            </span>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 sm:gap-x-6 sm:gap-y-4">
              <div className="flex flex-col gap-1.5">
                <label htmlFor="country" className="text-[13px] font-bold text-ink">
                  Where you&apos;re based
                </label>
                <select
                  id="country"
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                  className="rounded-[9px] border-2 border-rule-butter bg-cream p-3 text-[14px] text-ink-body"
                >
                  {COUNTRIES.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>

              <div className="flex flex-col gap-1.5">
                <label htmlFor="commitment" className="text-[13px] font-bold text-ink">
                  How much you can take on
                </label>
                <select
                  id="commitment"
                  value={commitment}
                  onChange={(e) => setCommitment(e.target.value as Commitment)}
                  className="rounded-[9px] border-2 border-rule-butter bg-cream p-3 text-[14px] text-ink-body"
                >
                  {COMMITMENTS.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-[13px] font-bold text-ink">Location</span>
                <label className="flex items-center gap-2 text-[14px] text-text-mid">
                  <input
                    type="checkbox"
                    checked={remoteOnly}
                    onChange={(e) => setRemoteOnly(e.target.checked)}
                    className="h-[15px] w-[15px]"
                  />
                  Remote only
                </label>
              </div>

              <div className="flex flex-col gap-2">
                <span className="text-[13px] font-bold text-ink">Other</span>
                <label className="flex items-center gap-2 text-[14px] text-text-mid">
                  <input
                    type="checkbox"
                    checked={needsVisa}
                    onChange={(e) => setNeedsVisa(e.target.checked)}
                    className="h-[15px] w-[15px]"
                  />
                  I need visa sponsorship
                </label>
                <label className="flex items-center gap-2 text-[14px] text-text-mid">
                  <input
                    type="checkbox"
                    checked={paidOnly}
                    onChange={(e) => setPaidOnly(e.target.checked)}
                    className="h-[15px] w-[15px]"
                  />
                  Paid roles only
                </label>
              </div>
            </div>

            <div className="mt-6 flex items-center gap-4">
              <button
                type="button"
                disabled={!track || isPending}
                onClick={onSubmit}
                className="rounded-pill bg-periwinkle px-7 py-3.5 text-[13px] font-extrabold tracking-[0.06em] text-white uppercase disabled:opacity-40"
              >
                {isPending ? "Loading…" : "Show my path"}
              </button>
              <button
                type="button"
                onClick={onBack}
                className="text-[13px] font-bold text-text-soft"
              >
                Back
              </button>
            </div>
          </div>

          <aside className="rounded-panel border-2 border-periwinkle bg-cream p-5 lg:w-[356px]">
            <span className="mb-3 block text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
              A note on scope
            </span>
            <p className="m-0 text-[13px] leading-[1.65] text-text-mid">
              Early versions lean on programs that repeat on a known cycle — SPAR, MATS,
              BlueDot courses, university groups — rather than one-off openings. Dates
              show as approximate windows, and each card links to the source for the
              exact deadline.
            </p>
          </aside>
        </div>
      </section>
    </>
  );
}
