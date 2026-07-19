import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Microscope, Info, FlaskConical } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";

/**
 * Microbiome analysis.
 *
 * DeLARSify does not currently ingest a patient's 16S rRNA microbiome sample, so
 * there is NO personal microbiome data to display. Showing invented per-patient
 * percentages/scores would be fabricated clinical data, so instead this presents
 * the research-based reference associations as clearly-labelled educational
 * material, plus an honest empty state for the patient's own (not-yet-connected)
 * results.
 *
 * Reference associations are drawn from 16S rRNA microbiome research on LARS
 * (Scientific Reports, 2023). Ranges are general reference values, not this
 * patient's measurements.
 */
const referenceMarkers = [
    { name: "Butyricicoccus", category: "Beneficial", referenceRange: "5–15%", note: "Butyrate producer; lower levels associate with higher LARS scores in research cohorts." },
    { name: "Lactobacillus", category: "Probiotic", referenceRange: "2–8%", note: "Associates negatively with frequency-dominant LARS patterns." },
    { name: "Bifidobacterium", category: "Probiotic", referenceRange: "3–10%", note: "Supports intestinal barrier function; reduced in some LARS patterns." },
    { name: "Subdoligranulum", category: "Beneficial", referenceRange: "1–5%", note: "Short-chain fatty-acid producer." },
    { name: "Flavonifractor", category: "Potentially harmful", referenceRange: "0–2%", note: "Associated with inflammation in research cohorts." },
];

const referenceDiversity = [
    { name: "Shannon Index", referenceRange: "3.5–4.5", note: "Species diversity." },
    { name: "Chao1 Richness", referenceRange: "200–400", note: "Number of distinct species." },
    { name: "Simpson Index", referenceRange: "0.8–0.95", note: "Evenness of species distribution." },
];

const categoryColor = (category: string) => {
    if (category === "Beneficial") return "text-green-600 border-green-300";
    if (category === "Probiotic") return "text-blue-600 border-blue-300";
    return "text-amber-600 border-amber-300";
};

const MicrobiomeAnalysis = () => {
    return (
        <div className="space-y-6">
            <Alert className="border-amber-300 bg-amber-50 dark:bg-amber-950/40">
                <Microscope className="w-4 h-4 text-amber-600" />
                <AlertDescription className="text-amber-900 dark:text-amber-200">
                    <strong>No microbiome sample connected.</strong> DeLARSify isn't wired to a 16S rRNA
                    sequencing result for you yet, so there are no personal microbiome numbers to show. The
                    values below are <strong>general research reference ranges</strong>, not your measurements.
                </AlertDescription>
            </Alert>

            <Tabs defaultValue="your-results">
                <TabsList className="flex flex-wrap h-auto">
                    <TabsTrigger value="your-results">Your Results</TabsTrigger>
                    <TabsTrigger value="markers">Reference Markers</TabsTrigger>
                    <TabsTrigger value="diversity">Diversity Metrics</TabsTrigger>
                </TabsList>

                <TabsContent value="your-results">
                    <Card>
                        <CardContent className="p-10 text-center">
                            <FlaskConical className="w-14 h-14 text-muted-foreground mx-auto mb-4" />
                            <h3 className="text-lg font-semibold mb-2">No personal microbiome data yet</h3>
                            <p className="text-muted-foreground max-w-md mx-auto">
                                When a 16S rRNA microbiome sample is connected to your record, your markers and
                                diversity metrics will appear here compared against the reference ranges. Nothing is
                                estimated or filled in for you.
                            </p>
                        </CardContent>
                    </Card>
                </TabsContent>

                <TabsContent value="markers" className="space-y-3">
                    {referenceMarkers.map((m) => (
                        <Card key={m.name}>
                            <CardContent className="p-4 flex items-start justify-between gap-4">
                                <div>
                                    <div className="flex items-center gap-2">
                                        <p className="font-semibold">{m.name}</p>
                                        <Badge variant="outline" className={categoryColor(m.category)}>{m.category}</Badge>
                                    </div>
                                    <p className="text-sm text-muted-foreground mt-1">{m.note}</p>
                                </div>
                                <div className="text-right whitespace-nowrap">
                                    <p className="text-xs text-muted-foreground">Reference</p>
                                    <p className="font-medium">{m.referenceRange}</p>
                                </div>
                            </CardContent>
                        </Card>
                    ))}
                </TabsContent>

                <TabsContent value="diversity" className="space-y-3">
                    {referenceDiversity.map((d) => (
                        <Card key={d.name}>
                            <CardContent className="p-4 flex items-start justify-between gap-4">
                                <div>
                                    <p className="font-semibold">{d.name}</p>
                                    <p className="text-sm text-muted-foreground mt-1">{d.note}</p>
                                </div>
                                <div className="text-right whitespace-nowrap">
                                    <p className="text-xs text-muted-foreground">Reference</p>
                                    <p className="font-medium">{d.referenceRange}</p>
                                </div>
                            </CardContent>
                        </Card>
                    ))}
                </TabsContent>
            </Tabs>

            <Alert>
                <Info className="w-4 h-4" />
                <AlertDescription className="text-sm text-muted-foreground">
                    Reference associations from 16S rRNA microbiome research on LARS (Scientific Reports, 2023).
                    Educational only — not a diagnosis and not your personal result.
                </AlertDescription>
            </Alert>
        </div>
    );
};

export default MicrobiomeAnalysis;
