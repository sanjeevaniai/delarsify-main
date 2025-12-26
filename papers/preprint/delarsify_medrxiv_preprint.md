# DeLARSify: A Lived Experience-Informed AI Platform for Intelligent Triage and Self-Management of Low Anterior Resection Syndrome

---

## Authors

**[Author Name]**¹*, **[Clinical Collaborator]**², **[Technical Collaborator]**³

¹ DeLARSify Health Technologies, [Location]
² [Clinical Institution], Department of Colorectal Surgery
³ [Technical Institution], Department of Health Informatics

*Corresponding author: [email]

---

## Abstract

**Background:** Low Anterior Resection Syndrome (LARS) affects up to 90% of patients following rectal cancer surgery, causing significant quality-of-life impairment. Current care models rely heavily on episodic clinical encounters, leaving patients to navigate symptom flares without adequate support, often resulting in unnecessary emergency department visits or, conversely, delayed care for genuine complications.

**Objective:** We present DeLARSify, a novel AI-powered platform that combines retrieval-augmented generation (RAG) over medical literature with "Case Doctrines"—clinical decision patterns derived from lived patient experience—to provide intelligent symptom triage and patient education. The platform aims to reduce unnecessary healthcare escalation while maintaining safety through evidence-based red flag detection.

**Methods:** DeLARSify employs a multi-agent architecture comprising three specialized AI agents: (1) Medical Knowledge Agent for evidence retrieval, (2) Patient Context Agent for personalized memory, and (3) Recommendation Agent for tailored guidance. Case Doctrines are structured clinical patterns that encode the key insight often missed in standard protocols—for example, that hydration *quality* (electrolytes), not just quantity, drives symptom amplification during illness. The platform includes the LARS Manager for rule-based triage and the AMA (Ask Me Anything) Explainer for patient education.

**Results:** We describe the system architecture, present Case Doctrine 001 (Hydration Failure as LARS Symptom Amplifier) as a proof of concept, and outline the design philosophy: "Replace fear with physiology." The platform is designed for multi-jurisdictional deployment with compliance modules for HIPAA (USA), GDPR (EU), DPDP Act (India), and EU AI Act requirements.

**Conclusions:** DeLARSify represents a new paradigm in chronic condition self-management: founder-led, lived experience-informed AI that augments—rather than replaces—clinical care. We propose that this approach can reduce unnecessary healthcare utilization while improving patient confidence and outcomes. Clinical validation studies are planned.

**Keywords:** Low Anterior Resection Syndrome, LARS, Artificial Intelligence, Patient Self-Management, Clinical Decision Support, Lived Experience, RAG, Digital Health

---

## Introduction

### The Burden of LARS

Low Anterior Resection Syndrome (LARS) is a constellation of bowel dysfunction symptoms affecting patients who have undergone sphincter-preserving surgery for rectal cancer. Symptoms include fecal urgency, clustering (multiple bowel movements in quick succession), incontinence, and incomplete evacuation. Studies report LARS prevalence of 60-90% in post-operative populations, with 40-60% experiencing "major LARS" that significantly impacts quality of life [1,2].

Despite its prevalence, LARS remains poorly understood by many healthcare providers and inadequately addressed in routine follow-up care. Patients often report feeling abandoned after initial surgical recovery, left to navigate unpredictable symptoms without adequate support or understanding [3].

### The Current Care Gap

The existing care model for LARS patients has significant limitations:

1. **Episodic rather than continuous support:** Patients see specialists every few months, but symptom flares occur between appointments.

2. **One-size-fits-all guidance:** Standard advice ("eat more fiber," "stay hydrated") lacks personalization and often fails to address the physiological nuances of individual presentations.

3. **Binary escalation:** Patients face a choice between "ride it out" (risking delayed care for genuine complications) and "go to the ER" (often unnecessary and costly).

4. **Fear-based responses:** Without understanding *why* symptoms occur, patients experience anxiety that amplifies distress and may worsen physiological symptoms.

### A New Paradigm: Lived Experience-Informed AI

DeLARSify addresses these gaps through a fundamentally different approach: **founder-led development informed by lived experience**. Rather than building from theoretical models or retrospective data analysis, DeLARSify's core intelligence emerges from documented, real-time experience of LARS symptoms—reasoning through physiology, testing interventions, and observing outcomes.

This paper presents the DeLARSify platform architecture, introduces the concept of "Case Doctrines" as structured clinical knowledge derived from lived experience, and describes the intelligent triage system designed to reduce unnecessary healthcare escalation without increasing risk.

---

## System Architecture

### Overview

DeLARSify employs a modern AI architecture combining several complementary approaches:

1. **Retrieval-Augmented Generation (RAG):** Semantic search over a corpus of LARS research papers enables evidence-based responses grounded in medical literature.

2. **Multi-Agent System:** Three specialized AI agents collaborate through a Model Context Protocol (MCP) to provide comprehensive, personalized support.

3. **Case Doctrine Engine:** Structured clinical patterns encode lived experience insights that inform triage decisions.

4. **LARS Manager:** Rule-based triage system that screens for red flags and matches symptoms to known patterns.

5. **AMA Explainer:** Patient education layer that translates clinical knowledge into accessible understanding.

### The Multi-Agent Architecture

DeLARSify's agents operate in sequence, each contributing specialized capabilities:

**Medical Knowledge Agent**
- Retrieves relevant evidence from embedded research papers
- Uses ChromaDB vector store with sentence-transformer embeddings
- Returns source citations and evidence levels

**Patient Context Agent**
- Maintains persistent memory of patient history
- Tracks symptom patterns over time
- Enables personalized recommendations

**Recommendation Agent**
- Synthesizes knowledge and context
- Generates role-appropriate responses (survivor, caregiver, clinician)
- Provides actionable guidance with appropriate caveats

### Technology Stack

The platform is built entirely on open-source technologies to ensure accessibility and transparency:

- **LLM Inference:** Ollama (local deployment, no data leaves system)
- **Vector Database:** ChromaDB
- **Embeddings:** Sentence-Transformers (all-MiniLM-L6-v2)
- **Backend:** Python FastAPI with async/streaming support
- **Frontend:** React with TypeScript

---

## Case Doctrines: Encoding Lived Experience

### The Concept

A Case Doctrine is a structured representation of clinical knowledge derived from real patient experience. Unlike protocol-based guidelines that may miss edge cases or fail to capture the *why* behind symptoms, Case Doctrines document:

1. **The Trigger Event:** What precipitated the symptom cluster
2. **The Symptom Cluster:** What was experienced and in which domains
3. **Why It Looks Dangerous:** What makes this pattern concerning
4. **Why It's Not:** The missing insight that explains the true cause
5. **The Intervention:** What resolved the symptoms
6. **Escalation Thresholds:** When self-management should yield to professional care

### Case Doctrine 001: Hydration Failure as LARS Symptom Amplifier

We present the first formal Case Doctrine as a proof of concept:

**Trigger Event:**
Acute viral illness with markedly reduced oral intake (~48 hours), consuming only plain water (no electrolytes).

**Symptom Cluster:**
- Systemic: Severe diffuse body pain ("bone ache"), jaw/temple pain, extreme weakness
- GI: Severe nausea, gas accumulation, minimal stool output
- Psychological: High distress, perceived loss of control

**Why It Looks Dangerous:**
This cluster typically triggers "see a doctor / ER" advice due to:
- Severe pain + nausea pattern
- Concern for obstruction or ileus
- LARS history making all GI symptoms feel potentially surgical

**The Missing Insight:**
The key variable was **hydration quality, not quantity**. Plain water without sodium leads to poor intravascular retention. Combined with viral illness (increased insensible losses), this creates functional electrolyte depletion causing:
- Nervous system hypersensitization (diffuse pain)
- Gut motility suppression (nausea, gas trapping)
- LARS amplification (heightened perception of normal dehydration effects)

**Intervention:**
1. Acetaminophen for pain/inflammation (avoiding NSAIDs)
2. Oral rehydration solution (water + salt + minimal sugar)
3. Small, frequent sips (not forced intake)
4. Wait for gut "restart" sequence: gas passage → bowel movement

**Outcome:**
Within hours (2-6), symptoms resolved without escalation. The gut restart sequence confirmed functional slowdown, ruling out obstruction.

**Escalation Thresholds:**
Red flags requiring medical attention:
- Fever (>38.5°C)
- Absolute constipation (no gas or stool >24h)
- Abdominal rigidity
- Blood in stool or vomit
- No improvement after 6 hours of proper hydration

### Clinical Significance

This Case Doctrine demonstrates a pattern that standard protocols often miss. "If severe pain + nausea → see a doctor" is valid as a general rule, but adds no intelligence to help patients distinguish amplification from pathology.

DeLARSify's approach: **"First evaluate hydration quality, intake history, and symptom sequencing."**

This reduces false positives for escalation while maintaining safety through explicit escalation thresholds.

---

## LARS Manager: Intelligent Triage

### Design Philosophy

The LARS Manager implements the core principle: **Reduce unnecessary escalation without increasing risk.**

It accomplishes this through:

1. **Red Flag Screening:** Always performed first. Any detected red flag triggers immediate escalation recommendation, overriding all other logic.

2. **Pattern Matching:** Reported symptoms are matched against Case Doctrines to identify known patterns.

3. **Context Evaluation:** Patient context (intake, illness, hydration type) informs probability of amplification vs. pathology.

4. **Tiered Recommendations:**
   - Self-manage with protocol
   - Monitor with scheduled reassessment
   - Consult (non-urgent)
   - Urgent care
   - Emergency

5. **Scheduled Reassessment:** Built-in check-in points to catch situations that don't improve as expected.

### Triage Flow

```
Symptoms Reported
       │
       ▼
┌──────────────────┐
│ RED FLAG CHECK   │───▶ Red Flags Present → ESCALATE IMMEDIATELY
└──────────────────┘
       │ No Red Flags
       ▼
┌──────────────────┐
│ PATTERN MATCHING │───▶ Known Pattern Found → Apply Doctrine Protocol
└──────────────────┘
       │ No Pattern Match
       ▼
┌──────────────────┐
│ CONTEXT ANALYSIS │───▶ Assess Risk Level → Tiered Recommendation
└──────────────────┘
       │
       ▼
┌──────────────────┐
│ REASSESSMENT     │───▶ Schedule Follow-up → Monitor for Improvement
└──────────────────┘
```

### Safety Mechanisms

- **Red flags always override:** No amount of pattern matching can bypass a red flag
- **Conservative defaults:** Unknown patterns trigger monitoring, not dismissal
- **Explicit thresholds:** Clear criteria for when to escalate
- **Outcome tracking:** Learning from cases where escalation was/wasn't needed

---

## AMA Explainer: Replacing Fear with Physiology

### Educational Philosophy

The AMA (Ask Me Anything) Explainer serves a critical function: translating clinical knowledge into accessible understanding. Its core purposes:

1. **Build confidence:** Help patients trust their ability to assess situations
2. **Reduce panic:** Explain *why* symptoms occur physiologically
3. **Teach pattern recognition:** Enable patients to recognize recurrences
4. **Maintain appropriate caution:** Clear guidance on when to seek help

### Tone and Messaging

The AMA Explainer uses a carefully calibrated tone:

> "This looks intense, but here's why it may not be dangerous — and what to try first."

Key principles:
- Validate the patient's experience (symptoms are real, not imagined)
- Explain the physiology (understanding reduces fear)
- Provide actionable steps (knowledge enables action)
- Define clear escalation criteria (maintain safety)

### Example: Explaining Dehydration Amplification

**For Patients:**
> When you're fighting a virus and not eating much, your body loses more than just water — it loses essential salts (electrolytes). Plain water doesn't replace these. Without proper electrolytes, your nerves become hypersensitive (hence the body aches) and your gut slows down (hence the gas and nausea). This is especially noticeable for LARS patients because your gut is already more sensitive after surgery.

**For Clinicians:**
> Electrolyte imbalance affects nerve conduction velocity and threshold. Sodium depletion leads to nervous system hypersensitization. Combined with reduced intravascular volume, this creates a pro-inflammatory state that amplifies pain perception. Post-LAR physiology includes altered visceral afferent signaling, reduced rectal compliance, and heightened awareness of luminal contents, making normal dehydration effects feel pathological.

---

## Regulatory Compliance and Governance

### Multi-Jurisdictional Design

DeLARSify is designed for global deployment with built-in compliance modules:

**United States:** HIPAA compliance with full audit logging, PHI protection, and breach notification procedures

**European Union:** GDPR compliance (consent, deletion, portability) plus EU AI Act requirements for high-risk healthcare AI including transparency, human oversight, and technical documentation

**India:** DPDP Act 2023 compliance with Data Principal rights, consent management in Schedule languages, and Telemedicine Practice Guidelines 2020 alignment

**United Kingdom:** UK GDPR / DPA 2018 compliance

### AI Governance

The platform includes comprehensive AI governance features designed for integration with governance scoring platforms:

- **Model Cards:** Documentation of model capabilities, limitations, and intended use
- **Fairness Monitoring:** Bias detection across demographic groups
- **Audit Logging:** Immutable records with SHA-256 integrity hashes
- **Transparency:** Confidence scores, source citations, and reasoning

---

## Discussion

### Novelty and Contribution

DeLARSify introduces several novel concepts:

1. **Case Doctrines:** A structured methodology for encoding lived experience into actionable clinical patterns. Unlike protocols developed from retrospective analysis, Case Doctrines capture real-time reasoning and intervention testing.

2. **Founder-Led Clinical AI:** Development informed by the developer's own lived experience with the condition. This creates a fundamentally different relationship with the problem space than academic or commercial development.

3. **Intelligent Triage over Binary Escalation:** Moving beyond "you're fine" vs. "go to ER" to a nuanced, tiered system with scheduled reassessment.

4. **Physiological Education as Intervention:** Treating patient understanding as therapeutic, not just informational.

### Limitations

This paper describes the system architecture and design philosophy; clinical validation data are not yet available. Planned studies will evaluate:

- Reduction in unnecessary ER visits
- Patient confidence and self-efficacy scores
- Safety (missed genuine complications)
- Clinical outcomes and quality of life

The Case Doctrine methodology, while grounded in lived experience, requires validation against broader patient populations and clinical oversight.

### Future Directions

1. **Expanded Case Doctrine Library:** Additional patterns covering common LARS scenarios
2. **Clinical Validation Studies:** Prospective evaluation of triage accuracy
3. **Integration Studies:** Evaluation of platform integration with clinical workflows
4. **Outcome Tracking:** Long-term monitoring of patient outcomes using the platform

---

## Conclusion

DeLARSify represents a new paradigm in chronic condition self-management: AI that augments clinical care by providing continuous, intelligent support between appointments. The platform's foundation in lived experience ensures that its intelligence addresses the real challenges patients face, not theoretical constructs.

The core insight driving DeLARSify is simple but powerful: **patients don't need to be told they're fine or told to go to the ER. They need to understand *why* their body is doing what it's doing, and what they can safely try first.**

By replacing fear with physiology, DeLARSify aims to improve quality of life for LARS patients worldwide while reducing unnecessary healthcare utilization. We believe this founder-led, lived experience-informed approach offers a template for patient-centered digital health innovation.

---

## Acknowledgments

We acknowledge the global community of LARS patients and survivors whose experiences inform this work. Special thanks to clinical advisors and technology collaborators who contributed to platform development.

---

## Funding

[Funding sources to be disclosed]

---

## Competing Interests

[Author] is the founder of DeLARSify Health Technologies. [Other declarations]

---

## Data Availability

The DeLARSify platform architecture is described in this paper. Source code is available at [repository URL]. Case Doctrine data are included in the supplementary materials.

---

## References

1. Emmertsen KJ, Laurberg S. Low anterior resection syndrome score: development and validation of a symptom-based scoring system for bowel dysfunction after low anterior resection for rectal cancer. Ann Surg. 2012;255(5):922-928.

2. Chen TY, Wiltink LM, Nout RA, et al. Bowel function 14 years after preoperative short-course radiotherapy and total mesorectal excision for rectal cancer: report of a multicenter randomized trial. Clin Colorectal Cancer. 2015;14(2):106-114.

3. Pape E, Pattyn P, Van Hecke A, et al. Impact of low anterior resection syndrome (LARS) on the quality of life and treatment options of LARS-A systematic review. Acta Chir Belg. 2021;121(5):303-312.

4. Juul T, Ahlberg M, Biondo S, et al. International validation of the low anterior resection syndrome score. Ann Surg. 2014;259(4):728-734.

5. Croese AD, Lonie JM,"; RA, et al. A meta-analysis of the prevalence of Low Anterior Resection Syndrome and systematic review of risk factors. Int J Surg. 2018;56:234-241.

6. Lewis P, Perez E, Piktus A, et al. Retrieval-augmented generation for knowledge-intensive NLP tasks. Advances in Neural Information Processing Systems. 2020;33:9459-9474.

7. Vaswani A, Shazeer N, Parmar N, et al. Attention is all you need. Advances in Neural Information Processing Systems. 2017;30.

8. European Parliament. Regulation (EU) 2024/1689 laying down harmonised rules on artificial intelligence (AI Act). Official Journal of the European Union. 2024.

---

## Supplementary Materials

### Supplementary Material 1: Complete Case Doctrine 001 Specification
[Available in platform repository]

### Supplementary Material 2: System Architecture Diagrams
[Available in platform repository]

### Supplementary Material 3: API Endpoint Documentation
[Available at platform /docs endpoint]

---

*Preprint submitted to medRxiv*
*Version 1.0 - December 2024*
