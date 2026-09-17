export function verifiedAge(lastVerified: string | null): string | null {
  if (!lastVerified) return null;
  const days = Math.floor(
    (Date.now() - new Date(lastVerified).getTime()) / (1000 * 60 * 60 * 24)
  );
  if (days <= 0) return "Verified today";
  if (days === 1) return "Verified 1 day ago";
  return `Verified ${days} days ago`;
}

export function formatDeadline(deadline: string | null): string | null {
  if (!deadline) return null;
  return new Date(deadline).toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}
