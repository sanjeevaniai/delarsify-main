import React, { useEffect, useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Label } from '@/components/ui/label';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Calculator, AlertCircle, AlertTriangle, Save, CheckCircle } from 'lucide-react';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
    getLarsQuestionnaire,
    scoreLars,
    ApiError,
    type LarsItem,
    type LarsScoreResult,
} from '@/lib/api';
import { saveLarsScore } from '@/lib/larsStore';

/**
 * Validated LARS score (Emmertsen & Laurberg, 2012).
 *
 * The questions, options, and points come from the backend (GET
 * /lars-score/questionnaire) so the wording matches the validated instrument
 * exactly, and scoring is done server-side (POST /lars-score/score) — no
 * client-side re-implementation of the weights.
 */
const categoryColor = (category: string) => {
    if (category === 'No LARS') return 'bg-green-500';
    if (category === 'Minor LARS') return 'bg-yellow-500';
    return 'bg-red-500';
};

const LARSScoreCalculator: React.FC<{ onSaved?: () => void }> = ({ onSaved }) => {
    const [items, setItems] = useState<LarsItem[]>([]);
    const [instrument, setInstrument] = useState('');
    const [answers, setAnswers] = useState<Record<string, string>>({});
    const [result, setResult] = useState<LarsScoreResult | null>(null);
    const [loadError, setLoadError] = useState<string | null>(null);
    const [scoreError, setScoreError] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);
    const [scoring, setScoring] = useState(false);
    const [saved, setSaved] = useState(false);

    useEffect(() => {
        getLarsQuestionnaire()
            .then((q) => {
                setItems(q.items);
                setInstrument(q.instrument);
            })
            .catch((e) => setLoadError(e instanceof ApiError ? e.message : String(e)))
            .finally(() => setLoading(false));
    }, []);

    const isComplete = items.length > 0 && items.every((i) => answers[i.id]);

    const calculate = async () => {
        setScoring(true);
        setScoreError(null);
        setResult(null);
        setSaved(false);
        try {
            const res = await scoreLars(answers);
            setResult(res);
        } catch (e) {
            setScoreError(e instanceof ApiError ? e.message : String(e));
        } finally {
            setScoring(false);
        }
    };

    const save = () => {
        if (!result) return;
        const today = new Date();
        saveLarsScore({
            date: today.toISOString().slice(0, 10),
            answers,
            result,
        });
        setSaved(true);
        onSaved?.();
    };

    if (loading) {
        return (
            <Card className="w-full">
                <CardContent className="p-8 text-center text-muted-foreground">Loading validated questionnaire…</CardContent>
            </Card>
        );
    }

    if (loadError) {
        return (
            <Card className="w-full border-red-300">
                <CardContent className="p-8 text-center">
                    <AlertTriangle className="w-12 h-12 text-red-500 mx-auto mb-3" />
                    <h3 className="font-semibold text-red-700 mb-1">Couldn't load the questionnaire</h3>
                    <p className="text-sm text-muted-foreground">{loadError}</p>
                </CardContent>
            </Card>
        );
    }

    return (
        <Card className="w-full">
            <CardHeader>
                <CardTitle className="flex items-center gap-2">
                    <Calculator className="h-5 w-5" />
                    Validated LARS Score
                </CardTitle>
                <CardDescription>{instrument}. Scored on the backend — five items, total 0–42.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
                {items.map((item, index) => (
                    <div key={item.id} className="space-y-3">
                        <Label className="text-sm font-medium">
                            {index + 1}. {item.question}
                        </Label>
                        <RadioGroup
                            value={answers[item.id] ?? ''}
                            onValueChange={(value) => setAnswers((prev) => ({ ...prev, [item.id]: value }))}
                        >
                            {item.options.map((option) => (
                                <div key={option.key} className="flex items-center space-x-2">
                                    <RadioGroupItem value={option.key} id={`${item.id}-${option.key}`} />
                                    <Label htmlFor={`${item.id}-${option.key}`} className="text-sm cursor-pointer">
                                        {option.label}
                                    </Label>
                                </div>
                            ))}
                        </RadioGroup>
                    </div>
                ))}

                <Button onClick={calculate} disabled={!isComplete || scoring} className="w-full">
                    {scoring ? 'Scoring…' : 'Calculate LARS Score'}
                </Button>

                {scoreError && (
                    <Alert className="border-red-300">
                        <AlertTriangle className="h-4 w-4 text-red-500" />
                        <AlertDescription className="text-red-700 dark:text-red-300">{scoreError}</AlertDescription>
                    </Alert>
                )}

                {result && (
                    <div className="space-y-4">
                        <Alert>
                            <AlertCircle className="h-4 w-4" />
                            <AlertDescription>
                                <div className="space-y-3">
                                    <div className="flex items-center justify-between">
                                        <span className="text-lg font-semibold">
                                            Score: {result.total} / {result.max_total}
                                        </span>
                                        <Badge className={`${categoryColor(result.category)} text-white`}>
                                            {result.category}
                                        </Badge>
                                    </div>
                                    <Progress value={(result.total / result.max_total) * 100} className="h-2" />
                                    <div className="space-y-1">
                                        <p className="text-sm font-medium">Per-item breakdown:</p>
                                        {items.map((item) => (
                                            <div key={item.id} className="flex justify-between text-sm text-muted-foreground">
                                                <span className="capitalize">{item.id.replace('_', ' ')}</span>
                                                <span>{result.item_points[item.id]} pts</span>
                                            </div>
                                        ))}
                                    </div>
                                    <p className="text-xs text-muted-foreground">{result.instrument}</p>
                                </div>
                            </AlertDescription>
                        </Alert>

                        <div className="flex items-center gap-3">
                            <Button variant="outline" onClick={save} disabled={saved}>
                                <Save className="w-4 h-4 mr-2" />
                                {saved ? 'Saved ✓' : 'Save to my record'}
                            </Button>
                            {saved && (
                                <span className="flex items-center gap-1 text-sm text-green-600">
                                    <CheckCircle className="w-4 h-4" /> Saved
                                </span>
                            )}
                        </div>
                    </div>
                )}
            </CardContent>
        </Card>
    );
};

export default LARSScoreCalculator;
