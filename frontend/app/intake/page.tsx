import { Suspense } from "react";

import { Header } from "@/components/Header";
import { IntakeForm } from "@/components/IntakeForm";
import { getFitQuizQuestions, getSkills } from "@/lib/api";
import { getCurrentUser } from "@/lib/supabase/server";

export default async function IntakePage() {
  const [skills, quizQuestions, user] = await Promise.all([
    getSkills(),
    getFitQuizQuestions(),
    getCurrentUser(),
  ]);

  return (
    <>
      <Header user={user} />
      <Suspense>
        <IntakeForm skills={skills} quizQuestions={quizQuestions} />
      </Suspense>
    </>
  );
}
