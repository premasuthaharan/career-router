import { Suspense } from "react";

import { Header } from "@/components/Header";
import { IntakeForm } from "@/components/IntakeForm";
import { getSkills } from "@/lib/api";
import { getCurrentUser } from "@/lib/supabase/server";

export default async function IntakePage() {
  const [skills, user] = await Promise.all([getSkills(), getCurrentUser()]);

  return (
    <>
      <Header user={user} />
      <Suspense>
        <IntakeForm skills={skills} />
      </Suspense>
    </>
  );
}
