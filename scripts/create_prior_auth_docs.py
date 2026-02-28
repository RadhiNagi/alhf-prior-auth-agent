"""
Create realistic healthcare prior authorization documents.
These simulate the Da Vinci Implementation Guides and
insurance company prior-auth policies.

In REAL life, these would be actual PDF/FHIR documents.
For our project, we create realistic text documents.
"""
import os
import json

# Where to save documents
DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "documents")


def create_documents():
    """Create sample prior authorization documents."""
    os.makedirs(DOCS_DIR, exist_ok=True)

    documents = {
        # ---- DOCUMENT 1: Prior Auth Policy Overview ----
        "01_prior_auth_policy_overview.txt": """
HEALTHCARE PRIOR AUTHORIZATION POLICY GUIDE
Version 3.2 | Effective: January 2024
==================================================

SECTION 1: WHAT IS PRIOR AUTHORIZATION?

Prior authorization (also called pre-authorization or pre-certification)
is a requirement from health insurance companies that a healthcare provider
must obtain APPROVAL before performing a specific service, procedure,
or prescribing a medication.

PURPOSE:
Prior authorization ensures that the proposed treatment is medically
necessary, appropriate for the patient's condition, and cost-effective.
It helps prevent unnecessary procedures and controls healthcare costs.

WHEN IS PRIOR AUTH REQUIRED?
Prior authorization is typically required for:
- Advanced imaging (MRI, CT scan, PET scan)
- Surgical procedures (non-emergency)
- Specialty medications and biologics
- Durable medical equipment (DME)
- Physical therapy beyond initial evaluation
- Mental health services beyond 8 sessions
- Home health services
- Genetic testing
- Transplant evaluations

WHEN IS PRIOR AUTH NOT REQUIRED?
- Emergency services (stabilization)
- Preventive care (annual wellness visits)
- Routine lab work (CBC, metabolic panel)
- Standard X-rays
- Primary care office visits
- Vaccinations covered under preventive benefits

TURNAROUND TIMES:
- Urgent/Emergency requests: 24 hours
- Standard requests: 5 business days
- Medication requests: 72 hours
- Retrospective reviews: 30 calendar days
""",

        # ---- DOCUMENT 2: Imaging Prior Auth ----
        "02_imaging_prior_auth_requirements.txt": """
IMAGING SERVICES PRIOR AUTHORIZATION REQUIREMENTS
==================================================

ADVANCED IMAGING REQUIRING PRIOR AUTH:

1. MRI (Magnetic Resonance Imaging)
   CPT Codes: 70551-70559, 71550-71552, 72141-72159, 73218-73225
   - All MRI studies require prior authorization
   - Must include clinical indication and relevant diagnosis (ICD-10)
   - Prior conservative treatment of 6 weeks required for musculoskeletal MRI
   - Exception: Brain MRI for suspected stroke (emergency)

2. CT SCAN (Computed Tomography)
   CPT Codes: 70450-70498, 71250-71275, 72125-72133, 73200-73206
   - CT with contrast requires prior authorization
   - CT without contrast: authorization needed only for repeat studies
   - CT Angiography always requires authorization
   - Exception: CT Head for acute trauma in emergency department

3. PET SCAN (Positron Emission Tomography)
   CPT Codes: 78811-78816
   - ALL PET scans require prior authorization
   - Must demonstrate that results will change treatment plan
   - Oncology PET: must have confirmed or highly suspected malignancy
   - Cardiac PET: must have inconclusive prior stress test results

4. NUCLEAR MEDICINE
   CPT Codes: 78300-78399, 78800-78804
   - Bone scans require authorization
   - Thyroid uptake and scan require authorization
   - Exception: VQ scan for suspected pulmonary embolism (urgent)

SUBMISSION REQUIREMENTS:
- Patient demographics (name, DOB, member ID)
- Ordering physician NPI and contact information
- CPT code for the requested procedure
- ICD-10 diagnosis code(s)
- Clinical notes supporting medical necessity
- Results of prior imaging or conservative treatment
- Expected facility and scheduled date

DENIAL REASONS (COMMON):
- Insufficient clinical documentation
- Alternative less-invasive imaging not attempted
- Duplicate study within 90 days without new symptoms
- Diagnosis does not support the requested imaging
- Missing required conservative treatment trial
""",

        # ---- DOCUMENT 3: Surgical Prior Auth ----
        "03_surgical_prior_auth_requirements.txt": """
SURGICAL SERVICES PRIOR AUTHORIZATION REQUIREMENTS
==================================================

CATEGORIES OF SURGICAL PROCEDURES:

CATEGORY A - ALWAYS REQUIRES PRIOR AUTH:
- Joint replacement (CPT 27447 - knee, 27130 - hip)
- Spinal fusion (CPT 22551, 22612, 22630)
- Bariatric surgery (CPT 43644, 43645, 43775)
- Cardiac surgery (CABG, valve replacement)
- Transplant surgery (all organs)
- Cosmetic procedures with medical indication

CATEGORY B - PRIOR AUTH REQUIRED OVER THRESHOLD:
- Arthroscopic procedures: auth required if >2 in 12 months
- Cataract surgery: auth required for second eye within 6 months
- Hernia repair: auth required for recurrent hernia
- Tonsillectomy in adults (over age 18)

CATEGORY C - NO PRIOR AUTH NEEDED:
- Emergency surgery (life-threatening conditions)
- Appendectomy (emergency)
- Cesarean section (emergency)
- Fracture repair (acute trauma)
- Incision and drainage of abscess

BARIATRIC SURGERY SPECIFIC REQUIREMENTS:
1. BMI >= 40, OR BMI >= 35 with comorbidities
2. Documentation of 6-month supervised weight loss program
3. Psychological evaluation within 12 months
4. Nutritional counseling (minimum 3 sessions)
5. No active substance abuse
6. Letter of medical necessity from treating physician
7. Sleep study if BMI >= 40

SPINAL SURGERY SPECIFIC REQUIREMENTS:
1. Failed conservative treatment for minimum 6 weeks
   (physical therapy, medications, injections)
2. MRI or CT imaging within 6 months confirming pathology
3. Neurological examination documenting deficits
4. Pain management consultation
5. For fusion: must demonstrate instability or failed decompression

SUBMISSION DEADLINE:
Prior authorization must be obtained at least 5 business days
before the scheduled surgery date. Failure to obtain authorization
may result in claim denial.
""",

        # ---- DOCUMENT 4: Medication Prior Auth ----
        "04_medication_prior_auth_requirements.txt": """
MEDICATION PRIOR AUTHORIZATION REQUIREMENTS
==================================================

MEDICATIONS REQUIRING PRIOR AUTHORIZATION:

1. SPECIALTY MEDICATIONS (Biologics):
   - Humira (adalimumab) - Rheumatoid arthritis, Crohn's
   - Enbrel (etanercept) - Rheumatoid arthritis, psoriasis
   - Keytruda (pembrolizumab) - Oncology
   - Ozempic (semaglutide) - Type 2 diabetes
   - Dupixent (dupilumab) - Atopic dermatitis, asthma

   Requirements:
   - Diagnosis must match FDA-approved indication
   - Step therapy: must try generic/preferred alternatives first
   - Lab results confirming diagnosis (e.g., HbA1c for diabetes)
   - Prescriber must be appropriate specialist

2. CONTROLLED SUBSTANCES (extended use):
   - Opioids beyond 7-day acute supply
   - Benzodiazepines beyond 30-day supply
   - Stimulants for ADHD (adults)

   Requirements:
   - Pain management agreement on file
   - Urine drug screen within 90 days
   - Documentation of non-pharmacological treatments tried
   - Prescription Drug Monitoring Program (PDMP) check

3. HIGH-COST MEDICATIONS (>$1,000/month):
   - Requires cost-effectiveness justification
   - Generic alternatives must be documented as tried or contraindicated
   - Quantity limits may apply

STEP THERAPY PROTOCOL:
Step 1: Generic first-line medication (must try for 30 days)
Step 2: Preferred brand alternative (must try for 30 days)
Step 3: Non-preferred brand (requires prior auth with step 1+2 failure)
Step 4: Specialty/biologic (requires prior auth with full documentation)

APPEALS PROCESS:
If a medication prior auth is denied:
1. Peer-to-peer review with insurance medical director
2. Written appeal within 60 days with additional documentation
3. External review by independent organization
4. State insurance commissioner complaint (if all else fails)
""",

        # ---- DOCUMENT 5: DME Prior Auth ----
        "05_dme_prior_auth_requirements.txt": """
DURABLE MEDICAL EQUIPMENT (DME) PRIOR AUTHORIZATION REQUIREMENTS
==================================================

DME CATEGORIES AND REQUIREMENTS:

1. WHEELCHAIRS AND MOBILITY DEVICES:
   - Manual wheelchair: prior auth if >$500
   - Power wheelchair: ALWAYS requires prior auth
   - Scooter: ALWAYS requires prior auth

   Requirements:
   - Face-to-face evaluation within 45 days
   - Detailed mobility assessment by PT/OT
   - Home assessment for power wheelchair
   - Documentation that condition is expected to last >3 months
   - Prescription from treating physician (not DME supplier)

2. CPAP/BiPAP EQUIPMENT:
   - Initial CPAP: requires prior auth
   - Replacement: auth needed if <5 years old
   - Supplies (masks, tubing): no auth for standard replacements

   Requirements:
   - Sleep study (polysomnography) confirming AHI >= 5
   - For BiPAP: AHI >= 15 OR CPAP failure documented
   - Compliance review at 90 days (>4 hours/night, 70% of nights)
   - Non-compliance may result in equipment recall

3. HOSPITAL BEDS:
   - Semi-electric bed: prior auth required
   - Full-electric bed: prior auth + medical justification
   - Alternating pressure mattress: prior auth required

   Requirements:
   - Medical condition requiring positioning changes
   - Documentation that standard bed is inadequate
   - Home safety assessment

4. PROSTHETICS AND ORTHOTICS:
   - All prosthetic limbs: prior auth required
   - Custom orthotics: prior auth if >$500
   - Off-the-shelf orthotics: no auth needed

   Requirements:
   - Prescription with specific device details
   - Clinical notes documenting functional need
   - Rehabilitation potential assessment

RENTAL VS PURCHASE:
- Equipment <$150: purchase only
- Equipment $150-$1,000: rental for 10 months, then purchase option
- Equipment >$1,000: case-by-case determination

DOCUMENTATION CHECKLIST FOR ALL DME:
☐ Physician prescription (signed and dated)
☐ ICD-10 diagnosis code
☐ HCPCS code for specific equipment
☐ Clinical notes (last 6 months)
☐ Patient's functional limitations
☐ Expected duration of need
☐ Home assessment (if applicable)
""",

        # ---- DOCUMENT 6: Appeals and Denials ----
        "06_appeals_and_denials_process.txt": """
PRIOR AUTHORIZATION APPEALS AND DENIALS PROCESS
==================================================

UNDERSTANDING DENIALS:

COMMON DENIAL REASONS:
1. Medical Necessity Not Established
   - Clinical documentation insufficient
   - Condition does not meet criteria for requested service
   - Alternative treatments not attempted

2. Administrative Denial
   - Authorization not obtained before service
   - Incorrect CPT or ICD-10 codes
   - Provider not in network
   - Missing required documentation

3. Experimental/Investigational
   - Treatment not FDA-approved for the diagnosis
   - Insufficient evidence of effectiveness
   - Clinical trials available as alternative

APPEAL LEVELS:

LEVEL 1 - INTERNAL APPEAL (First Appeal):
Timeline: Must file within 60 days of denial
Process:
- Submit written appeal with additional documentation
- Include peer-reviewed literature supporting medical necessity
- Provide updated clinical notes
- Request peer-to-peer review with medical director
Decision: Within 30 days (standard) or 72 hours (urgent)

LEVEL 2 - SECOND INTERNAL APPEAL:
Timeline: Must file within 60 days of Level 1 denial
Process:
- Different reviewer than Level 1
- May include independent medical expert review
- Patient may submit personal statement
Decision: Within 30 days

LEVEL 3 - EXTERNAL REVIEW:
Timeline: Must file within 4 months of final internal denial
Process:
- Independent Review Organization (IRO) reviews case
- IRO decision is binding on the insurance company
- Patient pays no fee for external review
Decision: Within 45 days (standard) or 72 hours (urgent)

EXPEDITED APPEAL:
Available when standard timeline could:
- Seriously jeopardize patient's life or health
- Jeopardize ability to regain maximum function
- Subject patient to severe pain without treatment
Timeline: Decision within 72 hours

TIPS FOR SUCCESSFUL APPEALS:
1. Always request the specific denial reason in writing
2. Address each denial reason point-by-point
3. Include peer-reviewed medical literature
4. Get a letter from the treating physician
5. Document all phone calls (date, time, representative name)
6. Keep copies of all submitted documents
7. Meet all filing deadlines
""",

        # ---- DOCUMENT 7: FHIR/Da Vinci Reference ----
        "07_fhir_davinci_prior_auth_guide.txt": """
FHIR AND DA VINCI IMPLEMENTATION GUIDE FOR PRIOR AUTHORIZATION
==================================================

WHAT IS FHIR?
FHIR (Fast Healthcare Interoperability Resources) is an international
standard for exchanging healthcare information electronically.
It uses RESTful APIs to allow different healthcare systems to communicate.

WHAT IS DA VINCI?
Da Vinci is a private sector initiative that creates FHIR implementation
guides for specific healthcare use cases, including prior authorization.

DA VINCI PRIOR AUTH SUPPORT (PAS):
The Prior Authorization Support Implementation Guide defines how to:
1. Submit prior authorization requests electronically
2. Check status of pending authorizations
3. Receive authorization decisions
4. Update or cancel existing requests

KEY FHIR RESOURCES FOR PRIOR AUTH:

1. Claim Resource (ClaimResponse):
   - Used to submit the prior auth request
   - Contains: patient info, provider info, diagnosis, procedure
   - Status values: active, cancelled, draft, entered-in-error

2. CommunicationRequest Resource:
   - Used when additional information is needed
   - Payer sends this to request missing documentation
   - Provider responds with requested clinical data

3. Task Resource:
   - Tracks the workflow status of the authorization
   - States: requested, accepted, in-progress, completed, rejected

ELECTRONIC PRIOR AUTH WORKFLOW:

Step 1: Provider submits Claim resource via FHIR API
Step 2: Payer receives and validates the request
Step 3: If info needed → Payer sends CommunicationRequest
Step 4: Provider responds with additional documentation
Step 5: Payer makes determination
Step 6: ClaimResponse sent back with decision:
        - approved (with auth number)
        - denied (with reason code)
        - pended (need more time/info)

BENEFITS OF ELECTRONIC PRIOR AUTH:
- Reduces processing time from 5 days to minutes
- Eliminates fax-based workflows
- Standardized format reduces errors
- Real-time status checking
- Automatic attachment of clinical documentation

X12 278 TRANSACTION:
The traditional electronic prior auth standard is the X12 278.
Da Vinci PAS aims to modernize this with FHIR-based APIs.
Many payers still accept X12 278 alongside FHIR.

IMPLEMENTATION TIMELINE:
- CMS Final Rule (2024): Payers must implement electronic prior auth
- Compliance deadline: January 2026
- Must support FHIR R4 APIs
- Must provide real-time status checking
""",
    }

    # Write all documents
    for filename, content in documents.items():
        filepath = os.path.join(DOCS_DIR, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content.strip())
        print(f"  Created: {filename}")

    print(f"\nTotal: {len(documents)} documents created in {DOCS_DIR}")
    print("These documents form the knowledge base for the RAG agent.")


if __name__ == "__main__":
    print("Creating healthcare prior authorization documents...")
    print("=" * 55)
    create_documents()
    print("\n✅ Done! Knowledge base is ready.")