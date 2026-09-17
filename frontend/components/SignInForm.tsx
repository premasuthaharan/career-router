"use client";

import { useState } from "react";

import { createSupabaseBrowserClient } from "@/lib/supabase/client";

// R9: email magic link only, no password. Resumes are parsed and discarded per
// CLAUDE.md's privacy rule — this form collects nothing but an email address.
export function SignInForm() {
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<"idle" | "sending" | "sent" | "error">("idle");

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setStatus("sending");
    const supabase = createSupabaseBrowserClient();
    const { error } = await supabase.auth.signInWithOtp({
      email,
      options: { emailRedirectTo: `${window.location.origin}/auth/callback` },
    });
    setStatus(error ? "error" : "sent");
  }

  if (status === "sent") {
    return (
      <p className="text-[14px] text-ink-body">
        Check {email} for a sign-in link.
      </p>
    );
  }

  return (
    <form onSubmit={handleSubmit} className="flex max-w-[360px] flex-col gap-3">
      <label htmlFor="email" className="text-[12px] font-extrabold tracking-[0.1em] text-ink-body uppercase">
        Email
      </label>
      <input
        id="email"
        name="email"
        type="email"
        required
        autoComplete="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        className="min-h-[44px] rounded-box border-2 border-periwinkle bg-white px-3.5 text-[14px] text-ink-body"
      />
      <button
        type="submit"
        disabled={status === "sending"}
        className="min-h-[44px] rounded-pill bg-periwinkle px-5 text-[13px] font-extrabold tracking-[0.08em] text-white uppercase disabled:opacity-50"
      >
        {status === "sending" ? "Sending…" : "Send magic link"}
      </button>
      {status === "error" && (
        <p className="text-[13px] text-red-700">
          Something went wrong sending the link. Try again.
        </p>
      )}
    </form>
  );
}
