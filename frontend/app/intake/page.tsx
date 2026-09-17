import { Suspense } from "react";

import { Header } from "@/components/Header";
import { IntakeForm } from "@/components/IntakeForm";
import { getSkills } from "@/lib/api";

export default async function IntakePage() {
  const skills = await getSkills();

  return (
    <>
      <Header />
      <Suspense>
        <IntakeForm skills={skills} />
      </Suspense>
    </>
  );
}
