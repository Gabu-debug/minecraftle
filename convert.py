"""One-time conversion of zachpmanson/minecraftle into a static site."""
import json, re, shutil
from pathlib import Path

for p in """.envrc .env.example misc loader prisma nix flake.lock flake.nix Makefile conversion_scripts
src/server src/pages/api src/utils/prisma.ts src/utils/trpc.ts src/pages/stats/[userId].tsx src/pages/reset.tsx
public/next.svg public/vercel.svg public/images/new.png public/images/original.png
public/data/old_recipes.json pnpm-lock.yaml pnpm-workspace.yaml""".split():
    shutil.rmtree(p) if Path(p).is_dir() else Path(p).unlink()

def write(p, s):
    Path(p).write_text(s.lstrip("\n"))

def sub(p, *pairs):
    s = Path(p).read_text()
    for a, b in pairs:
        s, n = re.subn(a, lambda m: m.expand(b), s, flags=re.S)
        assert n, (p, a)
    Path(p).write_text(s)

write(".gitignore", "node_modules/\n.next/\nout/\nnext-env.d.ts\n*.tsbuildinfo\n")
write("next.config.js", """
/** @type {import('next').NextConfig} */

// Repository path on GitHub Pages: https://<user>.github.io/minecraftle/
const basePath = process.env.BASE_PATH ?? "/minecraftle";

const nextConfig = {
  output: "export",
  basePath,
  trailingSlash: true,
  reactStrictMode: true,
  env: { NEXT_PUBLIC_PUBLIC_DIR: basePath },
};

export default nextConfig;
""")
write("src/utils/stats.ts", """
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
""")
write("src/pages/stats/index.tsx", """
import Row from "@/components/StatRow.component";
import { LOST, LocalStats, loadStats } from "@/utils/stats";
import { useEffect, useState } from "react";

export default function Stats() {
  const [stats, setStats] = useState<LocalStats>({});

  useEffect(() => setStats(loadStats()), []);

  const wins = Array.from({ length: LOST - 1 }, (_, i) => ({
    attempts: i + 1,
    count: stats[i + 1] ?? 0,
  }));
  const won = wins.reduce((sum, w) => sum + w.count, 0);
  const lost = stats[LOST] ?? 0;
  const total = won + lost;
  const totalAttempts = wins.reduce((sum, w) => sum + w.count * w.attempts, 0);

  return (
    <main className="flex flex-col items-center justify-center py-2 max-w-xl">
      <h2 className="text-2xl text-white p-2">Statistics</h2>
      <div className="w-full bg-transparent-black p-2 text-white">
        <table className="w-full">
          <tbody className="w-full">
            <Row left="Games played" right={total.toLocaleString()} />
            <Row left="Games won" right={won.toLocaleString()} />
            <Row left="Games lost" right={lost.toLocaleString()} />
            <Row left="Win% ratio" right={total ? Math.round((won / total) * 10000) / 100 + "%" : "-"} />
            <tr className="h-4"></tr>
            <Row left="Total attempts" right={totalAttempts.toLocaleString()} />
            {wins.map((w) => (
              <Row key={w.attempts} left={"Wins with " + w.attempts + " attempts"} right={w.count.toLocaleString()} />
            ))}
          </tbody>
        </table>
        <p className="pt-4 text-gray-400">Daily games only, saved in this browser.</p>
      </div>
    </main>
  );
}
""")
sub("src/pages/_document.tsx", (r"import Script[^\n]*\n", ""), (r"<Head>.*</Head>", "<Head />"))
sub("src/pages/_app.tsx",
    (r'import \{ trpc \} from "../utils/trpc"', 'import { PUBLIC_DIR } from "@/constants"'),
    (r"trpc\.withTRPC\(App\)", "App"), ("http-equiv", "httpEquiv"), ("icons//", "icons/"),
    (r'(href|content)="(/icons/[^"]+)"', r'\1={PUBLIC_DIR + "\2"}'))
sub("src/pages/index.tsx",
    (r'import \{ trpc \} from "@/utils/trpc"', 'import { LOST, recordGame } from "@/utils/stats"'),
    (r"  const submitGame[^\n]*\n\n", ""), ("userId, ", ""),
    (r"      submitGame\n.*?\n        \}\);\n", """      recordGame(gameState === "won" ? craftingTables.length : LOST);
      localStorage.setItem("lastGameDate", gameDate.toDateString());
"""))
sub("src/pages/layout.tsx", (r"\{.\/stats[^}]*\}[^}]*\}", '"/stats"'), ("setCursorItem, userId,", "setCursorItem,"))
sub("src/components/Popup.component.tsx", (r'\{userId \?[^}]*\}[^}]*\}', '"/stats"'),
    (r"    userId,\n", ""), (r"  console\.log[^\n]*\n", ""))
sub("src/components/MCButton.component.tsx", ('"/audio', 'PUBLIC_DIR + "/audio'),
    ("export default", 'import { PUBLIC_DIR } from "@/constants";\n\nexport default'))
sub("src/styles/globals.css", (r'url\("/', 'url("../../public/'))
sub("src/types.ts", (r"^import.*?\n};\n\n", ""), (r"\nexport type ScoreboardRow.*?\n};\n", ""))
sub("src/pages/how-to-play.tsx", (r'Source code:.*(\n      </div>\n    </main>)', r"""This is an unofficial copy, modified in December 2026 to run without a
          server: statistics stay in your browser and there is no global
          ranking.
        </p>
        <p>
          Source code of this version:{" "}
          <a href="https://github.com/Gabu-debug/minecraftle" className="text-blue-700">
            GitHub
          </a>{" "}
          (AGPL-3.0). Original project:{" "}
          <a href="https://github.com/zachpmanson/minecraftle" className="text-blue-700">
            zachpmanson/minecraftle
          </a>
          .
        </p>
        <p>
          NOT AN OFFICIAL MINECRAFT PRODUCT. NOT APPROVED BY OR ASSOCIATED WITH
          MOJANG OR MICROSOFT.
        </p>\1"""))
d = json.loads(Path("package.json").read_text())
d["dependencies"] = {k: v for k, v in d["dependencies"].items()
                     if k in ("@headlessui/react", "next", "react", "react-dom", "seedrandom")}
d["scripts"] = {"dev": "next dev", "build": "next build"}
write("package.json", json.dumps(d, indent=2) + "\n")
sub("README.md", (r"\[Play Minecraftle\].*(## Original Creators)", r"""[Play this version](https://gabu-debug.github.io/minecraftle/)

Unofficial modified copy of [zachpmanson/minecraftle](https://github.com/zachpmanson/minecraftle), made in December 2026 from commit ae9b32781f0d.

## Changes from the original

- Static site for GitHub Pages: the server, the Postgres database and the global ranking are gone.
- Statistics are kept in the browser (localStorage).
- The original's Google Analytics, music file and import scripts are removed.

## Building

Run "npm install", then "npm run build". The site is written to "out/"; the GitHub Actions workflow publishes it to GitHub Pages on every push to master.

## License

AGPL-3.0, like the original: see [LICENSE](LICENSE). Not an official Minecraft product; not approved by or associated with Mojang or Microsoft. Minecraft textures belong to Mojang.

\1"""))
Path("convert.py").unlink()
