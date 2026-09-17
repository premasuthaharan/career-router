// Server-side Supabase client for Server Components, Server Actions, and Route
// Handlers — reads/writes the session cookie via next/headers' cookies(), which
// this Next.js version (16.3.5) exposes as async everywhere it's used here.
import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL!;
const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!;

export async function createSupabaseServerClient() {
  const cookieStore = await cookies();

  return createServerClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
    cookies: {
      getAll() {
        return cookieStore.getAll();
      },
      setAll(cookiesToSet) {
        try {
          for (const { name, value, options } of cookiesToSet) {
            cookieStore.set(name, value, options);
          }
        } catch {
          // Called from a Server Component (not a Server Action/Route Handler) —
          // cookies() is read-only there. proxy.ts refreshes the session on every
          // request, so this is safe to ignore.
        }
      },
    },
  });
}

// Convenience used by pages/layouts that only need to know who's signed in.
export async function getCurrentUser() {
  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  return user;
}

// The access token to forward to the FastAPI backend as `Authorization: Bearer
// <token>` (see backend/app/auth.py, which verifies it against Supabase).
export async function getAccessToken(): Promise<string | null> {
  const supabase = await createSupabaseServerClient();
  const {
    data: { session },
  } = await supabase.auth.getSession();
  return session?.access_token ?? null;
}
