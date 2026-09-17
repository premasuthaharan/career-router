import Link from "next/link";
import type { User } from "@supabase/supabase-js";

import { SignOutButton } from "@/components/SignOutButton";

// Sign-in / saved-opportunities links from the mockups (R9). `user` is read
// server-side by each page (lib/supabase/server.ts's getCurrentUser) and passed
// down — Header itself makes no auth calls.
export function Header({ user }: { user: User | null }) {
  return (
    <header className="flex h-[68px] items-center justify-between gap-3.5 bg-periwinkle px-6 sm:px-[72px]">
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

      <div className="flex items-center gap-4">
        {user ? (
          <>
            <Link href="/saved" className="text-[13px] font-bold text-white">
              Saved
            </Link>
            <span className="hidden text-[12px] text-on-blue-soft sm:inline">{user.email}</span>
            <SignOutButton />
          </>
        ) : (
          <Link href="/sign-in" className="text-[13px] font-bold text-white">
            Sign in
          </Link>
        )}
      </div>
    </header>
  );
}
