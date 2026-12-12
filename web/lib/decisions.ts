import type { DecisionPage, DecisionSummary } from "./schemas.ts";

export const filterNames = ["driver", "team", "event", "session", "offence", "penalty"] as const;
export type Filters = Partial<DecisionPage["choices"] & { q: string[] }>;

export function decisionPath(ref: string) {
  return "/decisions/" + ref.split("/").map(encodeURIComponent).join("/");
}

/** App Router page params can still contain encoded spaces and accents. */
export function decisionRef({ season, event, number }: { season: string; event: string; number: string }) {
  if (!/^\d{4}$/.test(season) || !/^\d{1,8}$/.test(number)) return null;
  try {
    const name = decodeURIComponent(event);
    return name && name.length <= 120 && !name.includes("/") ? [season, name, number].join("/") : null;
  } catch {
    return null;
  }
}

export function archiveQuery(filters: Filters, page = 1) {
  const query = new URLSearchParams();
  for (const key of [...filterNames, "q"] as const) {
    for (const value of filters[key] ?? []) query.append(key, value);
  }
  if (page > 1) query.set("page", String(page));
  return query;
}

export function archivePath(filters: Filters, page = 1) {
  const query = archiveQuery(filters, page);
  return query.size ? `/decisions?${query}` : "/decisions";
}

export function readFilters(params: Record<string, string | string[] | undefined> | URLSearchParams) {
  const filters: Filters = {};
  for (const key of [...filterNames, "q"] as const) {
    const raw = params instanceof URLSearchParams ? params.getAll(key) : params[key];
    const values = (Array.isArray(raw) ? raw : [raw]).map(v => v?.trim().slice(0, 120) ?? "").filter(Boolean);
    const multiple = ["driver", "event", "offence"].includes(key);
    if (values.length) filters[key] = [...new Set(values)].slice(0, multiple ? 50 : 1);
  }
  const page = Number(params instanceof URLSearchParams ? params.getAll("page") : params.page);
  return { filters, page: Number.isInteger(page) && page > 0 && page <= 100000 ? page : 1 };
}

const labels: Record<string, string> = {
  none: "No penalty", unknown: "Not extracted", safety_car_vsc: "Safety car / VSC",
  parc_ferme: "Parc fermé", leaving_track_advantage: "Leaving the track and gaining an advantage",
  causing_collision: "Causing a collision", pit_lane_other: "Other pit lane offences",
};

export function label(value: string) {
  return Object.hasOwn(labels, value) ? labels[value] : value.charAt(0).toUpperCase() + value.slice(1).replaceAll("_", " ");
}

export function penalty(d: DecisionSummary) {
  if (d.penalty_type === "none") return label(d.outcome ?? "none");
  if (d.penalty_value && ["time_penalty", "fine", "grid_drop"].includes(d.penalty_type ?? "")) return d.penalty_value;
  return label(d.penalty_type ?? "unknown");
}

export function incident(title: string) {
  return title.replace(/^\W*(?:infr\w*|decision|offence)\s*[-–]\s*/i, "").replace(/^Car \d+\s*[-–]\s*/i, "");
}
