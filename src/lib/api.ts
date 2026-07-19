/**
 * DeLARSify unified backend client.
 *
 * All engines are served by one FastAPI app (backend/app/service.py):
 *   GET  /health
 *   POST /llp/predict            GET /llp/model-card
 *   GET  /lars-score/questionnaire   POST /lars-score/score
 *   POST /manager/recommend
 *
 * Base URL comes from a single env var VITE_API_URL (default http://localhost:8100).
 * The older VITE_LLP_API_URL is still honored as a fallback so existing setups keep
 * working.
 */
export const API_URL: string =
    import.meta.env.VITE_API_URL ||
    import.meta.env.VITE_LLP_API_URL ||
    'http://localhost:8100';

/** Thrown for any non-2xx response or network failure — carries an honest message and the HTTP status (0 = network failure). */
export class ApiError extends Error {
    status: number;
    detail: string;
    constructor(message: string, status = 0, detail = '') {
        super(message);
        this.name = 'ApiError';
        this.status = status;
        this.detail = detail;
    }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
    let res: Response;
    try {
        res = await fetch(`${API_URL}${path}`, {
            headers: { 'Content-Type': 'application/json' },
            ...init,
        });
    } catch (e) {
        const detail = e instanceof Error ? e.message : String(e);
        throw new ApiError(
            `Could not reach the DeLARSify API at ${API_URL}. Is the backend running? (${detail})`,
            0,
            detail,
        );
    }
    if (!res.ok) {
        let detail = '';
        try {
            const body = await res.json();
            detail = typeof body?.detail === 'string' ? body.detail : JSON.stringify(body?.detail ?? body);
        } catch {
            // no JSON body
        }
        throw new ApiError(`API returned ${res.status}${detail ? `: ${detail}` : ''}`, res.status, detail);
    }
    return res.json() as Promise<T>;
}

// --------------------------------------------------------------------------- //
// LLP — LARS Likelihood Predictor
// --------------------------------------------------------------------------- //
export interface LLPRequest {
    anastomosis_height_cm: number;
    neoadjuvant_radiotherapy: boolean;
    total_mesorectal_excision: boolean;
    defunctioning_stoma: boolean;
    age?: number;
    sex?: string;
    bmi?: number;
    smoker?: boolean;
    diabetes?: boolean;
}

export interface LLPResponse {
    model_version: string;
    clinician_view: {
        probability_major_lars: number;
        risk_band: string;
        confidence: string;
        top_contributing_factors: { factor: string; detail: string; effect: string; log_odds: number }[];
        interpretation: string;
        caveat: string;
    };
    patient_view: { plain_language: string; what_it_means: string; caveat: string };
    disclaimer: string;
}

export const predictLLP = (body: LLPRequest) =>
    request<LLPResponse>('/llp/predict', { method: 'POST', body: JSON.stringify(body) });

// --------------------------------------------------------------------------- //
// Validated LARS score (Emmertsen & Laurberg 2012)
// --------------------------------------------------------------------------- //
export interface LarsOption { key: string; label: string; points: number }
export interface LarsItem { id: string; question: string; options: LarsOption[] }
export interface LarsQuestionnaire { instrument: string; items: LarsItem[] }

export interface LarsScoreResult {
    total: number;
    max_total: number;
    category: string;            // "No LARS" | "Minor LARS" | "Major LARS"
    is_major_lars: boolean;
    item_points: Record<string, number>;
    instrument: string;
}

export const getLarsQuestionnaire = () =>
    request<LarsQuestionnaire>('/lars-score/questionnaire');

export const scoreLars = (answers: Record<string, string>) =>
    request<LarsScoreResult>('/lars-score/score', {
        method: 'POST',
        body: JSON.stringify({ answers }),
    });

// --------------------------------------------------------------------------- //
// LARS Manager — educational recommendations from daily logs
// --------------------------------------------------------------------------- //
export type LogType = 'food' | 'fluid' | 'bowel' | 'medication' | 'sleep' | 'activity' | 'symptom';

export interface ManagerLog {
    type: LogType;
    timestamp: string;          // ISO 8601
    // food
    description?: string;
    texture?: string;
    fiber?: string;
    spice?: string;
    fat_heavy?: boolean;
    large_portion?: boolean;
    caffeine?: boolean;
    dairy?: boolean;
    // fluid
    amount_ml?: number;
    kind?: string;
    electrolyte?: boolean;
    // bowel
    consistency?: string;
    minutes_on_toilet?: number;
    urgency?: boolean;
    clustering?: boolean;
    incontinence?: boolean;
    blood?: boolean;
    pain?: boolean;
    // medication
    name?: string;
    took?: boolean;
    // sleep
    slept_well?: boolean;
    hours?: number;
    woke_for_bowels?: boolean;
    // activity
    able_to_move_about?: boolean;
    // symptom
    symptom?: string;
    severity?: number;
    note?: string;
}

export interface RedFlag { concern: string; action: string; urgency: 'urgent' | 'soon' }
export interface ManagerRecommendation {
    title: string;
    guidance: string;
    rationale: string;
    category: string;
    discuss_with_care_team: boolean;
}
export interface ManagerResponse {
    daily_summary: {
        fluid_ml_24h: number;
        bowel_movements_24h: number;
        loose_or_watery_24h: number;
        urgency_episodes_24h: number;
        clustering_episodes_24h: number;
        hours_since_last_bowel: number | null;
        slept_well: boolean | null;
    };
    when_to_reach_out: RedFlag[];
    recommendations: ManagerRecommendation[];
    disclaimer: string;
}

export const managerRecommend = (logs: ManagerLog[], now?: string) =>
    request<ManagerResponse>('/manager/recommend', {
        method: 'POST',
        body: JSON.stringify({ logs, now: now ?? null }),
    });

// Chat/voice → structured logs (+ recommendations in one call).
// The response is a ManagerResponse plus the parsed logs (for confirm/edit) and
// anything the parser couldn't turn into a log. Requires a parsing layer on the
// backend; when none is configured it responds 503 (ApiError.status === 503).
export interface ParseAndRecommendResponse extends ManagerResponse {
    parsed_logs: ManagerLog[];
    unparsed: string[];
}

export const logAndRecommend = (text: string, now?: string) =>
    request<ParseAndRecommendResponse>('/manager/log-and-recommend', {
        method: 'POST',
        body: JSON.stringify({ text, now: now ?? null }),
    });
