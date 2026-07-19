import { useEffect, useRef, useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Mic, MicOff, Send, Trash2, Save, Info, AlertTriangle } from 'lucide-react';
import { logAndRecommend, managerRecommend, ApiError } from '@/lib/api';
import type { ManagerLog, ParseAndRecommendResponse } from '@/lib/api';
import { saveManagerLog, saveManagerDay } from '@/lib/larsStore';
import ManagerResults from './ManagerResults';
import { describeLog } from './logUtils';

// Minimal typing for the Web Speech API (not in lib.dom for all TS targets).
type SpeechRecognitionLike = {
    lang: string;
    interimResults: boolean;
    continuous: boolean;
    start: () => void;
    stop: () => void;
    onresult: ((e: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
    onerror: ((e: { error?: string }) => void) | null;
    onend: (() => void) | null;
};

function getSpeechRecognition(): (new () => SpeechRecognitionLike) | null {
    const w = window as unknown as {
        SpeechRecognition?: new () => SpeechRecognitionLike;
        webkitSpeechRecognition?: new () => SpeechRecognitionLike;
    };
    return w.SpeechRecognition || w.webkitSpeechRecognition || null;
}

interface ParsedState {
    logs: ManagerLog[];
    unparsed: string[];
    result: ParseAndRecommendResponse;
}

const ManagerVoiceLog = ({ onSaved }: { onSaved?: () => void }) => {
    const [text, setText] = useState('');
    const [listening, setListening] = useState(false);
    const [submitting, setSubmitting] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [notConfigured, setNotConfigured] = useState(false);
    const [parsed, setParsed] = useState<ParsedState | null>(null);
    const [saved, setSaved] = useState(false);
    const recognitionRef = useRef<SpeechRecognitionLike | null>(null);

    const speechSupported = !!getSpeechRecognition();

    useEffect(() => {
        return () => recognitionRef.current?.stop();
    }, []);

    const toggleListening = () => {
        const Ctor = getSpeechRecognition();
        if (!Ctor) return;
        if (listening) {
            recognitionRef.current?.stop();
            setListening(false);
            return;
        }
        const rec = new Ctor();
        rec.lang = 'en-US';
        rec.interimResults = true;
        rec.continuous = true;
        let finalText = text ? text + ' ' : '';
        rec.onresult = (e) => {
            let interim = '';
            for (let i = 0; i < e.results.length; i++) {
                interim += e.results[i][0].transcript;
            }
            setText((finalText + interim).trim());
        };
        rec.onerror = (e) => {
            setError(`Microphone/speech error${e?.error ? `: ${e.error}` : ''}. You can type your entry instead.`);
            setListening(false);
        };
        rec.onend = () => setListening(false);
        recognitionRef.current = rec;
        setError(null);
        rec.start();
        setListening(true);
    };

    const submit = async () => {
        const message = text.trim();
        if (!message) return;
        if (listening) {
            recognitionRef.current?.stop();
            setListening(false);
        }
        setSubmitting(true);
        setError(null);
        setNotConfigured(false);
        setParsed(null);
        setSaved(false);
        try {
            const result = await logAndRecommend(message);
            setParsed({ logs: result.parsed_logs, unparsed: result.unparsed, result });
        } catch (e) {
            if (e instanceof ApiError && (e.status === 503 || e.status === 501)) {
                // Backend has no parsing layer configured (needs an LLM provider).
                setNotConfigured(true);
            } else if (e instanceof ApiError && e.status === 422) {
                setError("We couldn't find anything loggable in that message. Try naming foods, fluids, bowel movements, meds, sleep, activity, or symptoms.");
            } else {
                setError(e instanceof Error ? e.message : String(e));
            }
        } finally {
            setSubmitting(false);
        }
    };

    const removeLog = (idx: number) => {
        if (!parsed) return;
        setParsed({ ...parsed, logs: parsed.logs.filter((_, i) => i !== idx) });
        setSaved(false);
    };

    const saveConfirmed = async () => {
        if (!parsed || parsed.logs.length === 0) return;
        setSubmitting(true);
        setError(null);
        try {
            // If the user removed entries, refresh the guidance for the kept set.
            let result = parsed.result;
            if (parsed.logs.length !== parsed.result.parsed_logs.length) {
                const refreshed = await managerRecommend(parsed.logs);
                result = { ...refreshed, parsed_logs: parsed.logs, unparsed: parsed.unparsed };
            }
            parsed.logs.forEach(saveManagerLog);
            saveManagerDay(result);
            setParsed({ ...parsed, result });
            setSaved(true);
            onSaved?.();
        } catch (e) {
            setError(e instanceof Error ? e.message : String(e));
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <div className="space-y-6">
            <Card>
                <CardHeader>
                    <CardTitle className="flex items-center">
                        <Mic className="w-5 h-5 mr-2 text-primary" />
                        Log your day — speak or type
                    </CardTitle>
                    <CardDescription>
                        Describe your day in plain language (e.g. "had a spicy takeout at lunch, then
                        rushed to the toilet twice, watery, and drank about 500 ml of water"). We'll turn
                        it into structured logs for you to confirm before saving.
                    </CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                    <Textarea
                        value={text}
                        onChange={(e) => setText(e.target.value)}
                        placeholder="Type here, or press the microphone and talk…"
                        className="min-h-[120px]"
                    />
                    <div className="flex flex-wrap items-center gap-3">
                        {speechSupported ? (
                            <Button
                                type="button"
                                variant={listening ? 'destructive' : 'outline'}
                                onClick={toggleListening}
                            >
                                {listening ? <MicOff className="w-4 h-4 mr-2" /> : <Mic className="w-4 h-4 mr-2" />}
                                {listening ? 'Stop' : 'Speak'}
                            </Button>
                        ) : (
                            <span className="text-xs text-muted-foreground">
                                Voice input isn't available in this browser — you can type instead.
                            </span>
                        )}
                        <Button type="button" onClick={submit} disabled={submitting || !text.trim()}>
                            <Send className="w-4 h-4 mr-2" />
                            {submitting ? 'Working…' : 'Interpret & get guidance'}
                        </Button>
                        {listening && (
                            <span className="flex items-center gap-2 text-sm text-red-600">
                                <span className="w-2 h-2 rounded-full bg-red-600 animate-pulse" /> listening…
                            </span>
                        )}
                    </div>

                    {notConfigured && (
                        <Alert className="border-amber-300 bg-amber-50 dark:bg-amber-950/40">
                            <Info className="w-4 h-4 text-amber-600" />
                            <AlertDescription className="text-amber-900 dark:text-amber-200">
                                Voice/chat logging isn't set up yet — the backend needs a language-model
                                provider configured to turn free text into structured logs. You can still
                                log using the quick-entry form below, which works without it.
                            </AlertDescription>
                        </Alert>
                    )}

                    {error && (
                        <Alert className="border-red-300">
                            <AlertTriangle className="w-4 h-4 text-red-500" />
                            <AlertDescription className="text-red-700 dark:text-red-300">{error}</AlertDescription>
                        </Alert>
                    )}
                </CardContent>
            </Card>

            {/* Parsed logs — confirm / edit before saving */}
            {parsed && (
                <Card>
                    <CardHeader>
                        <CardTitle>Confirm what we heard</CardTitle>
                        <CardDescription>
                            Review these {parsed.logs.length} entr{parsed.logs.length === 1 ? 'y' : 'ies'}. Remove
                            anything that's wrong, then save to your record.
                        </CardDescription>
                    </CardHeader>
                    <CardContent className="space-y-3">
                        {parsed.logs.length === 0 ? (
                            <p className="text-sm text-muted-foreground">
                                No entries left. Adjust your message and interpret again.
                            </p>
                        ) : (
                            parsed.logs.map((log, i) => (
                                <div key={i} className="flex items-center justify-between gap-3 rounded-lg border border-border p-3">
                                    <div className="flex items-center gap-3">
                                        <Badge variant="secondary" className="capitalize">{log.type}</Badge>
                                        <span className="text-sm">{describeLog(log)}</span>
                                    </div>
                                    <Button variant="ghost" size="icon" onClick={() => removeLog(i)} aria-label="Remove entry">
                                        <Trash2 className="w-4 h-4 text-muted-foreground" />
                                    </Button>
                                </div>
                            ))
                        )}
                        {parsed.unparsed.length > 0 && (
                            <p className="text-xs text-muted-foreground">
                                Not logged: {parsed.unparsed.join('; ')}
                            </p>
                        )}
                        <div className="flex items-center gap-3 pt-2">
                            <Button onClick={saveConfirmed} disabled={submitting || parsed.logs.length === 0}>
                                <Save className="w-4 h-4 mr-2" />
                                {saved ? 'Saved ✓' : 'Confirm & save to my record'}
                            </Button>
                            {saved && <span className="text-sm text-green-600">Saved to your record.</span>}
                        </div>
                    </CardContent>
                </Card>
            )}

            {/* Recommendations + red flags */}
            {parsed && <ManagerResults result={parsed.result} />}
        </div>
    );
};

export default ManagerVoiceLog;
