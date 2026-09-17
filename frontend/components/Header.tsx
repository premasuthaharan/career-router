import Link from "next/link";

// Sign-in / saved-opportunities links from the mockups are R9 (accounts, P1) — not
// wired up yet, so they're left out here rather than rendered as dead links.
export function Header() {
  return (
    <header className="flex h-[68px] items-center gap-3.5 bg-periwinkle px-6 sm:px-[72px]">
      <Link href="/intake" className="flex items-center gap-3.5">
        <span
          aria-hidden="true"
          className="flex h-[26px] w-[26px] items-center justify-center rounded-[7px] bg-butter"
        >
          <svg
            width="14"
            height="14"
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
        <span className="font-display text-[15px] tracking-[0.04em] text-white uppercase">
          [Product Name]
        </span>
      </Link>
    </header>
  );
}
