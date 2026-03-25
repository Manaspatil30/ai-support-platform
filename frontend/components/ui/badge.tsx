import { cn } from "@/lib/utils";

const tones: Record<string, string> = {
  indexed: "bg-accentSoft text-teal-900",
  processing: "bg-amber-100 text-amber-900",
  uploaded: "bg-slate-100 text-slate-700",
  failed: "bg-red-100 text-red-700",
  resolved: "bg-accentSoft text-teal-900",
  in_progress: "bg-amber-100 text-amber-900",
  open: "bg-slate-100 text-slate-700",
};

export function Badge({ value }: { value: string }) {
  return (
    <span className={cn("rounded-full px-3 py-1 text-xs font-semibold", tones[value] ?? tones.open)}>
      {value.replace("_", " ")}
    </span>
  );
}
