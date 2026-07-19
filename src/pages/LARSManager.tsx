import { useState, useEffect, useMemo } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import {
    CalendarDays, TrendingUp, TrendingDown, Minus, AlertCircle, CheckCircle, Activity, ClipboardList,
} from "lucide-react";
import { supabase } from "@/integrations/supabase/client";
import Navbar from "@/components/Navbar";
import LARSSymptomTracker from "@/components/LARSSymptomTracker";
import LARSScoreCalculator from "@/components/LARSScoreCalculator";
import MicrobiomeAnalysis from "@/components/MicrobiomeAnalysis";
import DietaryRecommendations from "@/components/DietaryRecommendations";
import ManagerVoiceLog from "@/components/manager/ManagerVoiceLog";
import ManagerQuickEntry from "@/components/manager/ManagerQuickEntry";
import { getLarsScores, getManagerDays, getManagerLogs } from "@/lib/larsStore";

interface User {
    id: string;
    email?: string;
}

const categoryColor = (category: string) => {
    if (category === 'No LARS') return 'bg-green-500';
    if (category === 'Minor LARS') return 'bg-yellow-500';
    return 'bg-red-500';
};

const LARSManager = () => {
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);
    const [profile, setProfile] = useState<any>(null);
    // Bumped whenever data is saved so the dashboard re-reads the local record.
    const [dataVersion, setDataVersion] = useState(0);

    useEffect(() => {
        supabase.auth.getSession().then(({ data: { session } }) => {
            setUser(session?.user || null);
            if (session?.user) loadProfile(session.user.id);
            setLoading(false);
        });
        const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
            setUser(session?.user || null);
            if (session?.user) loadProfile(session.user.id);
        });
        return () => subscription.unsubscribe();
    }, []);

    const loadProfile = async (userId: string) => {
        try {
            const { data, error } = await supabase
                .from('user_profiles').select('*').eq('user_id', userId).single();
            if (error && error.code !== 'PGRST116') { console.error('Error loading profile:', error); return; }
            setProfile(data);
        } catch (error) {
            console.error('Error loading profile:', error);
        }
    };

    // --- Real dashboard data from the patient's local record ------------------ //
    const dash = useMemo(() => {
        const scores = getLarsScores();          // newest first
        const days = getManagerDays();            // newest first
        const logs = getManagerLogs();
        const latest = scores[0]?.result ?? null;
        const previous = scores[1]?.result ?? null;
        const trend = latest && previous ? latest.total - previous.total : null; // negative = improving
        return { scores, days, logs, latest, previous, trend, latestDay: days[0]?.response ?? null };
    }, [dataVersion]);

    const bump = () => setDataVersion((v) => v + 1);

    if (loading) {
        return (
            <div className="min-h-screen bg-background flex items-center justify-center">
                <div className="text-center">
                    <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary mx-auto"></div>
                    <p className="mt-4 text-lg text-muted-foreground">Loading LARS Manager...</p>
                </div>
            </div>
        );
    }

    if (!user) {
        return (
            <div className="min-h-screen bg-background">
                <Navbar />
                <div className="container mx-auto px-4 py-8">
                    <Card className="max-w-md mx-auto mt-20">
                        <CardHeader className="text-center">
                            <CardTitle>Authentication Required</CardTitle>
                            <CardDescription>Please sign in to access your LARS management dashboard</CardDescription>
                        </CardHeader>
                        <CardContent className="text-center">
                            <Button onClick={() => (window.location.href = '/auth')}>Sign In</Button>
                        </CardContent>
                    </Card>
                </div>
            </div>
        );
    }

    if (profile && !profile.intake_completed) {
        return (
            <div className="min-h-screen bg-background">
                <Navbar />
                <div className="container mx-auto px-4 py-8">
                    <Card className="max-w-md mx-auto mt-20">
                        <CardHeader className="text-center">
                            <CardTitle>Complete Your Medical Intake</CardTitle>
                            <CardDescription>Help us provide personalized recommendations by completing your medical intake assessment</CardDescription>
                        </CardHeader>
                        <CardContent className="text-center">
                            <Button onClick={() => (window.location.href = '/intake')}>Start Intake Assessment</Button>
                        </CardContent>
                    </Card>
                </div>
            </div>
        );
    }

    const TrendIcon = dash.trend === null ? Minus : dash.trend < 0 ? TrendingDown : dash.trend > 0 ? TrendingUp : Minus;
    const trendColor = dash.trend === null ? 'text-muted-foreground' : dash.trend < 0 ? 'text-green-600' : dash.trend > 0 ? 'text-red-600' : 'text-muted-foreground';

    return (
        <div className="min-h-screen bg-background">
            <Navbar />
            <div className="container mx-auto px-4 py-8 pt-28">
                <div className="max-w-7xl mx-auto">
                    <div className="text-center mb-8">
                        <h1 className="text-4xl font-bold text-foreground mb-4">LARS Manager</h1>
                        <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
                            Log your day, get educational, self-management guidance, and track your validated LARS
                            score over time. Guidance is not medical advice.
                        </p>
                    </div>

                    <Tabs defaultValue="daily-log" className="w-full">
                        <TabsList className="flex flex-wrap h-auto mb-8">
                            <TabsTrigger value="daily-log">Daily Log & Guidance</TabsTrigger>
                            <TabsTrigger value="dashboard">Dashboard</TabsTrigger>
                            <TabsTrigger value="symptoms">Symptom Tracking</TabsTrigger>
                            <TabsTrigger value="score">LARS Score</TabsTrigger>
                            <TabsTrigger value="microbiome">Microbiome</TabsTrigger>
                            <TabsTrigger value="diet">Diet & Nutrition</TabsTrigger>
                            <TabsTrigger value="analytics">Trends</TabsTrigger>
                        </TabsList>

                        {/* ---- Daily Log & Guidance ---- */}
                        <TabsContent value="daily-log">
                            <div className="space-y-8">
                                <ManagerVoiceLog onSaved={bump} />
                                <div>
                                    <h3 className="text-lg font-semibold mb-3 flex items-center">
                                        <ClipboardList className="w-5 h-5 mr-2 text-primary" />
                                        Or log with the quick-entry form
                                    </h3>
                                    <ManagerQuickEntry onChange={bump} />
                                </div>
                            </div>
                        </TabsContent>

                        {/* ---- Dashboard (real data / honest empty states) ---- */}
                        <TabsContent value="dashboard">
                            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                                {/* Latest LARS score */}
                                <Card>
                                    <CardHeader>
                                        <CardTitle className="flex items-center">
                                            <Activity className="w-5 h-5 mr-2 text-primary" />
                                            Latest LARS Score
                                        </CardTitle>
                                    </CardHeader>
                                    <CardContent>
                                        {dash.latest ? (
                                            <div className="space-y-3">
                                                <div className="flex justify-between text-sm mb-1">
                                                    <span>Validated score</span>
                                                    <span>{dash.latest.total}/{dash.latest.max_total}</span>
                                                </div>
                                                <Progress value={(dash.latest.total / dash.latest.max_total) * 100} className="h-2" />
                                                <Badge className={`${categoryColor(dash.latest.category)} text-white`}>{dash.latest.category}</Badge>
                                                {dash.trend !== null && (
                                                    <p className={`text-sm flex items-center ${trendColor}`}>
                                                        <TrendIcon className="w-4 h-4 mr-1" />
                                                        {dash.trend === 0 ? 'No change' : `${dash.trend < 0 ? 'Down' : 'Up'} ${Math.abs(dash.trend)} pts`} vs previous entry
                                                    </p>
                                                )}
                                            </div>
                                        ) : (
                                            <EmptyHint text="No LARS score yet. Use the LARS Score or Symptom Tracking tab to record one." />
                                        )}
                                    </CardContent>
                                </Card>

                                {/* Latest daily summary from Manager */}
                                <Card>
                                    <CardHeader>
                                        <CardTitle className="flex items-center">
                                            <CheckCircle className="w-5 h-5 mr-2 text-primary" />
                                            Latest Daily Summary
                                        </CardTitle>
                                    </CardHeader>
                                    <CardContent>
                                        {dash.latestDay ? (
                                            <div className="space-y-2 text-sm">
                                                <Row label="Fluids (24 h)" value={`${dash.latestDay.daily_summary.fluid_ml_24h} ml`} />
                                                <Row label="Bowel movements" value={`${dash.latestDay.daily_summary.bowel_movements_24h}`} />
                                                <Row label="Loose / watery" value={`${dash.latestDay.daily_summary.loose_or_watery_24h}`} />
                                                <Row label="Urgency episodes" value={`${dash.latestDay.daily_summary.urgency_episodes_24h}`} />
                                                {dash.latestDay.when_to_reach_out.length > 0 && (
                                                    <Badge className="bg-red-600 text-white mt-2">
                                                        {dash.latestDay.when_to_reach_out.length} red flag(s) — see Daily Log
                                                    </Badge>
                                                )}
                                            </div>
                                        ) : (
                                            <EmptyHint text="No guidance yet. Log your day in the Daily Log tab to see a summary." />
                                        )}
                                    </CardContent>
                                </Card>

                                {/* Activity counts */}
                                <Card>
                                    <CardHeader>
                                        <CardTitle className="flex items-center">
                                            <ClipboardList className="w-5 h-5 mr-2 text-primary" />
                                            Your Record
                                        </CardTitle>
                                    </CardHeader>
                                    <CardContent>
                                        {dash.scores.length === 0 && dash.logs.length === 0 ? (
                                            <EmptyHint text="Start logging to see your trends here." />
                                        ) : (
                                            <div className="space-y-2 text-sm">
                                                <Row label="LARS scores recorded" value={`${dash.scores.length}`} />
                                                <Row label="Log entries" value={`${dash.logs.length}`} />
                                                <Row label="Guidance sessions" value={`${dash.days.length}`} />
                                            </div>
                                        )}
                                    </CardContent>
                                </Card>
                            </div>
                        </TabsContent>

                        <TabsContent value="symptoms"><LARSSymptomTracker onSaved={bump} /></TabsContent>
                        <TabsContent value="score"><LARSScoreCalculator onSaved={bump} /></TabsContent>
                        <TabsContent value="microbiome"><MicrobiomeAnalysis /></TabsContent>
                        <TabsContent value="diet"><DietaryRecommendations /></TabsContent>

                        {/* ---- Trends (real score history / empty state) ---- */}
                        <TabsContent value="analytics">
                            <Card>
                                <CardHeader>
                                    <CardTitle className="flex items-center">
                                        <TrendingUp className="w-5 h-5 mr-2 text-primary" />
                                        LARS Score History
                                    </CardTitle>
                                    <CardDescription>Your validated LARS scores over time (lower is better).</CardDescription>
                                </CardHeader>
                                <CardContent>
                                    {dash.scores.length === 0 ? (
                                        <EmptyHint text="No scores recorded yet. Record LARS scores to see your trend." />
                                    ) : (
                                        <div className="space-y-4">
                                            {/* Simple bar chart from real scores (oldest → newest) */}
                                            <div className="flex items-end gap-2 h-40 border-b border-border pb-2">
                                                {[...dash.scores].reverse().slice(-20).map((s) => (
                                                    <div key={s.id} className="flex-1 flex flex-col items-center justify-end group" title={`${s.date}: ${s.result.total}/42 (${s.result.category})`}>
                                                        <div
                                                            className={`w-full rounded-t ${categoryColor(s.result.category)}`}
                                                            style={{ height: `${(s.result.total / s.result.max_total) * 100}%` }}
                                                        />
                                                    </div>
                                                ))}
                                            </div>
                                            <div className="space-y-2">
                                                {dash.scores.slice(0, 8).map((s) => (
                                                    <div key={s.id} className="flex items-center justify-between p-2 border border-border rounded-lg">
                                                        <span className="text-sm">{s.date}</span>
                                                        <div className="flex items-center gap-2">
                                                            <Badge className={`${categoryColor(s.result.category)} text-white`}>{s.result.category}</Badge>
                                                            <Badge variant="outline">{s.result.total}/{s.result.max_total}</Badge>
                                                        </div>
                                                    </div>
                                                ))}
                                            </div>
                                        </div>
                                    )}
                                </CardContent>
                            </Card>
                        </TabsContent>
                    </Tabs>
                </div>
            </div>
        </div>
    );
};

const Row = ({ label, value }: { label: string; value: string }) => (
    <div className="flex justify-between">
        <span className="text-muted-foreground">{label}</span>
        <span className="font-medium">{value}</span>
    </div>
);

const EmptyHint = ({ text }: { text: string }) => (
    <div className="flex items-center gap-2 text-sm text-muted-foreground py-4">
        <AlertCircle className="w-4 h-4 flex-shrink-0" />
        <span>{text}</span>
    </div>
);

export default LARSManager;
