import type { ButtonHTMLAttributes, ReactNode } from "react";
import { cn } from "../../lib/utils";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  icon?: ReactNode;
};

export function Button({ className, variant = "secondary", icon, children, ...props }: Props) {
  const variants = {
    primary: "border-violet-400/30 bg-violet-500 text-white hover:bg-violet-400",
    secondary: "border-white/10 bg-zinc-900 text-zinc-100 hover:bg-zinc-800",
    ghost: "border-transparent bg-transparent text-zinc-300 hover:bg-white/5",
    danger: "border-red-500/30 bg-red-500/10 text-red-200 hover:bg-red-500/20"
  };
  return (
    <button
      className={cn(
        "inline-flex min-h-10 items-center justify-center gap-2 whitespace-nowrap rounded-md border px-4 py-2 text-sm font-medium transition disabled:cursor-not-allowed disabled:opacity-50",
        variants[variant],
        className
      )}
      {...props}
    >
      {icon}
      {children}
    </button>
  );
}
