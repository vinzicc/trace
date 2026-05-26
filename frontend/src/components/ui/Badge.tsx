import type { ReactNode } from "react";
import { cn } from "../../lib/utils";

type Tone = "emerald" | "amber" | "red" | "zinc" | "violet";

export function Badge({ children, tone = "zinc" }: { children: ReactNode; tone?: Tone }) {
  const tones = {
    emerald: "border-emerald-400/30 bg-emerald-400/10 text-emerald-300",
    amber: "border-amber-400/30 bg-amber-400/10 text-amber-300",
    red: "border-red-400/30 bg-red-400/10 text-red-300",
    zinc: "border-white/10 bg-white/5 text-zinc-300",
    violet: "border-violet-400/30 bg-violet-400/10 text-violet-200"
  };
  return <span className={cn("inline-flex items-center rounded-md border px-2 py-1 text-xs font-medium", tones[tone])}>{children}</span>;
}
