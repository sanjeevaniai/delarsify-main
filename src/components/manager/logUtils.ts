import type { ManagerLog } from '@/lib/api';

/** Human-readable one-line summary of a structured log entry. */
export function describeLog(log: ManagerLog): string {
    const t = new Date(log.timestamp);
    const time = isNaN(t.getTime()) ? '' : t.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const bits: string[] = [];
    const prefix = time ? `${time} · ` : '';

    switch (log.type) {
        case 'food':
            bits.push(log.description || 'food');
            if (log.texture) bits.push(log.texture);
            if (log.fiber) bits.push(`${log.fiber} fiber`);
            if (log.spice && log.spice !== 'none') bits.push(`${log.spice} spice`);
            if (log.fat_heavy) bits.push('fatty');
            if (log.large_portion) bits.push('large portion');
            if (log.caffeine) bits.push('caffeine');
            if (log.dairy) bits.push('dairy');
            break;
        case 'fluid':
            bits.push(`${log.amount_ml ?? 0} ml`);
            if (log.kind) bits.push(log.kind);
            if (log.electrolyte) bits.push('electrolyte');
            break;
        case 'bowel':
            if (log.consistency) bits.push(log.consistency);
            if (log.minutes_on_toilet != null) bits.push(`${log.minutes_on_toilet} min`);
            if (log.urgency) bits.push('urgency');
            if (log.clustering) bits.push('clustering');
            if (log.incontinence) bits.push('incontinence');
            if (log.blood) bits.push('blood');
            if (log.pain) bits.push('pain');
            if (bits.length === 0) bits.push('bowel movement');
            break;
        case 'medication':
            bits.push(log.name || 'medication');
            bits.push(log.took === false ? 'not taken' : 'taken');
            break;
        case 'sleep':
            bits.push(log.slept_well === false ? 'slept poorly' : 'slept well');
            if (log.hours != null) bits.push(`${log.hours} h`);
            if (log.woke_for_bowels) bits.push('woke for bowels');
            break;
        case 'activity':
            bits.push(log.able_to_move_about === false ? 'reduced mobility' : 'able to move about');
            break;
        case 'symptom':
            bits.push(log.symptom || 'symptom');
            if (log.severity != null) bits.push(`severity ${log.severity}/5`);
            break;
        default:
            bits.push(String(log.type));
    }
    return prefix + bits.join(', ');
}
