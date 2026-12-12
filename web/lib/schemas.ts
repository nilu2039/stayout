import { z } from "zod";

/** The undercut API's response shapes (docs/api/), checked at runtime; types are inferred from them. */

export const citedDecisionSchema = z.object({ ref: z.string(), title: z.string().nullable(), url: z.string().nullable() });

export const askResponseSchema = z.object({
  question: z.string(),
  answer: z.string(),
  cited_decisions: z.array(citedDecisionSchema),
  cited_articles: z.array(z.string()),
  /** Every decision matching the question's scope, counted by the API (null for one incident or a rule). */
  matching: z
    .object({
      filters: z.object({ driver: z.array(z.string()), event: z.array(z.string()), offence: z.array(z.string()) }).optional(),
      total: z.number(),
      in_tables: z.number(),
      by_outcome: z.record(z.string(), z.number()),
      by_penalty_type: z.record(z.string(), z.number()),
    })
    .nullable(),
  /** Share link id: the page's address becomes `/s/<id>`; null if the API could not store it. */
  id: z.string().nullable(),
  cached: z.boolean(),
});

export const sharedQuestionSchema = z.object({ id: z.string(), question: z.string() });

export const racePositionsSchema = z.object({
  ref: z.string(),
  event: z.string(),
  laps: z.number(),
  incident_lap: z.number().nullable(),
  cars: z.array(
    z.object({ car_number: z.number(), driver_code: z.string(), involved: z.boolean(), positions: z.array(z.number()) }),
  ),
});

export const replaySchema = z.object({
  ref: z.string(),
  at: z.string(),
  message: z.string(),
  turn: z.number().nullable(),
  lap: z.number().nullable(),
  timing: z.enum(["race_control", "closest_approach", "minute"]),
  track: z.array(z.array(z.number())),
  cars: z.array(
    z.object({
      car_number: z.number(),
      driver_code: z.string(),
      pos: z.object({ t: z.array(z.number()), x: z.array(z.number()), y: z.array(z.number()) }),
      tel: z.object({
        t: z.array(z.number()),
        speed: z.array(z.number()),
        throttle: z.array(z.number()),
        brake: z.array(z.number()),
        gear: z.array(z.number()),
      }),
    }),
  ),
});

/** Error bodies of 429/503 (`{"detail": "..."}`); 422's detail is a list and 500s are plain text. */
export const errorBodySchema = z.object({ detail: z.string().min(1) });

/** Same limits as the API's AskRequest. */
export const questionSchema = z.string().trim().min(3).max(500);

export type CitedDecision = z.infer<typeof citedDecisionSchema>;
export type AskResponse = z.infer<typeof askResponseSchema>;
export type RacePositions = z.infer<typeof racePositionsSchema>;
export type Replay = z.infer<typeof replaySchema>;

const strings = z.array(z.string());
const decisionSummarySchema = z.object({
  ref: z.string(),
  title: z.string(),
  date: z.string().nullable(),
  event: z.string(),
  doc_number: z.number(),
  session: z.string().nullable(),
  driver: z.string().nullable(),
  drivers: strings,
  team: z.string().nullable(),
  offence_type: z.string().nullable(),
  penalty_type: z.string().nullable(),
  penalty_value: z.string().nullable(),
  outcome: z.string().nullable(),
  has_replay: z.boolean(),
});

export const decisionPageSchema = z.object({
  total: z.number(),
  page: z.number(),
  limit: z.number(),
  choices: z.object({ driver: strings, team: strings, event: strings, session: strings, offence: strings, penalty: strings }),
  decisions: z.array(decisionSummarySchema),
});

export const decisionDetailSchema = decisionSummarySchema.extend({
  url: z.string(),
  decision: z.string().nullable(),
  reasons: z.string().nullable(),
  penalty_points: z.number().nullable(),
  articles: z.array(z.object({
    ref: z.string(),
    source: z.object({
      ref: z.string(), doc_type: z.string(), issue: z.number(), pages: z.array(z.number()).nullable(), text: z.string(),
    }).nullable(),
  })),
  similar: z.array(decisionSummarySchema),
});

export type DecisionSummary = z.infer<typeof decisionSummarySchema>;
export type DecisionPage = z.infer<typeof decisionPageSchema>;

const ruleEntry = z.object({
  ref: z.string(), section: z.string(), title: z.string().nullable(), part: z.string().nullable(),
});
export const rulePageSchema = z.object({
  total: z.number(), entries: z.array(ruleEntry.extend({ preview: z.string() })),
});
export const ruleDetailSchema = ruleEntry.extend({
  doc_type: z.enum(["regulation", "guideline"]), issue: z.number(), issue_date: z.string().nullable(),
  pages: z.array(z.number()).nullable(), text: z.string(), decisions: z.array(decisionSummarySchema),
});
export type RuleDetail = z.infer<typeof ruleDetailSchema>;
export const explanationSchema = z.object({ explanation: z.string().min(1) });
