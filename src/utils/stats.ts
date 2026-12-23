// Statistics kept only in this browser (the original site used a Postgres server).
const KEY = "local_stats";

/** Number of finished daily games per attempt count; 11 means lost. */
export type LocalStats = { [attempts: string]: number };

export const LOST = 11;

export function loadStats(): LocalStats {
  try {
    return JSON.parse(localStorage.getItem(KEY) ?? "{}") as LocalStats;
  } catch {
    return {};
  }
}

export function recordGame(attempts: number) {
  const stats = loadStats();
  stats[attempts] = (stats[attempts] ?? 0) + 1;
  localStorage.setItem(KEY, JSON.stringify(stats));
}
