interface LabelInfo {
  name: string;
  color: string;
  border: string;
  dot: string;
  bar: string;
}

const LABELS: Record<string, LabelInfo> = {
  "20":                   { name: "Hız Sınırı 20",        color: "text-sky-400",     border: "border-l-sky-500",     dot: "bg-sky-400",     bar: "bg-sky-500"     },
  "30":                   { name: "Hız Sınırı 30",        color: "text-sky-400",     border: "border-l-sky-500",     dot: "bg-sky-400",     bar: "bg-sky-500"     },
  "50":                   { name: "Hız Sınırı 50",        color: "text-sky-400",     border: "border-l-sky-500",     dot: "bg-sky-400",     bar: "bg-sky-500"     },
  "dur":                  { name: "Dur",                  color: "text-red-400",     border: "border-l-red-500",     dot: "bg-red-400",     bar: "bg-red-500"     },
  "durak":                { name: "Durak",                color: "text-violet-400",  border: "border-l-violet-500",  dot: "bg-violet-400",  bar: "bg-violet-500"  },
  "duz":                  { name: "Düz Git",              color: "text-emerald-400", border: "border-l-emerald-500", dot: "bg-emerald-400", bar: "bg-emerald-500" },
  "girisyok":             { name: "Giriş Yok",            color: "text-red-400",     border: "border-l-red-500",     dot: "bg-red-400",     bar: "bg-red-500"     },
  "ilerisag":             { name: "İleri-Sağ",            color: "text-amber-400",   border: "border-l-amber-500",   dot: "bg-amber-400",   bar: "bg-amber-500"   },
  "ilerisol":             { name: "İleri-Sol",            color: "text-amber-400",   border: "border-l-amber-500",   dot: "bg-amber-400",   bar: "bg-amber-500"   },
  "sag":                  { name: "Sağa Dön",             color: "text-cyan-400",    border: "border-l-cyan-500",    dot: "bg-cyan-400",    bar: "bg-cyan-500"    },
  "sagadonulmez":         { name: "Sağa Dönülmez",        color: "text-orange-400",  border: "border-l-orange-500",  dot: "bg-orange-400",  bar: "bg-orange-500"  },
  "sol":                  { name: "Sola Dön",             color: "text-cyan-400",    border: "border-l-cyan-500",    dot: "bg-cyan-400",    bar: "bg-cyan-500"    },
  "soladonulmez":         { name: "Sola Dönülmez",        color: "text-orange-400",  border: "border-l-orange-500",  dot: "bg-orange-400",  bar: "bg-orange-500"  },
  "tehlikeli_saga_donus": { name: "Tehlikeli Sağa Dönüş", color: "text-rose-400",    border: "border-l-rose-500",    dot: "bg-rose-400",    bar: "bg-rose-500"    },
  "tehlikeli_sola_donus": { name: "Tehlikeli Sola Dönüş", color: "text-rose-400",    border: "border-l-rose-500",    dot: "bg-rose-400",    bar: "bg-rose-500"    },
};

const FALLBACK: LabelInfo = {
  name: "Bilinmeyen",
  color: "text-slate-400",
  border: "border-l-slate-500",
  dot: "bg-slate-400",
  bar: "bg-slate-500",
};

export function getLabelInfo(key: string): LabelInfo {
  return LABELS[key] ?? { ...FALLBACK, name: key };
}
