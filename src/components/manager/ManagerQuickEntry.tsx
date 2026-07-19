import { useEffect, useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Plus, Trash2, Sparkles, AlertTriangle, ListChecks } from 'lucide-react';
import { managerRecommend, ApiError } from '@/lib/api';
import type { LogType, ManagerLog, ManagerResponse } from '@/lib/api';
import { getManagerLogs, saveManagerLog, replaceManagerLogs, saveManagerDay } from '@/lib/larsStore';
import ManagerResults from './ManagerResults';
import { describeLog } from './logUtils';

const LOG_TYPES: { value: LogType; label: string }[] = [
    { value: 'food', label: 'Food' },
    { value: 'fluid', label: 'Fluids' },
    { value: 'bowel', label: 'Bowel' },
    { value: 'medication', label: 'Medication' },
    { value: 'sleep', label: 'Sleep' },
    { value: 'activity', label: 'Activity' },
    { value: 'symptom', label: 'Symptom' },
];

const TEXTURES = ['liquid', 'semi_solid', 'solid'];
const FIBER = ['low', 'medium', 'high'];
const SPICE = ['none', 'mild', 'moderate', 'high'];
const CONSISTENCY = ['watery', 'loose', 'soft', 'formed', 'hard'];

const nowLocalInput = () => {
    const d = new Date();
    d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
    return d.toISOString().slice(0, 16);
};

type Draft = Record<string, unknown> & { type: LogType; time: string };

const emptyDraft = (type: LogType): Draft => ({ type, time: nowLocalInput() });

const Check = ({
    id, label, checked, onChange,
}: { id: string; label: string; checked: boolean; onChange: (v: boolean) => void }) => (
    <label htmlFor={id} className="flex items-center gap-2 text-sm cursor-pointer">
        <input id={id} type="checkbox" className="rounded" checked={checked} onChange={(e) => onChange(e.target.checked)} />
        {label}
    </label>
);

const ManagerQuickEntry = ({ onChange }: { onChange?: () => void }) => {
    const [logs, setLogs] = useState<ManagerLog[]>([]);
    const [draft, setDraft] = useState<Draft>(emptyDraft('bowel'));
    const [result, setResult] = useState<ManagerResponse | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        setLogs(getManagerLogs());
    }, []);

    const set = (k: string, v: unknown) => setDraft((d) => ({ ...d, [k]: v }));

    const addEntry = () => {
        const iso = new Date(draft.time).toISOString();
        const base: ManagerLog = { type: draft.type, timestamp: iso };
        const d = draft as Record<string, unknown>;
        let log: ManagerLog = base;
        switch (draft.type) {
            case 'food':
                log = {
                    ...base,
                    description: (d.description as string) || '',
                    texture: (d.texture as string) || 'solid',
                    fiber: (d.fiber as string) || 'medium',
                    spice: (d.spice as string) || 'none',
                    fat_heavy: !!d.fat_heavy,
                    large_portion: !!d.large_portion,
                    caffeine: !!d.caffeine,
                    dairy: !!d.dairy,
                };
                break;
            case 'fluid':
                log = { ...base, amount_ml: Number(d.amount_ml) || 0, kind: (d.kind as string) || 'water', electrolyte: !!d.electrolyte };
                break;
            case 'bowel':
                log = {
                    ...base,
                    consistency: (d.consistency as string) || 'formed',
                    minutes_on_toilet: d.minutes_on_toilet != null && d.minutes_on_toilet !== '' ? Number(d.minutes_on_toilet) : undefined,
                    urgency: !!d.urgency,
                    clustering: !!d.clustering,
                    incontinence: !!d.incontinence,
                    blood: !!d.blood,
                    pain: !!d.pain,
                };
                break;
            case 'medication':
                log = { ...base, name: (d.name as string) || '', took: d.took === undefined ? true : !!d.took, note: (d.note as string) || '' };
                break;
            case 'sleep':
                log = { ...base, slept_well: d.slept_well === undefined ? true : !!d.slept_well, hours: d.hours ? Number(d.hours) : undefined, woke_for_bowels: !!d.woke_for_bowels };
                break;
            case 'activity':
                log = { ...base, able_to_move_about: d.able_to_move_about === undefined ? true : !!d.able_to_move_about, note: (d.note as string) || '' };
                break;
            case 'symptom':
                log = { ...base, symptom: (d.symptom as string) || '', severity: Number(d.severity) || 1 };
                break;
        }
        saveManagerLog(log);
        const next = [...logs, log];
        setLogs(next);
        setResult(null);
        setDraft(emptyDraft(draft.type));
        onChange?.();
    };

    const removeLog = (idx: number) => {
        const next = logs.filter((_, i) => i !== idx);
        setLogs(next);
        replaceManagerLogs(next);
        setResult(null);
        onChange?.();
    };

    const getGuidance = async () => {
        if (logs.length === 0) return;
        setLoading(true);
        setError(null);
        try {
            const res = await managerRecommend(logs);
            setResult(res);
            saveManagerDay(res);
            onChange?.();
        } catch (e) {
            setError(e instanceof ApiError ? e.message : e instanceof Error ? e.message : String(e));
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Entry form */}
                <Card>
                    <CardHeader>
                        <CardTitle className="flex items-center">
                            <Plus className="w-5 h-5 mr-2 text-primary" />
                            Quick entry
                        </CardTitle>
                        <CardDescription>Add a timestamped entry. Everything is logged locally to your record.</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-4">
                        <div className="grid grid-cols-2 gap-4">
                            <div>
                                <Label>Type</Label>
                                <Select value={draft.type} onValueChange={(v) => setDraft(emptyDraft(v as LogType))}>
                                    <SelectTrigger><SelectValue /></SelectTrigger>
                                    <SelectContent>
                                        {LOG_TYPES.map((t) => <SelectItem key={t.value} value={t.value}>{t.label}</SelectItem>)}
                                    </SelectContent>
                                </Select>
                            </div>
                            <div>
                                <Label htmlFor="time">Time</Label>
                                <Input id="time" type="datetime-local" value={draft.time} onChange={(e) => set('time', e.target.value)} />
                            </div>
                        </div>

                        {draft.type === 'food' && (
                            <div className="space-y-3">
                                <div><Label>Description</Label><Input value={(draft.description as string) || ''} onChange={(e) => set('description', e.target.value)} placeholder="e.g. spicy takeout" /></div>
                                <div className="grid grid-cols-3 gap-3">
                                    <div><Label>Texture</Label>
                                        <Select value={(draft.texture as string) || 'solid'} onValueChange={(v) => set('texture', v)}>
                                            <SelectTrigger><SelectValue /></SelectTrigger>
                                            <SelectContent>{TEXTURES.map((x) => <SelectItem key={x} value={x}>{x.replace('_', ' ')}</SelectItem>)}</SelectContent>
                                        </Select></div>
                                    <div><Label>Fiber</Label>
                                        <Select value={(draft.fiber as string) || 'medium'} onValueChange={(v) => set('fiber', v)}>
                                            <SelectTrigger><SelectValue /></SelectTrigger>
                                            <SelectContent>{FIBER.map((x) => <SelectItem key={x} value={x}>{x}</SelectItem>)}</SelectContent>
                                        </Select></div>
                                    <div><Label>Spice</Label>
                                        <Select value={(draft.spice as string) || 'none'} onValueChange={(v) => set('spice', v)}>
                                            <SelectTrigger><SelectValue /></SelectTrigger>
                                            <SelectContent>{SPICE.map((x) => <SelectItem key={x} value={x}>{x}</SelectItem>)}</SelectContent>
                                        </Select></div>
                                </div>
                                <div className="grid grid-cols-2 gap-2">
                                    <Check id="fat_heavy" label="Fatty / heavy" checked={!!draft.fat_heavy} onChange={(v) => set('fat_heavy', v)} />
                                    <Check id="large_portion" label="Large portion" checked={!!draft.large_portion} onChange={(v) => set('large_portion', v)} />
                                    <Check id="caffeine" label="Caffeine" checked={!!draft.caffeine} onChange={(v) => set('caffeine', v)} />
                                    <Check id="dairy" label="Dairy" checked={!!draft.dairy} onChange={(v) => set('dairy', v)} />
                                </div>
                            </div>
                        )}

                        {draft.type === 'fluid' && (
                            <div className="grid grid-cols-2 gap-3">
                                <div><Label>Amount (ml)</Label><Input type="number" min="0" value={(draft.amount_ml as string) ?? ''} onChange={(e) => set('amount_ml', e.target.value)} /></div>
                                <div><Label>Kind</Label><Input value={(draft.kind as string) || ''} onChange={(e) => set('kind', e.target.value)} placeholder="water, ORS, coffee…" /></div>
                                <div className="col-span-2"><Check id="electrolyte" label="Electrolyte / ORS" checked={!!draft.electrolyte} onChange={(v) => set('electrolyte', v)} /></div>
                            </div>
                        )}

                        {draft.type === 'bowel' && (
                            <div className="space-y-3">
                                <div className="grid grid-cols-2 gap-3">
                                    <div><Label>Consistency</Label>
                                        <Select value={(draft.consistency as string) || 'formed'} onValueChange={(v) => set('consistency', v)}>
                                            <SelectTrigger><SelectValue /></SelectTrigger>
                                            <SelectContent>{CONSISTENCY.map((x) => <SelectItem key={x} value={x}>{x}</SelectItem>)}</SelectContent>
                                        </Select></div>
                                    <div><Label>Minutes on toilet</Label><Input type="number" min="0" value={(draft.minutes_on_toilet as string) ?? ''} onChange={(e) => set('minutes_on_toilet', e.target.value)} /></div>
                                </div>
                                <div className="grid grid-cols-2 gap-2">
                                    <Check id="urgency" label="Urgency (had to rush)" checked={!!draft.urgency} onChange={(v) => set('urgency', v)} />
                                    <Check id="clustering" label="Clustering (within 1 h)" checked={!!draft.clustering} onChange={(v) => set('clustering', v)} />
                                    <Check id="incontinence" label="Incontinence / leakage" checked={!!draft.incontinence} onChange={(v) => set('incontinence', v)} />
                                    <Check id="blood" label="Blood" checked={!!draft.blood} onChange={(v) => set('blood', v)} />
                                    <Check id="pain" label="Pain" checked={!!draft.pain} onChange={(v) => set('pain', v)} />
                                </div>
                            </div>
                        )}

                        {draft.type === 'medication' && (
                            <div className="space-y-3">
                                <div><Label>Name</Label><Input value={(draft.name as string) || ''} onChange={(e) => set('name', e.target.value)} placeholder="e.g. loperamide, psyllium" /></div>
                                <Check id="took" label="Taken" checked={draft.took === undefined ? true : !!draft.took} onChange={(v) => set('took', v)} />
                                <div><Label>Note</Label><Input value={(draft.note as string) || ''} onChange={(e) => set('note', e.target.value)} /></div>
                            </div>
                        )}

                        {draft.type === 'sleep' && (
                            <div className="space-y-3">
                                <Check id="slept_well" label="Slept well" checked={draft.slept_well === undefined ? true : !!draft.slept_well} onChange={(v) => set('slept_well', v)} />
                                <div><Label>Hours</Label><Input type="number" min="0" step="0.5" value={(draft.hours as string) ?? ''} onChange={(e) => set('hours', e.target.value)} /></div>
                                <Check id="woke_for_bowels" label="Woke for bowels" checked={!!draft.woke_for_bowels} onChange={(v) => set('woke_for_bowels', v)} />
                            </div>
                        )}

                        {draft.type === 'activity' && (
                            <div className="space-y-3">
                                <Check id="able_to_move_about" label="Able to move about" checked={draft.able_to_move_about === undefined ? true : !!draft.able_to_move_about} onChange={(v) => set('able_to_move_about', v)} />
                                <div><Label>Note</Label><Input value={(draft.note as string) || ''} onChange={(e) => set('note', e.target.value)} /></div>
                            </div>
                        )}

                        {draft.type === 'symptom' && (
                            <div className="grid grid-cols-2 gap-3">
                                <div><Label>Symptom</Label><Input value={(draft.symptom as string) || ''} onChange={(e) => set('symptom', e.target.value)} placeholder="bloating, nausea, fever…" /></div>
                                <div><Label>Severity (1–5)</Label><Input type="number" min="1" max="5" value={(draft.severity as string) ?? ''} onChange={(e) => set('severity', e.target.value)} /></div>
                            </div>
                        )}

                        <Button onClick={addEntry} className="w-full"><Plus className="w-4 h-4 mr-2" />Add entry</Button>
                    </CardContent>
                </Card>

                {/* Today's logs */}
                <Card>
                    <CardHeader>
                        <CardTitle className="flex items-center">
                            <ListChecks className="w-5 h-5 mr-2 text-primary" />
                            Logged entries ({logs.length})
                        </CardTitle>
                        <CardDescription>Collected entries used to generate your guidance.</CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-3">
                        {logs.length === 0 ? (
                            <p className="text-sm text-muted-foreground text-center py-6">
                                No entries yet. Add your first entry to build today's picture.
                            </p>
                        ) : (
                            <div className="space-y-2 max-h-[360px] overflow-y-auto">
                                {logs.map((log, i) => (
                                    <div key={i} className="flex items-center justify-between gap-3 rounded-lg border border-border p-2.5">
                                        <div className="flex items-center gap-2 min-w-0">
                                            <Badge variant="secondary" className="capitalize">{log.type}</Badge>
                                            <span className="text-sm truncate">{describeLog(log)}</span>
                                        </div>
                                        <Button variant="ghost" size="icon" onClick={() => removeLog(i)} aria-label="Remove entry">
                                            <Trash2 className="w-4 h-4 text-muted-foreground" />
                                        </Button>
                                    </div>
                                ))}
                            </div>
                        )}
                        <Button onClick={getGuidance} disabled={loading || logs.length === 0} className="w-full">
                            <Sparkles className="w-4 h-4 mr-2" />
                            {loading ? 'Analyzing…' : 'Get guidance for these logs'}
                        </Button>
                        {error && (
                            <Alert className="border-red-300">
                                <AlertTriangle className="w-4 h-4 text-red-500" />
                                <AlertDescription className="text-red-700 dark:text-red-300">{error}</AlertDescription>
                            </Alert>
                        )}
                    </CardContent>
                </Card>
            </div>

            {result && <ManagerResults result={result} />}
        </div>
    );
};

export default ManagerQuickEntry;
