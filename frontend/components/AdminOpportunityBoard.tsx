"use client";

import { useMemo, useState } from "react";

import { TRACKS } from "@/lib/catalog";
import { formatDeadline, verifiedAge } from "@/lib/format";
import type { AdminOpportunity } from "@/lib/types";

// R9a extension: a filterable, Notion-style board view of the *entire* curated
// catalog (every status, not just active) for admins — grouped into columns by
// track, same as a Notion database "grouped by" view, with a filter bar on top.
// Purely a visual aid: read-only, no write path here (CLAUDE.md — catalog edits
// go through a PR to catalog/*.yaml).
export function AdminOpportunityBoard({
  opportunities,
}: {
  opportunities: AdminOpportunity[];
}) {
  const [search, setSearch] = useState("");
  const [type, setType] = useState<string>("all");
  const [status, setStatus] = useState<string>("all");
  const [seniority, setSeniority] = useState<string>("all");
  const [remoteOnly, setRemoteOnly] = useState(false);
  const [paidOnly, setPaidOnly] = useState(false);
  const [bridgeOnly, setBridgeOnly] = useState(false);

  const types = useMemo(
    () => Array.from(new Set(opportunities.map((o) => o.type))).sort(),
    [opportunities]
  );
  const statuses = useMemo(
    () => Array.from(new Set(opportunities.map((o) => o.status))).sort(),
    [opportunities]
  );

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase();
    const level = seniority === "all" ? null : Number(seniority);
    return opportunities.filter((o) => {
      if (q && !`${o.title} ${o.org}`.toLowerCase().includes(q)) return false;
      if (type !== "all" && o.type !== type) return false;
      if (status !== "all" && o.status !== status) return false;
      if (level !== null) {
        if (o.seniority_min !== null && level < o.seniority_min) return false;
        if (o.seniority_max !== null && level > o.seniority_max) return false;
      }
      if (remoteOnly && !o.remote) return false;
      if (paidOnly && !o.paid) return false;
      if (bridgeOnly && !o.is_bridge) return false;
      return true;
    });
  }, [opportunities, search, type, status, seniority, remoteOnly, paidOnly, bridgeOnly]);

  const columns = [...TRACKS.map((t) => ({ id: t.id, label: t.label })), { id: "__none__", label: "Unassigned" }];

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-wrap items-center gap-3 rounded-panel border-2 border-rule-cream bg-white p-4">
        <input
          type="search"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search title or org"
          aria-label="Search title or org"
          className="min-w-[200px] flex-grow rounded-[6px] border-[1.5px] border-rule-cream px-3 py-2 text-[13px] text-ink-body"
        />
        <FilterSelect label="Type" value={type} onChange={setType} options={types} />
        <FilterSelect label="Status" value={status} onChange={setStatus} options={statuses} />
        <FilterSelect
          label="Seniority"
          value={seniority}
          onChange={setSeniority}
          options={["0", "1", "2", "3", "4"]}
          optionLabel={(v) => `S${v}`}
        />
        <ToggleChip label="Remote" checked={remoteOnly} onChange={setRemoteOnly} />
        <ToggleChip label="Paid" checked={paidOnly} onChange={setPaidOnly} />
        <ToggleChip label="Bridge" checked={bridgeOnly} onChange={setBridgeOnly} />
        <span className="text-[12px] font-semibold text-text-faint">
          {filtered.length} / {opportunities.length} shown
        </span>
      </div>

      <div className="flex gap-4 overflow-x-auto pb-2">
        {columns.map((col) => {
          const inColumn = filtered.filter((o) =>
            col.id === "__none__" ? o.tracks.length === 0 : o.tracks.includes(col.id)
          );
          return (
            <div key={col.id} className="flex w-[300px] flex-shrink-0 flex-col gap-3">
              <div className="flex items-center gap-2">
                <h3 className="m-0 font-display text-[13px] tracking-[0.06em] text-ink uppercase">
                  {col.label}
                </h3>
                <span className="rounded-pill bg-periwinkle px-2 py-0.5 text-[11px] font-bold text-white">
                  {inColumn.length}
                </span>
              </div>
              <div className="flex flex-col gap-3">
                {inColumn.length === 0 ? (
                  <p className="m-0 text-[12px] text-text-faint">No matches.</p>
                ) : (
                  inColumn.map((o) => <BoardCard key={`${col.id}-${o.source_url}`} opportunity={o} />)
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function FilterSelect({
  label,
  value,
  onChange,
  options,
  optionLabel,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: string[];
  optionLabel?: (value: string) => string;
}) {
  return (
    <label className="flex items-center gap-1.5 text-[12px] font-semibold text-text-muted">
      {label}
      <select
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="rounded-[6px] border-[1.5px] border-rule-cream px-2 py-1.5 text-[12px] text-ink-body"
      >
        <option value="all">All</option>
        {options.map((opt) => (
          <option key={opt} value={opt}>
            {optionLabel ? optionLabel(opt) : opt}
          </option>
        ))}
      </select>
    </label>
  );
}

function ToggleChip({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}) {
  return (
    <label
      className={
        checked
          ? "flex cursor-pointer items-center gap-1.5 rounded-pill bg-periwinkle px-3 py-1.5 text-[12px] font-bold text-white"
          : "flex cursor-pointer items-center gap-1.5 rounded-pill border-[1.5px] border-rule-cream px-3 py-1.5 text-[12px] font-semibold text-text-muted"
      }
    >
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
        className="sr-only"
      />
      {label}
    </label>
  );
}

function BoardCard({ opportunity: o }: { opportunity: AdminOpportunity }) {
  const seniorityLabel =
    o.seniority_min !== null || o.seniority_max !== null
      ? `S${o.seniority_min ?? 0}–S${o.seniority_max ?? 4}`
      : null;

  return (
    <div className="flex flex-col gap-2 rounded-card border-2 border-rule-cream bg-cream p-3.5">
      <div className="flex items-start justify-between gap-2">
        <a
          href={o.source_url}
          target="_blank"
          rel="noopener noreferrer"
          className="text-[13px] font-bold leading-tight text-ink-body no-underline"
        >
          {o.title}
        </a>
        {o.status !== "active" && (
          <span className="flex-shrink-0 rounded-pill border-[1.5px] border-rule-dashed px-2 py-0.5 text-[9px] font-extrabold tracking-[0.08em] text-text-faint uppercase">
            {o.status}
          </span>
        )}
      </div>
      <span className="text-[11px] font-semibold tracking-[0.04em] text-text-faint uppercase">
        {o.org}
      </span>
      <div className="flex flex-wrap gap-1.5">
        <Tag>{o.type}</Tag>
        {seniorityLabel && <Tag>{seniorityLabel}</Tag>}
        {o.remote && <Tag>Remote</Tag>}
        {o.paid && <Tag>Paid</Tag>}
        {o.is_bridge && <Tag>Bridge</Tag>}
      </div>
      <span className="text-[11px] font-semibold text-indigo">
        {o.deadline ? `Due ${formatDeadline(o.deadline)}` : (o.cycle_window ?? "Rolling")}
      </span>
      {o.last_verified && (
        <span className="text-[10px] text-text-faint">{verifiedAge(o.last_verified)}</span>
      )}
    </div>
  );
}

function Tag({ children }: { children: React.ReactNode }) {
  return (
    <span className="rounded-pill border-[1.5px] border-periwinkle px-2 py-0.5 text-[10px] font-bold text-indigo uppercase">
      {children}
    </span>
  );
}
