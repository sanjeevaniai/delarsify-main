import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Textarea } from "@/components/ui/textarea";
import { Calendar } from "@/components/ui/calendar";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { Badge } from "@/components/ui/badge";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CalendarIcon, Save, TrendingUp, AlertTriangle } from "lucide-react";
import { format } from "date-fns";
import { useToast } from "@/hooks/use-toast";
import {
    getLarsQuestionnaire,
    scoreLars,
    ApiError,
    type LarsItem,
    type LarsScoreResult,
} from "@/lib/api";
import { getLarsScores, saveLarsScore, type StoredLarsScore } from "@/lib/larsStore";

/**
 * Daily LARS symptom tracker. Uses the validated questionnaire and server-side
 * scoring (Emmertsen & Laurberg 2012) — the same engine as the LARS Score page,
 * so a tracked entry and a one-off score are computed identically. Persists to the
 * patient record (local store) so trends appear on the dashboard.
 */
const categoryColor = (category: string) => {
    if (category === 'No LARS') return 'bg-green-500';
    if (category === 'Minor LARS') return 'bg-yellow-500';
    return 'bg-red-500';
};

const LARSSymptomTracker = ({ onSaved }: { onSaved?: () => void }) => {
    const [selectedDate, setSelectedDate] = useState<Date>(new Date());
    const [items, setItems] = useState<LarsItem[]>([]);
    const [instrument, setInstrument] = useState('');
    const [answers, setAnswers] = useState<Record<string, string>>({});
    const [notes, setNotes] = useState("");
    const [result, setResult] = useState<LarsScoreResult | null>(null);
    const [loadError, setLoadError] = useState<string | null>(null);
    const [saving, setSaving] = useState(false);
    const [entries, setEntries] = useState<StoredLarsScore[]>([]);
    const { toast } = useToast();

    useEffect(() => {
        getLarsQuestionnaire()
            .then((q) => { setItems(q.items); setInstrument(q.instrument); })
            .catch((e) => setLoadError(e instanceof ApiError ? e.message : String(e)));
        setEntries(getLarsScores());
    }, []);

    const isComplete = items.length > 0 && items.every((i) => answers[i.id]);

    const handleSave = async () => {
        if (!isComplete) return;
        setSaving(true);
        try {
            const res = await scoreLars(answers);
            setResult(res);
            saveLarsScore({
                date: selectedDate.toISOString().slice(0, 10),
                recorded_at: selectedDate.toISOString(),
                answers,
                result: res,
                notes,
            });
            setEntries(getLarsScores());
            toast({ title: "Saved", description: `LARS score ${res.total}/42 — ${res.category}` });
            setAnswers({});
            setNotes("");
            onSaved?.();
        } catch (e) {
            toast({
                title: "Couldn't save",
                description: e instanceof ApiError ? e.message : String(e),
                variant: "destructive",
            });
        } finally {
            setSaving(false);
        }
    };

    return (
        <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                {/* Symptom Entry Form */}
                <Card>
                    <CardHeader>
                        <CardTitle>Daily Symptom Assessment</CardTitle>
                        <CardDescription>
                            {instrument || 'Validated LARS questionnaire (Emmertsen & Laurberg, 2012)'}
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-6">
                        <div>
                            <Label>Date</Label>
                            <Popover>
                                <PopoverTrigger asChild>
                                    <Button variant="outline" className="w-full justify-start text-left font-normal">
                                        <CalendarIcon className="mr-2 h-4 w-4" />
                                        {selectedDate ? format(selectedDate, "PPP") : "Select date"}
                                    </Button>
                                </PopoverTrigger>
                                <PopoverContent className="w-auto p-0">
                                    <Calendar mode="single" selected={selectedDate} onSelect={(d) => d && setSelectedDate(d)} initialFocus />
                                </PopoverContent>
                            </Popover>
                        </div>

                        {loadError ? (
                            <Alert className="border-red-300">
                                <AlertTriangle className="h-4 w-4 text-red-500" />
                                <AlertDescription className="text-red-700 dark:text-red-300">
                                    Couldn't load the validated questionnaire: {loadError}
                                </AlertDescription>
                            </Alert>
                        ) : (
                            items.map((item, index) => (
                                <div key={item.id} className="space-y-3">
                                    <Label className="text-sm font-medium">{index + 1}. {item.question}</Label>
                                    <RadioGroup
                                        value={answers[item.id] ?? ""}
                                        onValueChange={(value) => setAnswers((prev) => ({ ...prev, [item.id]: value }))}
                                    >
                                        {item.options.map((option) => (
                                            <div key={option.key} className="flex items-center space-x-2">
                                                <RadioGroupItem value={option.key} id={`${item.id}-${option.key}`} />
                                                <Label htmlFor={`${item.id}-${option.key}`} className="text-sm cursor-pointer flex-1">
                                                    {option.label}
                                                </Label>
                                            </div>
                                        ))}
                                    </RadioGroup>
                                </div>
                            ))
                        )}

                        <div>
                            <Label>Additional Notes</Label>
                            <Textarea value={notes} onChange={(e) => setNotes(e.target.value)}
                                placeholder="Any additional observations about your symptoms..." className="min-h-[80px]" />
                        </div>

                        <Button onClick={handleSave} disabled={saving || !isComplete} className="w-full">
                            <Save className="w-4 h-4 mr-2" />
                            {saving ? "Saving…" : "Score & Save Entry"}
                        </Button>
                    </CardContent>
                </Card>

                {/* Latest result & history */}
                <div className="space-y-6">
                    <Card>
                        <CardHeader><CardTitle>Latest Assessment</CardTitle></CardHeader>
                        <CardContent>
                            {result ? (
                                <div className="text-center space-y-4">
                                    <div>
                                        <div className="text-4xl font-bold text-primary">{result.total}</div>
                                        <div className="text-sm text-muted-foreground">/ {result.max_total} points</div>
                                    </div>
                                    <Badge className={`${categoryColor(result.category)} text-white`}>{result.category}</Badge>
                                    <div className="space-y-1 text-left">
                                        {items.map((item) => (
                                            <div key={item.id} className="flex justify-between text-sm text-muted-foreground">
                                                <span className="capitalize">{item.id.replace('_', ' ')}</span>
                                                <span>{result.item_points[item.id]} pts</span>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            ) : (
                                <p className="text-sm text-muted-foreground text-center py-6">
                                    Answer all five items and save to see your validated score.
                                </p>
                            )}
                        </CardContent>
                    </Card>

                    <Card>
                        <CardHeader>
                            <CardTitle className="flex items-center"><TrendingUp className="w-5 h-5 mr-2" />Recent Entries</CardTitle>
                        </CardHeader>
                        <CardContent>
                            <div className="space-y-3">
                                {entries.length === 0 ? (
                                    <p className="text-sm text-muted-foreground text-center py-4">
                                        No entries yet. Start tracking your symptoms!
                                    </p>
                                ) : (
                                    entries.slice(0, 6).map((entry) => (
                                        <div key={entry.id} className="flex items-center justify-between p-3 border border-border rounded-lg">
                                            <div>
                                                <p className="text-sm font-medium">{format(new Date(entry.date), "MMM dd, yyyy")}</p>
                                                <p className="text-xs text-muted-foreground">{entry.result.category}</p>
                                            </div>
                                            <Badge variant="outline">{entry.result.total}/{entry.result.max_total}</Badge>
                                        </div>
                                    ))
                                )}
                            </div>
                        </CardContent>
                    </Card>
                </div>
            </div>
        </div>
    );
};

export default LARSSymptomTracker;
