import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { AlertTriangle, Phone, Lightbulb, BarChart3, Info } from 'lucide-react';
import type { ManagerResponse } from '@/lib/api';

/**
 * Renders a Manager engine response with the correct priority order:
 * red-flag "when to reach out" first (visually urgent), then recommendations,
 * then the daily summary, then the engine's disclaimer.
 */
const ManagerResults = ({ result }: { result: ManagerResponse }) => {
    const s = result.daily_summary;
    const summaryRows: { label: string; value: string }[] = [
        { label: 'Fluids (24 h)', value: `${s.fluid_ml_24h} ml` },
        { label: 'Bowel movements (24 h)', value: `${s.bowel_movements_24h}` },
        { label: 'Loose / watery (24 h)', value: `${s.loose_or_watery_24h}` },
        { label: 'Urgency episodes (24 h)', value: `${s.urgency_episodes_24h}` },
        { label: 'Clustering episodes (24 h)', value: `${s.clustering_episodes_24h}` },
        {
            label: 'Since last bowel movement',
            value: s.hours_since_last_bowel === null ? '—' : `${s.hours_since_last_bowel} h`,
        },
        { label: 'Slept well', value: s.slept_well === null ? '—' : s.slept_well ? 'Yes' : 'No' },
    ];

    return (
        <div className="space-y-6">
            {/* RED FLAGS — always first, visually prominent */}
            {result.when_to_reach_out.length > 0 && (
                <Card className="border-2 border-red-500 bg-red-50 dark:bg-red-950/40 dark:border-red-700">
                    <CardHeader>
                        <CardTitle className="flex items-center text-red-700 dark:text-red-300">
                            <Phone className="w-5 h-5 mr-2" />
                            When to reach out
                        </CardTitle>
                    </CardHeader>
                    <CardContent className="space-y-3">
                        {result.when_to_reach_out.map((flag, i) => (
                            <div
                                key={i}
                                className="flex items-start gap-3 rounded-lg border border-red-300 dark:border-red-800 bg-card dark:bg-red-950/60 p-3"
                            >
                                <AlertTriangle className="w-5 h-5 text-red-600 dark:text-red-400 mt-0.5 flex-shrink-0" />
                                <div className="flex-1">
                                    <div className="flex items-center gap-2">
                                        <p className="font-semibold text-red-800 dark:text-red-200">{flag.concern}</p>
                                        <Badge
                                            className={
                                                flag.urgency === 'urgent'
                                                    ? 'bg-red-600 text-white'
                                                    : 'bg-amber-500 text-white'
                                            }
                                        >
                                            {flag.urgency === 'urgent' ? 'Urgent' : 'Soon'}
                                        </Badge>
                                    </div>
                                    <p className="text-sm text-red-700 dark:text-red-300 mt-1">{flag.action}</p>
                                </div>
                            </div>
                        ))}
                    </CardContent>
                </Card>
            )}

            {/* Recommendations */}
            <Card>
                <CardHeader>
                    <CardTitle className="flex items-center">
                        <Lightbulb className="w-5 h-5 mr-2 text-primary" />
                        Today's guidance
                    </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                    {result.recommendations.map((rec, i) => (
                        <div key={i} className="rounded-lg border border-border p-4">
                            <div className="flex items-start justify-between gap-2">
                                <h4 className="font-semibold">{rec.title}</h4>
                                {rec.discuss_with_care_team && (
                                    <Badge variant="outline" className="border-amber-400 text-amber-600 dark:text-amber-400 whitespace-nowrap">
                                        Discuss with care team
                                    </Badge>
                                )}
                            </div>
                            <p className="text-sm mt-2">{rec.guidance}</p>
                            <p className="text-xs text-muted-foreground mt-2">
                                <span className="font-medium">Why: </span>{rec.rationale}
                            </p>
                        </div>
                    ))}
                </CardContent>
            </Card>

            {/* Daily summary */}
            <Card>
                <CardHeader>
                    <CardTitle className="flex items-center">
                        <BarChart3 className="w-5 h-5 mr-2 text-primary" />
                        Daily summary
                    </CardTitle>
                </CardHeader>
                <CardContent>
                    <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                        {summaryRows.map((row) => (
                            <div key={row.label} className="rounded-lg bg-muted p-3">
                                <p className="text-xs text-muted-foreground">{row.label}</p>
                                <p className="text-lg font-semibold">{row.value}</p>
                            </div>
                        ))}
                    </div>
                </CardContent>
            </Card>

            {/* Disclaimer */}
            <Alert>
                <Info className="w-4 h-4" />
                <AlertDescription className="text-sm text-muted-foreground">
                    {result.disclaimer}
                </AlertDescription>
            </Alert>
        </div>
    );
};

export default ManagerResults;
