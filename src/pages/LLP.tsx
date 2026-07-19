import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import {
    Brain,
    Target,
    TrendingUp,
    AlertTriangle,
    CheckCircle,
    Info,
    Calculator,
    BarChart3,
    ArrowLeft,
    Shield
} from 'lucide-react';
import RoleGuard from '@/components/RoleGuard';
import ThemeToggle from '@/components/ThemeToggle';
import { predictLLP, LLPResponse, ApiError } from '@/lib/api';

interface RiskFactors {
    age: number;
    gender: string;
    bmi: number;
    anastomosisHeight: number;
    neoadjuvantTherapy: boolean;
    totalMesorectalExcision: boolean;
    defunctioningStoma: boolean;
    diabetes: boolean;
    smoking: boolean;
}

type PredictionResponse = LLPResponse;

const LLP = () => {
    const [riskFactors, setRiskFactors] = useState<RiskFactors>({
        age: 65,
        gender: 'male',
        bmi: 25,
        anastomosisHeight: 5,
        neoadjuvantTherapy: false,
        totalMesorectalExcision: false,
        defunctioningStoma: false,
        diabetes: false,
        smoking: false
    });

    const [prediction, setPrediction] = useState<PredictionResponse | null>(null);
    const [isCalculating, setIsCalculating] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const navigate = useNavigate();

    const calculateRisk = async () => {
        setIsCalculating(true);
        setError(null);
        setPrediction(null);

        try {
            // Map the form to the backend schema. Only fields the LLP v0 model
            // consumes are sent; unsupported UI fields are intentionally omitted.
            const data = await predictLLP({
                anastomosis_height_cm: riskFactors.anastomosisHeight,
                neoadjuvant_radiotherapy: riskFactors.neoadjuvantTherapy,
                total_mesorectal_excision: riskFactors.totalMesorectalExcision,
                defunctioning_stoma: riskFactors.defunctioningStoma,
                age: riskFactors.age,
                sex: riskFactors.gender,
                bmi: riskFactors.bmi,
                smoker: riskFactors.smoking,
                diabetes: riskFactors.diabetes,
            });
            setPrediction(data);
        } catch (e) {
            setError(e instanceof ApiError ? e.message : e instanceof Error ? e.message : String(e));
        } finally {
            setIsCalculating(false);
        }
    };

    const getBandColor = (band: string) => {
        switch (band) {
            case 'Lower': return 'text-green-600 bg-green-100';
            case 'Intermediate': return 'text-yellow-600 bg-yellow-100';
            case 'Higher': return 'text-red-600 bg-red-100';
            default: return 'text-muted-foreground bg-muted';
        }
    };

    const getEffectColor = (effect: string) => {
        if (effect === 'increases risk') return 'text-red-600 border-red-200';
        if (effect === 'decreases risk') return 'text-green-600 border-green-200';
        return 'text-muted-foreground border-border';
    };

    return (
        <RoleGuard allowedRoles={['survivor', 'caregiver', 'clinician']}>
            <div className="min-h-screen bg-background">
                {/* Header */}
                <div className="bg-card border-b border-border">
                    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                        <div className="flex items-center justify-between h-16">
                            <div className="flex items-center gap-4">
                                <Button
                                    variant="ghost"
                                    size="sm"
                                    onClick={() => navigate('/')}
                                    className="flex items-center gap-2"
                                >
                                    <ArrowLeft className="w-4 h-4" />
                                    Back to Home
                                </Button>
                                <div className="h-6 w-px bg-border" />
                                <div className="flex items-center gap-2">
                                    <Shield className="w-5 h-5 text-primary" />
                                    <h1 className="text-xl font-semibold text-primary">LARS Likelihood Predictor (LLP)</h1>
                                </div>
                            </div>
                            <ThemeToggle />
                        </div>
                    </div>
                </div>

                <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
                    {/* Header */}
                    <div className="text-center mb-16">
                        <h2 className="text-4xl md:text-5xl font-bold text-primary mb-6">
                            LARS Likelihood Predictor (LLP)
                        </h2>
                        <p className="text-xl text-muted-foreground max-w-3xl mx-auto">
                            A transparent, literature-informed estimate of the probability of major LARS before
                            surgery — built to support counselling and shared decision-making. This is an illustrative
                            v0 model, not a validated clinical tool.
                        </p>
                    </div>

                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                        {/* Input Form */}
                        <div className="space-y-6">
                            <Card>
                                <CardHeader>
                                    <CardTitle className="flex items-center">
                                        <Calculator className="w-5 h-5 mr-2 text-primary" />
                                        Risk Assessment
                                    </CardTitle>
                                    <CardDescription>
                                        Enter patient information to calculate LARS likelihood
                                    </CardDescription>
                                </CardHeader>
                                <CardContent className="space-y-6">
                                    {/* Demographics */}
                                    <div className="space-y-4">
                                        <h4 className="font-semibold text-lg">Demographics</h4>
                                        <div className="grid grid-cols-2 gap-4">
                                            <div>
                                                <Label htmlFor="age">Age</Label>
                                                <Input
                                                    id="age"
                                                    type="number"
                                                    value={riskFactors.age}
                                                    onChange={(e) => setRiskFactors(prev => ({ ...prev, age: parseInt(e.target.value) || 0 }))}
                                                    min="18"
                                                    max="100"
                                                />
                                            </div>
                                            <div>
                                                <Label htmlFor="gender">Gender</Label>
                                                <Select value={riskFactors.gender} onValueChange={(value) => setRiskFactors(prev => ({ ...prev, gender: value }))}>
                                                    <SelectTrigger>
                                                        <SelectValue />
                                                    </SelectTrigger>
                                                    <SelectContent>
                                                        <SelectItem value="male">Male</SelectItem>
                                                        <SelectItem value="female">Female</SelectItem>
                                                    </SelectContent>
                                                </Select>
                                            </div>
                                        </div>
                                        <div>
                                            <Label htmlFor="bmi">BMI</Label>
                                            <Input
                                                id="bmi"
                                                type="number"
                                                value={riskFactors.bmi}
                                                onChange={(e) => setRiskFactors(prev => ({ ...prev, bmi: parseFloat(e.target.value) || 0 }))}
                                                min="15"
                                                max="50"
                                                step="0.1"
                                            />
                                        </div>
                                    </div>

                                    {/* Surgical / Tumor Information */}
                                    <div className="space-y-4">
                                        <h4 className="font-semibold text-lg">Surgical Information</h4>
                                        <div>
                                            <Label htmlFor="anastomosisHeight">Anastomosis Height (cm above anal verge)</Label>
                                            <Input
                                                id="anastomosisHeight"
                                                type="number"
                                                value={riskFactors.anastomosisHeight}
                                                onChange={(e) => setRiskFactors(prev => ({ ...prev, anastomosisHeight: parseFloat(e.target.value) || 0 }))}
                                                min="0"
                                                max="25"
                                                step="0.5"
                                            />
                                        </div>
                                    </div>

                                    {/* Treatment History */}
                                    <div className="space-y-4">
                                        <h4 className="font-semibold text-lg">Treatment History</h4>
                                        <div className="space-y-3">
                                            <div className="flex items-center space-x-2">
                                                <input
                                                    type="checkbox"
                                                    id="neoadjuvant"
                                                    checked={riskFactors.neoadjuvantTherapy}
                                                    onChange={(e) => setRiskFactors(prev => ({ ...prev, neoadjuvantTherapy: e.target.checked }))}
                                                    className="rounded"
                                                />
                                                <Label htmlFor="neoadjuvant">Neoadjuvant radiotherapy</Label>
                                            </div>
                                            <div className="flex items-center space-x-2">
                                                <input
                                                    type="checkbox"
                                                    id="tme"
                                                    checked={riskFactors.totalMesorectalExcision}
                                                    onChange={(e) => setRiskFactors(prev => ({ ...prev, totalMesorectalExcision: e.target.checked }))}
                                                    className="rounded"
                                                />
                                                <Label htmlFor="tme">Total mesorectal excision (TME)</Label>
                                            </div>
                                            <div className="flex items-center space-x-2">
                                                <input
                                                    type="checkbox"
                                                    id="defunctioningStoma"
                                                    checked={riskFactors.defunctioningStoma}
                                                    onChange={(e) => setRiskFactors(prev => ({ ...prev, defunctioningStoma: e.target.checked }))}
                                                    className="rounded"
                                                />
                                                <Label htmlFor="defunctioningStoma">Defunctioning (diverting) stoma</Label>
                                            </div>
                                        </div>
                                    </div>

                                    {/* Medical History */}
                                    <div className="space-y-4">
                                        <h4 className="font-semibold text-lg">Medical History</h4>
                                        <div className="space-y-3">
                                            <div className="flex items-center space-x-2">
                                                <input
                                                    type="checkbox"
                                                    id="diabetes"
                                                    checked={riskFactors.diabetes}
                                                    onChange={(e) => setRiskFactors(prev => ({ ...prev, diabetes: e.target.checked }))}
                                                    className="rounded"
                                                />
                                                <Label htmlFor="diabetes">Diabetes</Label>
                                            </div>
                                            <div className="flex items-center space-x-2">
                                                <input
                                                    type="checkbox"
                                                    id="smoking"
                                                    checked={riskFactors.smoking}
                                                    onChange={(e) => setRiskFactors(prev => ({ ...prev, smoking: e.target.checked }))}
                                                    className="rounded"
                                                />
                                                <Label htmlFor="smoking">Current smoker</Label>
                                            </div>
                                        </div>
                                    </div>

                                    <Button
                                        onClick={calculateRisk}
                                        disabled={isCalculating}
                                        className="w-full bg-primary hover:bg-primary/90"
                                    >
                                        {isCalculating ? (
                                            <div className="flex items-center">
                                                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin mr-2" />
                                                Calculating Risk...
                                            </div>
                                        ) : (
                                            <div className="flex items-center">
                                                <Brain className="w-4 h-4 mr-2" />
                                                Calculate LARS Risk
                                            </div>
                                        )}
                                    </Button>
                                </CardContent>
                            </Card>
                        </div>

                        {/* Results */}
                        <div className="space-y-6">
                            {/* v0 status banner — always visible so results are never mistaken for a validated tool */}
                            <Alert className="border-amber-300 bg-amber-50">
                                <AlertTriangle className="w-4 h-4 text-amber-600" />
                                <AlertDescription className="text-amber-900">
                                    <strong>LLP v0 — illustrative, not validated.</strong> Estimates come from
                                    literature-informed priors that have <strong>not</strong> been trained or
                                    calibrated on real patient outcomes. <strong>Not for clinical decisions.</strong>
                                </AlertDescription>
                            </Alert>

                            {error ? (
                                <Card className="border-red-300">
                                    <CardContent className="p-8 text-center">
                                        <AlertTriangle className="w-16 h-16 text-red-500 mx-auto mb-4" />
                                        <h3 className="text-lg font-semibold mb-2 text-red-700">Prediction unavailable</h3>
                                        <p className="text-muted-foreground break-words">{error}</p>
                                        <p className="text-xs text-muted-foreground mt-4">
                                            No result is shown because the LLP engine could not be reached — nothing here is fabricated.
                                        </p>
                                    </CardContent>
                                </Card>
                            ) : prediction ? (
                                <>
                                    {/* Probability + risk band */}
                                    <Card>
                                        <CardHeader>
                                            <CardTitle className="flex items-center">
                                                <Target className="w-5 h-5 mr-2 text-primary" />
                                                Probability of Major LARS
                                            </CardTitle>
                                            <CardDescription>
                                                Estimated pre-operative probability of major LARS (LARS score ≥ 30)
                                            </CardDescription>
                                        </CardHeader>
                                        <CardContent className="space-y-4">
                                            <div className="text-center">
                                                <div className="text-5xl font-bold text-primary mb-2">
                                                    {Math.round(prediction.clinician_view.probability_major_lars * 100)}%
                                                </div>
                                                <Badge className={`text-lg px-4 py-2 ${getBandColor(prediction.clinician_view.risk_band)}`}>
                                                    {prediction.clinician_view.risk_band} risk band
                                                </Badge>
                                                <div className="mt-4">
                                                    <Progress value={prediction.clinician_view.probability_major_lars * 100} className="h-3" />
                                                </div>
                                                <p className="text-sm text-muted-foreground mt-4">
                                                    {prediction.clinician_view.interpretation}
                                                </p>
                                            </div>
                                            {/* Confidence — shown prominently, not buried */}
                                            <Alert>
                                                <Info className="w-4 h-4" />
                                                <AlertDescription>
                                                    <strong>Confidence:</strong> {prediction.clinician_view.confidence}
                                                </AlertDescription>
                                            </Alert>
                                            <p className="text-xs text-muted-foreground text-right">
                                                Model version: {prediction.model_version}
                                            </p>
                                        </CardContent>
                                    </Card>

                                    {/* Top contributing factors */}
                                    <Card>
                                        <CardHeader>
                                            <CardTitle className="flex items-center">
                                                <BarChart3 className="w-5 h-5 mr-2 text-primary" />
                                                Top Contributing Factors
                                            </CardTitle>
                                        </CardHeader>
                                        <CardContent>
                                            {prediction.clinician_view.top_contributing_factors.length > 0 ? (
                                                <div className="space-y-3">
                                                    {prediction.clinician_view.top_contributing_factors.map((factor, index) => (
                                                        <div key={index} className="flex items-center justify-between p-3 bg-muted rounded-lg">
                                                            <div>
                                                                <p className="font-medium">{factor.factor}</p>
                                                                <p className="text-sm text-muted-foreground">{factor.detail}</p>
                                                            </div>
                                                            <Badge variant="outline" className={getEffectColor(factor.effect)}>
                                                                {factor.effect}
                                                            </Badge>
                                                        </div>
                                                    ))}
                                                </div>
                                            ) : (
                                                <p className="text-sm text-muted-foreground">
                                                    No individual factor had a meaningful effect for this profile.
                                                </p>
                                            )}
                                        </CardContent>
                                    </Card>

                                    {/* Patient plain-language view */}
                                    <Card>
                                        <CardHeader>
                                            <CardTitle className="flex items-center">
                                                <CheckCircle className="w-5 h-5 mr-2 text-primary" />
                                                What This Means (Plain Language)
                                            </CardTitle>
                                        </CardHeader>
                                        <CardContent className="space-y-3">
                                            <p className="text-sm">{prediction.patient_view.plain_language}</p>
                                            <p className="text-sm text-muted-foreground">{prediction.patient_view.what_it_means}</p>
                                        </CardContent>
                                    </Card>

                                    {/* Disclaimer from the engine */}
                                    <Alert className="border-amber-300 bg-amber-50">
                                        <AlertTriangle className="w-4 h-4 text-amber-600" />
                                        <AlertDescription className="text-amber-900">
                                            <strong>Disclaimer:</strong> {prediction.disclaimer}
                                        </AlertDescription>
                                    </Alert>
                                </>
                            ) : (
                                <Card>
                                    <CardContent className="p-8 text-center">
                                        <Brain className="w-16 h-16 text-muted-foreground mx-auto mb-4" />
                                        <h3 className="text-lg font-semibold mb-2">Ready to Estimate Likelihood</h3>
                                        <p className="text-muted-foreground">
                                            Fill in the patient information and click "Calculate LARS Risk" to query the LLP v0 engine.
                                        </p>
                                    </CardContent>
                                </Card>
                            )}
                        </div>
                    </div>

                    {/* Educational Modules Section */}
                    <div className="mt-16">
                        <h3 className="text-2xl font-bold text-center text-primary mb-8">Educational Learning Modules</h3>
                        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                            <Card className="p-6">
                                <div className="text-center mb-4">
                                    <div className="bg-primary/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                                        <span className="text-2xl">📚</span>
                                    </div>
                                    <h4 className="font-semibold text-primary mb-2">Understanding LARS</h4>
                                </div>
                                <p className="text-sm text-muted-foreground mb-4">
                                    Comprehensive guide to Low Anterior Resection Syndrome, its causes, symptoms, and impact on daily life.
                                </p>
                                <Button variant="outline" className="w-full">
                                    Start Learning
                                </Button>
                            </Card>

                            <Card className="p-6">
                                <div className="text-center mb-4">
                                    <div className="bg-primary/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                                        <span className="text-2xl">🔬</span>
                                    </div>
                                    <h4 className="font-semibold text-primary mb-2">Risk Factors & Prevention</h4>
                                </div>
                                <p className="text-sm text-muted-foreground mb-4">
                                    Learn about modifiable and non-modifiable risk factors, and strategies for risk reduction.
                                </p>
                                <Button variant="outline" className="w-full">
                                    Start Learning
                                </Button>
                            </Card>

                            <Card className="p-6">
                                <div className="text-center mb-4">
                                    <div className="bg-accent/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                                        <span className="text-2xl">🏥</span>
                                    </div>
                                    <h4 className="font-semibold text-primary mb-2">Treatment Options</h4>
                                </div>
                                <p className="text-sm text-muted-foreground mb-4">
                                    Explore surgical techniques, medical treatments, and rehabilitation approaches for LARS management.
                                </p>
                                <Button variant="outline" className="w-full">
                                    Start Learning
                                </Button>
                            </Card>

                            <Card className="p-6">
                                <div className="text-center mb-4">
                                    <div className="bg-primary/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                                        <span className="text-2xl">🍎</span>
                                    </div>
                                    <h4 className="font-semibold text-primary mb-2">Diet & Nutrition</h4>
                                </div>
                                <p className="text-sm text-muted-foreground mb-4">
                                    Dietary strategies, nutritional guidelines, and microbiome health for LARS patients.
                                </p>
                                <Button variant="outline" className="w-full">
                                    Start Learning
                                </Button>
                            </Card>

                            <Card className="p-6">
                                <div className="text-center mb-4">
                                    <div className="bg-accent/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                                        <span className="text-2xl">💪</span>
                                    </div>
                                    <h4 className="font-semibold text-primary mb-2">Quality of Life</h4>
                                </div>
                                <p className="text-sm text-muted-foreground mb-4">
                                    Psychological support, coping strategies, and improving overall quality of life with LARS.
                                </p>
                                <Button variant="outline" className="w-full">
                                    Start Learning
                                </Button>
                            </Card>

                            <Card className="p-6">
                                <div className="text-center mb-4">
                                    <div className="bg-accent/10 rounded-full w-16 h-16 flex items-center justify-center mx-auto mb-4">
                                        <span className="text-2xl">📊</span>
                                    </div>
                                    <h4 className="font-semibold text-primary mb-2">Research & Evidence</h4>
                                </div>
                                <p className="text-sm text-muted-foreground mb-4">
                                    Latest research findings, clinical studies, and evidence-based practices in LARS management.
                                </p>
                                <Button variant="outline" className="w-full">
                                    Start Learning
                                </Button>
                            </Card>
                        </div>
                    </div>

                    {/* Learning Progress Section */}
                    <div className="mt-16">
                        <Card className="p-8">
                            <div className="text-center mb-8">
                                <h3 className="text-2xl font-bold text-primary mb-4">Your Learning Journey</h3>
                                <p className="text-muted-foreground">
                                    Track your progress through our comprehensive LARS education modules
                                </p>
                            </div>
                            
                            <div className="grid md:grid-cols-3 gap-6">
                                <div className="text-center">
                                    <div className="text-3xl font-bold text-primary mb-2">0/6</div>
                                    <p className="text-sm text-muted-foreground">Modules Completed</p>
                                </div>
                                <div className="text-center">
                                    <div className="text-3xl font-bold text-primary mb-2">0%</div>
                                    <p className="text-sm text-muted-foreground">Overall Progress</p>
                                </div>
                                <div className="text-center">
                                    <div className="text-3xl font-bold text-primary mb-2">0</div>
                                    <p className="text-sm text-muted-foreground">Certificates Earned</p>
                                </div>
                            </div>
                        </Card>
                    </div>

                    {/* Information Alert */}
                    <Alert className="mt-8 border-amber-300 bg-amber-50">
                        <AlertTriangle className="w-4 h-4 text-amber-600" />
                        <AlertDescription className="text-amber-900">
                            <strong>LLP v0 is illustrative, not a validated clinical tool.</strong> Its estimates
                            are based on literature-informed priors that have not been trained or calibrated on real
                            patient outcomes, and must not be used for clinical decisions. Always consult qualified
                            healthcare professionals for medical decisions.
                        </AlertDescription>
                    </Alert>
                </div>
            </div>
        </RoleGuard>
    );
};

export default LLP;
