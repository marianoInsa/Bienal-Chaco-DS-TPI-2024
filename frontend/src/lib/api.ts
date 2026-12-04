export function getApiUrl(): string {
  return (process.env.API_URL || process.env.NEXT_PUBLIC_API || "").replace(/\/+$/, "");
}
