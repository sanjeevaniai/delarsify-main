# DeLARSify: A Patient Education Platform Using AI to Support Informed Conversations Between LARS Patients and Their Healthcare Providers

---

## Authors

**[Author Name]**¹*, **[Clinical Co-Author - Required]**², **[Technical Collaborator]**³

¹ DeLARSify Health Technologies, [Location]
² [Clinical Institution], Department of Colorectal Surgery
³ [Technical Institution], Department of Health Informatics

*Corresponding author: [email]

**Note: Clinical co-authorship is required before submission to ensure clinical validity.**

---

## Abstract

**Background:** Low Anterior Resection Syndrome (LARS) affects up to 90% of patients following rectal cancer surgery, causing significant quality-of-life impairment. Patients often report feeling unsupported between clinical appointments, uncertain about when symptoms warrant medical attention, and anxious about symptom patterns they don't understand. This gap in continuous educational support may contribute to both unnecessary emergency visits and delayed care-seeking for genuine complications.

**Objective:** We describe DeLARSify, an AI-powered patient education platform designed to help LARS patients understand their symptoms and have more informed conversations with their healthcare providers. The platform explicitly does NOT provide medical advice, diagnosis, or treatment recommendations.

**Methods:** DeLARSify employs retrieval-augmented generation (RAG) over medical literature combined with "Educational Case Patterns"—structured knowledge derived from patient experience—to provide educational content. The platform includes care navigation guidance (when to contact healthcare providers), suggested questions for doctor visits, and physiological explanations of common LARS patterns. All content emphasizes consultation with healthcare providers.

**Design Philosophy:** The platform is designed as a supplement to, not replacement for, clinical care. Its core principle is helping patients understand their bodies to have better conversations with their care team. Educational content requires clinical review before deployment.

**Clinical Collaboration:** This paper presents the platform architecture and invites clinical collaboration for content validation, outcome studies, and integration with care pathways.

**Conclusions:** DeLARSify represents an approach to patient education that uses AI to bridge the gap between clinical appointments. We propose that validated educational tools may help patients recognize patterns, reduce anxiety, and communicate more effectively with their healthcare teams. Clinical validation and oversight are essential.

**Keywords:** Low Anterior Resection Syndrome, LARS, Patient Education, Health Literacy, Clinical Decision Support, Digital Health, Patient-Provider Communication

---

## Introduction

### The Burden of LARS

Low Anterior Resection Syndrome (LARS) is a constellation of bowel dysfunction symptoms affecting patients who have undergone sphincter-preserving surgery for rectal cancer. Symptoms include fecal urgency, clustering (multiple bowel movements in quick succession), incontinence, and incomplete evacuation. Studies report LARS prevalence of 60-90% in post-operative populations, with 40-60% experiencing "major LARS" that significantly impacts quality of life [1,2].

### The Educational Gap

Despite its prevalence, many LARS patients report:

1. **Limited understanding** of why symptoms occur and what they mean
2. **Uncertainty** about when symptoms warrant medical attention
3. **Anxiety** about symptom patterns, particularly during illness
4. **Difficulty communicating** specific concerns to healthcare providers
5. **Isolation** between clinical appointments

This educational gap can contribute to both:
- **Unnecessary emergency visits** when symptoms feel alarming but aren't dangerous
- **Delayed care-seeking** when patients don't recognize warning signs

### The Opportunity for Patient Education

Patient education has long been recognized as a component of chronic disease management. For LARS, effective education could help patients:

1. Understand the physiological basis of their symptoms
2. Recognize patterns and potential triggers
3. Know when to contact their healthcare provider
4. Prepare better questions for clinical appointments
5. Feel more confident in their self-understanding

### Purpose of This Paper

This paper describes DeLARSify, an AI-powered platform designed to support LARS patient education. We present:

1. The platform architecture and educational approach
2. The "Educational Case Pattern" methodology
3. Design principles emphasizing clinical collaboration
4. An invitation for clinical partnership in validation

**Important Clarification:** DeLARSify does NOT provide medical advice, diagnosis, or treatment recommendations. It is designed as an educational supplement to clinical care.

---

## Platform Design

### Core Design Principles

DeLARSify is built on several foundational principles:

**1. Education, Not Advice**
- All content is educational in nature
- No diagnosis or treatment recommendations
- Consistent messaging to consult healthcare providers

**2. Clinical Oversight Required**
- Educational content requires clinical review
- Platform designed for integration with clinical workflows
- Healthcare provider guidance always prioritized

**3. Safety First**
- Conservative approach to care navigation
- Clear guidance on when to seek medical attention
- Multiple disclaimers and appropriate caution

**4. Supplement, Not Replace**
- Designed to enhance patient-provider communication
- Not a substitute for clinical care
- Emphasis on partnering with healthcare team

**5. Multi-Modal Understanding**
- Symptoms are coupled signals, not independent events
- Educational content considers system-wide context
- Focus on interconnected patterns, not isolated symptoms

### The Multi-Modal Approach

A foundational insight underlying DeLARSify's educational framework is that single-axis symptom guidance often fails LARS patients. Post-surgical physiology operates with reduced margins—the gut has less buffering capacity, sensory feedback is heightened, and minor imbalances can produce significant symptoms.

Traditional health guidance treats symptoms in isolation (LARS → eat bland; dehydration → drink water). For LARS patients, this approach:

- Misses amplification effects between systems
- May overcorrect one axis while destabilizing another
- Can lead to unnecessary fear or delayed appropriate care-seeking

DeLARSify's educational content is built on a different premise:

> **Symptoms are not independent events. They are coupled signals from a dynamic biological system.**

The platform's educational framework considers five interconnected domains:

1. **Symptom Signals** — What the body is reporting (pain patterns, urgency, gas sequencing)
2. **Behavioral Context** — What the person has been doing (intake, rest, activity)
3. **Physiological State** — Inferred system status (hydration, electrolyte sufficiency, gut motility)
4. **Contextual Modifiers** — Amplifying factors (viral illness, stress, post-surgical sensitivity)
5. **Response Patterns** — How symptoms evolve with supportive care

This multi-modal framework emerged from 18 months of post-LAR lived experience, observing how symptom cascades develop and resolve. It informs how DeLARSify structures educational content to help patients understand their interconnected physiology.

**Important:** This framework provides educational context for understanding symptoms—not clinical protocols. All patients should consult their healthcare providers for personalized guidance.

### Technical Architecture

The platform employs modern AI techniques for educational content delivery:

**Retrieval-Augmented Generation (RAG)**
- Semantic search over curated LARS literature
- Evidence-based educational content
- Source citations for transparency

**Educational Case Patterns**
- Structured knowledge from patient experience
- Clinically reviewed before deployment
- Focus on understanding, not treatment

**Care Navigation**
- Guidance on when to contact healthcare providers
- Conservative thresholds for seeking care
- Emergency guidance always available

### Technology Stack

Built on open-source technologies:
- **LLM Inference:** Ollama (local deployment, data privacy)
- **Vector Database:** ChromaDB
- **Backend:** Python FastAPI
- **Frontend:** React with TypeScript

---

## Educational Case Patterns

### Methodology

Educational Case Patterns are structured representations of symptom patterns that LARS patients commonly experience. They are designed to:

1. Help patients recognize patterns
2. Provide physiological understanding
3. Suggest questions for healthcare providers
4. Clarify when to seek care

**These are NOT treatment protocols.** They are educational frameworks requiring clinical validation.

### Example: Understanding Hydration and LARS Symptoms

One Educational Case Pattern addresses how dehydration during illness can affect LARS symptoms:

**Educational Content:**
- When ill and not eating/drinking normally, electrolyte balance can be affected
- Electrolyte changes can influence nerve sensitivity and gut motility
- LARS patients may experience these effects more intensely
- This is educational context, not diagnosis

**Questions for Doctor:**
- "What's the best way for me to stay hydrated when I'm ill, given my LARS?"
- "What symptoms during illness should prompt me to call you?"
- "How can I tell the difference between 'normal sick' and 'something wrong'?"

**When to Seek Care:**
- Fever
- Blood in stool or vomit
- Unable to pass any gas or stool
- Severe pain
- Unable to keep fluids down
- Feeling that something is seriously wrong

**Important:** This pattern requires clinical validation before deployment. It provides educational context and care navigation, not treatment recommendations.

### Clinical Review Requirement

All Educational Case Patterns must undergo clinical review before deployment:

1. Medical accuracy verification
2. Appropriate scope of educational content
3. Conservative care navigation thresholds
4. Clear disclaimer language
5. Integration with clinical pathways

---

## Care Navigation

### Philosophy

DeLARSify includes guidance on when to contact healthcare providers. The approach is:

- **Conservative:** When in doubt, seek care
- **Clear:** Specific conditions listed for seeking attention
- **Empowering:** "You know your body best"
- **Deferential:** Always prioritizes clinical judgment

### Seek Care Indicators

The platform clearly communicates when to contact healthcare providers:

**Always Seek Care For:**
- Fever
- Blood in stool or vomit
- Severe abdominal pain
- Rigid or very tender abdomen
- Unable to pass any gas or stool for extended periods
- Unable to keep any fluids down
- Any symptom that feels like an emergency

**Consider Contacting For:**
- Symptoms that are new or different
- Symptoms that are worsening
- Any symptoms that concern you

### Emergency Guidance

Clear messaging about emergencies:
> "If you believe you're having a medical emergency, call emergency services immediately or go to the nearest emergency room."

---

## Patient Education Content

### Understanding LARS

The platform provides educational content to help patients understand:

**Why Symptoms Occur**
- Physiological changes after surgery
- How reduced rectal capacity affects function
- Why symptoms can vary day to day

**Common Patterns**
- Clustering of bowel movements
- Urgency and its causes
- Impact of diet, stress, and illness

**What to Track**
- Symptoms and their timing
- Potential triggers
- Questions for healthcare providers

### Questions for Doctor

The platform suggests questions patients might ask:

- "What should I expect with my LARS going forward?"
- "What symptoms should prompt me to contact you?"
- "What dietary changes might help my symptoms?"
- "Are there treatments that might help me?"

### Empowerment Messaging

Key messages emphasize partnership with healthcare providers:

> "Understanding your body helps you partner with your healthcare team. You are the expert on how your body feels. Your healthcare provider is the expert on what to do about it. Together, you make the best team."

---

## Regulatory and Ethical Considerations

### Classification

DeLARSify is designed as a **patient education platform**, not a medical device. It:

- Does NOT diagnose conditions
- Does NOT recommend treatments
- Does NOT replace clinical care
- DOES provide educational information
- DOES suggest when to contact providers
- DOES facilitate patient-provider communication

### Clinical Oversight

The platform requires clinical oversight:

- Educational content clinically reviewed
- Integration with healthcare pathways
- Healthcare provider awareness of patient use
- Feedback mechanisms for clinical teams

### Privacy and Security

- HIPAA-compliant design
- Local AI inference (data doesn't leave system)
- Audit logging for accountability
- GDPR and regional compliance modules

---

## Invitation for Clinical Collaboration

### Need for Validation

This paper presents a platform architecture and educational approach. **Clinical validation is essential** before deployment. We invite collaboration on:

1. **Content Validation**
   - Review of Educational Case Patterns
   - Medical accuracy verification
   - Appropriate educational scope

2. **Outcome Studies**
   - Patient understanding and health literacy
   - Anxiety and confidence measures
   - Healthcare utilization patterns
   - Patient-provider communication quality

3. **Integration Studies**
   - Workflow integration with clinical care
   - Healthcare provider acceptance
   - Safety monitoring and adverse event tracking

4. **Guideline Development**
   - Best practices for AI-assisted patient education
   - Clinical oversight frameworks
   - Quality assurance standards

### Clinical Co-Authorship

This preprint requires clinical co-authorship before journal submission. We seek clinical collaborators who can:

- Validate educational content accuracy
- Provide clinical oversight perspective
- Contribute to outcome study design
- Ensure appropriate patient safety standards

---

## Discussion

### Potential Benefits

If validated, educational platforms like DeLARSify might:

- Improve patient understanding of LARS
- Reduce anxiety about symptom patterns
- Facilitate better patient-provider communication
- Help patients recognize when to seek care
- Bridge the gap between clinical appointments

### Limitations and Risks

Important considerations:

- **Not a replacement for clinical care:** Must be clearly communicated
- **Requires clinical validation:** Educational content needs clinical review
- **Potential for misuse:** Patients might delay necessary care
- **Individual variation:** Patterns may not apply to all patients
- **Technical limitations:** AI can produce incorrect information

### Mitigation Strategies

- Conservative care navigation (when in doubt, seek care)
- Multiple disclaimers and appropriate caution
- Clinical review requirement for all content
- Emphasis on partnership with healthcare providers
- Transparency about limitations

---

## Conclusion

DeLARSify represents an approach to patient education for chronic conditions like LARS. By using AI to provide educational content and care navigation, the platform aims to help patients understand their symptoms and communicate more effectively with their healthcare teams.

**This is NOT a replacement for clinical care.** It is designed as a supplement that requires clinical oversight and validation.

We invite clinical collaboration to validate this approach and study its impact on patient education, anxiety, and healthcare utilization. The goal is better-informed patients who partner effectively with their healthcare providers.

---

## Disclosures

**Conflicts of Interest:** [Author] is the founder of DeLARSify Health Technologies. [Complete disclosure required]

**Funding:** [To be disclosed]

**Clinical Review Status:** This preprint describes a platform architecture. Educational content has NOT yet undergone formal clinical review. Clinical co-authorship is required before journal submission.

---

## References

1. Emmertsen KJ, Laurberg S. Low anterior resection syndrome score: development and validation of a symptom-based scoring system for bowel dysfunction after low anterior resection for rectal cancer. Ann Surg. 2012;255(5):922-928.

2. Chen TY, Wiltink LM, Nout RA, et al. Bowel function 14 years after preoperative short-course radiotherapy and total mesorectal excision for rectal cancer. Clin Colorectal Cancer. 2015;14(2):106-114.

3. Pape E, Pattyn P, Van Hecke A, et al. Impact of low anterior resection syndrome (LARS) on the quality of life and treatment options. Acta Chir Belg. 2021;121(5):303-312.

4. Juul T, Ahlberg M, Biondo S, et al. International validation of the low anterior resection syndrome score. Ann Surg. 2014;259(4):728-734.

5. Dulskas A, Smolskas E, Kildusiene I, Samalavicius NE. Treatment possibilities for low anterior resection syndrome: a review of the literature. Int J Colorectal Dis. 2018;33(3):251-260.

---

*Preprint prepared for clinical collaboration*
*Version 2.1 - December 2024 (Education-focused revision with Multi-Modal Framework)*

**Note on Lived Experience:** The multi-modal educational framework presented in this paper emerged from the founder's 18 months of post-LAR lived experience, systematically observing symptom cascades and recovery patterns. This experiential foundation informs the platform's educational approach but requires clinical validation before deployment.

---

## Appendix: Disclaimer Language

All platform interactions include:

> **IMPORTANT DISCLAIMER**
>
> This service provides educational information only. It does not provide medical advice, diagnosis, or treatment recommendations. Always consult your healthcare provider for medical decisions.
>
> If you're experiencing a medical emergency, call emergency services immediately.
