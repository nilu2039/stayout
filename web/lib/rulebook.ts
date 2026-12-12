export const sections = new Map([
  ["A", { name: "General provisions", examples: ["A3.3.1", "Licences", "Appeals"] }],
  ["B", { name: "Sporting", examples: ["B1.8.5", "Safety car", "Pit lane"] }],
  ["C", { name: "Technical", examples: ["C16.2", "Front wing", "Fuel tank"] }],
  ["D", { name: "Financial · Teams", examples: ["D4.1.1", "Cost cap", "Reporting group"] }],
  ["E", { name: "Financial · Power unit manufacturers", examples: ["E2.3.1", "Power unit cost cap", "Reporting"] }],
  ["F", { name: "Operational", examples: ["F3.1.1", "Factory shutdown", "Wind tunnel"] }],
  ["ISC", { name: "International Sporting Code", examples: ["ISC 12.4.1", "Penalties", "Protests"] }],
  ["DSG", { name: "Driving standards", examples: ["DSG.A", "Overtaking", "Yellow flags"] }],
  ["PG", { name: "Penalties", examples: ["PG.42", "Speeding", "Reprimand"] }],
]);

export function rulePath(ref: string) {
  return "/rulebook?" + new URLSearchParams({ ref });
}

export function sectionPath(section: string, q = "", page = 1) {
  const params = new URLSearchParams({ section });
  if (q) params.set("q", q);
  if (page > 1) params.set("page", String(page));
  return "/rulebook?" + params;
}

// Verified against the archived 2026 PDFs. Never substitute a newer issue for an older excerpt.
const documents = "https://www.fia.com/system/files/documents/";
const guidelines = "https://www.fia.com/sites/default/files/";
const sources = new Map([
  ["A:3", documents + "fia_2026_f1_regulations_-_section_a_general_provisions_-_iss_03_-_2026-06-25.pdf"],
  ["B:9", documents + "fia_2026_f1_regulations_-_section_b_sporting_-_iss_09_-_2026-10-01.pdf"],
  ["C:21", documents + "fia_2026_f1_regulations_-_section_c_technical_-_iss_21_-_2026-10-19.pdf"],
  ["D:8", documents + "fia_2026_f1_regulations_-_section_d_financial_-_f1_teams_-_iss_08_-_2026-10-01.pdf"],
  ["E:7", documents + "fia_2026_f1_regulations_-_section_e_financial_-_pu_manufacturers_-_iss_07_-_2026-10-19.pdf"],
  ["F:11", documents + "fia_2026_f1_regulations_-_section_f_operational_-_iss_11_-_2026-10-01.pdf"],
  ["ISC:20260625", documents + "2026_international_sporting_code_fr-en_clean_version_25.06.2026.pdf"],
  ["DSG:1", guidelines + "2026_f1_driving_standards_guidelines.pdf"],
  ["PG:1", guidelines + "2026_f1_penalty_guidelines.pdf"],
]);

export function ruleSource(rule: { section: string; issue: number; pages: number[] | null }) {
  const url = sources.get(`${rule.section}:${rule.issue}`);
  if (!url) return null;
  const first = rule.pages?.[0];
  return first && first > 0 ? `${url}#page=${first}` : url;
}

/** Only treat a whole query as a reference. A phrase mentioning a rule is still a text search. */
export function searchReference(query: string) {
  const text = query.trim().replace(/\s+/g, " ").toUpperCase();
  const numbered = text.match(/^(ISC|[A-F]) ?(\d+(?:\.\d+)+)(?:\.?([A-Z])|\(([A-Z])\))?$/);
  if (numbered) {
    const [, code, number, letter, item] = numbered;
    return code + (code === "ISC" ? " " : "") + number + (letter ?? item ?? "").toLowerCase();
  }
  const appendix = text.match(/^(?:APPENDIX|APP\.?) ?([A-F]) ?(\d+(?:\.\d+)*)$/);
  if (appendix) return `APPENDIX ${appendix[1]}${appendix[2]}`;
  if (/^(?:PG[. ]\d+|DSG[. ](?:[A-L]|NOTES A-C|PREAMBLE|APPENDIX 1))$/.test(text)) {
    return text.replace(/^(PG|DSG) /, "$1.");
  }
  return null;
}
