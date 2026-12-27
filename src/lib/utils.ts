export function formatDate(value: string) { const date = new Date(value); if (Number.isNaN(date.getTime())) return "Unknown date"; return new Intl.DateTimeFormat("en-IN", { day: "numeric", month: "short", year: "numeric" }).format(date); }
export function shortId(value: string) { return value.slice(0, 8).toUpperCase(); }
export function statusLabel(status: string) { return status.replaceAll("_", " "); }
