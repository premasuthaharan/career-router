export function GapColumn({
  count,
  label,
  skills,
  variant,
  caption,
}: {
  count: number;
  label: string;
  skills: string[];
  variant: "have" | "partial" | "missing";
  caption?: string;
}) {
  if (variant === "have") {
    return (
      <div className="flex-1 rounded-card bg-periwinkle p-5">
        <span className="block font-display text-[46px] leading-none text-butter">{count}</span>
        <span className="mt-2 mb-4 block text-[11px] font-extrabold tracking-[0.12em] text-white uppercase">
          {label}
        </span>
        <div className="flex flex-wrap gap-1.5">
          {skills.map((s) => (
            <span
              key={s}
              className="rounded-pill bg-white px-3 py-1.5 text-[12px] font-semibold text-ink-body"
            >
              {s}
            </span>
          ))}
        </div>
      </div>
    );
  }

  if (variant === "partial") {
    return (
      <div className="flex-1 rounded-card bg-butter p-5">
        <span className="block font-display text-[46px] leading-none text-periwinkle">
          {count}
        </span>
        <span className="mt-2 mb-4 block text-[11px] font-extrabold tracking-[0.12em] text-ink-body uppercase">
          {label}
        </span>
        <div className="flex flex-wrap gap-1.5">
          {skills.map((s) => (
            <span
              key={s}
              className="rounded-pill border-[1.5px] border-rule-butter bg-cream px-3 py-1.5 text-[12px] font-semibold text-ink-body"
            >
              {s}
            </span>
          ))}
        </div>
        {caption && <p className="mt-3.5 text-[12px] leading-[1.5] text-text-soft">{caption}</p>}
      </div>
    );
  }

  return (
    <div className="flex-1 rounded-card border-2 border-dashed border-periwinkle bg-cream p-5">
      <span className="block font-display text-[46px] leading-none text-periwinkle">{count}</span>
      <span className="mt-2 mb-4 block text-[11px] font-extrabold tracking-[0.12em] text-ink-body uppercase">
        {label}
      </span>
      <div className="flex flex-wrap gap-1.5">
        {skills.map((s) => (
          <span
            key={s}
            className="rounded-pill border-[1.5px] border-periwinkle px-3 py-1.5 text-[12px] font-semibold text-indigo"
          >
            {s}
          </span>
        ))}
      </div>
    </div>
  );
}
