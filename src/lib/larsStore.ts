/**
 * Patient-record persistence for LARS scores and Manager logs.
 *
 * No Supabase tables exist yet for these records (only `profiles` / `user_profiles`),
 * so per the current plan we persist to the browser (localStorage). This is honest
 * in-app state — not a claim of server-side storage. When the Supabase schema gains
 * `lars_scores` / `manager_logs` tables, swap the read/write bodies here; the rest of
 * the app talks only to these functions.
 */
import type { LarsScoreResult, ManagerLog, ManagerResponse } from './api';

const SCORES_KEY = 'delarsify:lars_scores';
const LOGS_KEY = 'delarsify:manager_logs';
const DAYS_KEY = 'delarsify:manager_days';

export interface StoredLarsScore {
    id: string;
    recorded_at: string;         // ISO
    date: string;                // yyyy-mm-dd
    answers: Record<string, string>;
    result: LarsScoreResult;
    notes?: string;
}

export interface StoredManagerDay {
    id: string;
    recorded_at: string;
    response: ManagerResponse;
}

function read<T>(key: string): T[] {
    try {
        const raw = localStorage.getItem(key);
        return raw ? (JSON.parse(raw) as T[]) : [];
    } catch {
        return [];
    }
}

function write<T>(key: string, items: T[]): void {
    try {
        localStorage.setItem(key, JSON.stringify(items));
    } catch {
        // storage full / unavailable — fail quietly; callers keep in-memory state
    }
}

const uid = () => `${Date.now().toString(36)}-${Math.floor(performance.now()).toString(36)}`;

// ---- LARS scores ---------------------------------------------------------- //
export function getLarsScores(): StoredLarsScore[] {
    return read<StoredLarsScore>(SCORES_KEY).sort((a, b) => b.recorded_at.localeCompare(a.recorded_at));
}

export function saveLarsScore(entry: Omit<StoredLarsScore, 'id' | 'recorded_at'> & { recorded_at?: string }): StoredLarsScore {
    const record: StoredLarsScore = {
        id: uid(),
        recorded_at: entry.recorded_at ?? new Date().toISOString(),
        date: entry.date,
        answers: entry.answers,
        result: entry.result,
        notes: entry.notes,
    };
    write(SCORES_KEY, [record, ...read<StoredLarsScore>(SCORES_KEY)]);
    return record;
}

// ---- Manager logs --------------------------------------------------------- //
export function getManagerLogs(): ManagerLog[] {
    return read<ManagerLog>(LOGS_KEY);
}

export function saveManagerLog(log: ManagerLog): void {
    write(LOGS_KEY, [...read<ManagerLog>(LOGS_KEY), log]);
}

export function replaceManagerLogs(logs: ManagerLog[]): void {
    write(LOGS_KEY, logs);
}

export function clearManagerLogs(): void {
    write(LOGS_KEY, []);
}

// ---- Manager recommendation history (daily summaries) --------------------- //
export function getManagerDays(): StoredManagerDay[] {
    return read<StoredManagerDay>(DAYS_KEY).sort((a, b) => b.recorded_at.localeCompare(a.recorded_at));
}

export function saveManagerDay(response: ManagerResponse): StoredManagerDay {
    const record: StoredManagerDay = { id: uid(), recorded_at: new Date().toISOString(), response };
    write(DAYS_KEY, [record, ...read<StoredManagerDay>(DAYS_KEY)]);
    return record;
}
