import type { RoadmapStage as RoadmapStageType } from "@/lib/types";

export function RoadmapStage({
  stage,
  index,
  isTarget,
}: {
  stage: RoadmapStageType;
  index: number;
  isTarget: boolean;
}) {
  const number = String(index + 1).padStart(2, "0");

  if (isTarget) {
    return (
      <div className="flex flex-col gap-3 rounded-panel border-2 border-dashed border-on-blue-border p-5 sm:flex-row sm:items-center sm:gap-5 sm:rounded-pill">
        <span
          aria-hidden="true"
          className="flex h-[46px] w-[46px] flex-shrink-0 items-center justify-center rounded-full border-2 border-on-blue-border font-display text-[16px] text-white"
        >
          {number}
        </span>
        <div className="w-full flex-shrink-0 sm:w-[220px]">
          <span className="block text-[16px] font-extrabold text-white">{stage.name}</span>
          <span className="mt-0.5 block text-[12px] font-semibold tracking-[0.06em] text-on-blue-faint uppercase">
            The target
          </span>
        </div>
        {stage.duration && (
          <span className="text-[13px] text-on-blue-soft">{stage.duration}</span>
        )}
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3 rounded-panel bg-cream p-4 sm:flex-row sm:items-center sm:gap-5 sm:rounded-pill sm:px-6">
      <span
        aria-hidden="true"
        className="flex h-[46px] w-[46px] flex-shrink-0 items-center justify-center rounded-full bg-periwinkle font-display text-[16px] text-white"
      >
        {number}
      </span>
      <div className="w-full flex-shrink-0 sm:w-[220px]">
        <span className="block text-[16px] font-extrabold text-ink-body">{stage.name}</span>
        {stage.duration && (
          <span className="mt-0.5 block text-[12px] font-semibold tracking-[0.06em] text-periwinkle uppercase">
            {stage.duration}
          </span>
        )}
      </div>
      <div className="flex flex-wrap gap-x-5 gap-y-2">
        {stage.actions.map((action, i) => (
          <span key={i} className="inline-flex items-center gap-2 text-[13px] text-text-soft">
            <input
              type="checkbox"
              id={`stage-${index}-action-${i}`}
              className="h-[15px] w-[15px]"
            />
            <label htmlFor={`stage-${index}-action-${i}`}>{action.text}</label>
            {action.resource_url && (
              <a
                href={action.resource_url}
                target="_blank"
                rel="noopener noreferrer"
                className="font-bold text-indigo"
              >
                ↗
              </a>
            )}
          </span>
        ))}
      </div>
    </div>
  );
}
