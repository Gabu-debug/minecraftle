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
