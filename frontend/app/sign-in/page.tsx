import { redirect } from "next/navigation";

import { Header } from "@/components/Header";
import { SignInForm } from "@/components/SignInForm";
import { getCurrentUser } from "@/lib/supabase/server";

export default async function SignInPage() {
  const user = await getCurrentUser();
  if (user) redirect("/saved");

  return (
    <>
      <Header user={null} />
      <main className="flex flex-col gap-6 bg-cream px-6 py-11 sm:px-[72px]">
        <div>
          <span className="mb-2.5 block text-[11px] font-extrabold tracking-[0.16em] text-periwinkle uppercase">
            Sign in
          </span>
          <h1 className="m-0 font-display text-[28px] tracking-[-0.015em] text-ink uppercase sm:text-[36px]">
            Keep your path and saved programs
          </h1>
          <p className="mt-3 max-w-[480px] text-[14px] text-text-muted">
            We&apos;ll email you a one-time sign-in link — no password to remember.
          </p>
        </div>
        <SignInForm />
      </main>
    </>
  );
}
