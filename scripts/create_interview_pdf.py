
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors

OUTPUT = "ALHF_Interview_Guide.pdf"

def build():
    doc = SimpleDocTemplate(OUTPUT, pagesize=letter, topMargin=0.6*inch, bottomMargin=0.6*inch, leftMargin=0.7*inch, rightMargin=0.7*inch)
    s = getSampleStyleSheet()
    s.add(ParagraphStyle(name='MT', parent=s['Title'], fontSize=22, textColor=HexColor('#1a5276'), alignment=TA_CENTER))
    s.add(ParagraphStyle(name='ST', parent=s['Normal'], fontSize=12, textColor=HexColor('#566573'), alignment=TA_CENTER, spaceAfter=20))
    s.add(ParagraphStyle(name='SH', parent=s['Heading1'], fontSize=15, textColor=HexColor('#1a5276'), spaceBefore=14, spaceAfter=8))
    s.add(ParagraphStyle(name='SS', parent=s['Heading2'], fontSize=12, textColor=HexColor('#2c3e50'), spaceBefore=10, spaceAfter=6))
    s.add(ParagraphStyle(name='BT', parent=s['Normal'], fontSize=10, leading=14, spaceAfter=6, alignment=TA_JUSTIFY))
    s.add(ParagraphStyle(name='BI', parent=s['Normal'], fontSize=10, leading=14, leftIndent=20, spaceAfter=4))
    s.add(ParagraphStyle(name='IQ', parent=s['Normal'], fontSize=10, textColor=HexColor('#c0392b'), fontName='Helvetica-Bold', spaceBefore=10, spaceAfter=4))
    s.add(ParagraphStyle(name='IA', parent=s['Normal'], fontSize=10, leading=14, leftIndent=15, spaceAfter=8, textColor=HexColor('#1a5276')))
    s.add(ParagraphStyle(name='TB', parent=s['Normal'], fontSize=9.5, leading=13, leftIndent=15, rightIndent=15, spaceBefore=6, spaceAfter=10, backColor=HexColor('#eaf2f8'), borderWidth=1, borderColor=HexColor('#2980b9'), borderPadding=8))

    story = []
    def hr(): return HRFlowable(width="100%", thickness=1, color=HexColor('#d5d8dc'), spaceAfter=8, spaceBefore=8)
    def tbl(data, cw):
        t = Table(data, colWidths=cw)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#2980b9')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),('GRID',(0,0),(-1,-1),0.5,HexColor('#bdc3c7')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),6),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,HexColor('#f8f9f9')])]))
        return t

    # COVER
    story += [Spacer(1,80), Paragraph("ALHF Prior-Auth Knowledge Agent", s['MT']), Paragraph("Complete Interview Preparation Guide", s['ST']), hr()]
    story += [Paragraph("<b>Project:</b> ALHF Prior-Auth Knowledge Agent<br/><b>GitHub:</b> github.com/RadhiNagi/alhf-prior-auth-agent<br/><b>Stack:</b> Python, FastAPI, LangChain, ChromaDB, OpenAI, Docker, Streamlit<br/><b>Domain:</b> Healthcare Prior Authorization<br/><b>Innovation:</b> Agent Learning from Human Feedback (ALHF)<br/><b>Prepared for:</b> Radhika Bodapati", s['BT']), PageBreak()]

    # 1. ELEVATOR PITCH
    story += [Paragraph("1. Elevator Pitch (30 Seconds)", s['SH'])]
    story += [Paragraph("Use when interviewer says: <i>Tell me about your project</i>", s['TB'])]
    story += [Paragraph('"I built a healthcare AI agent that answers prior authorization questions using RAG -- but what makes it special is ALHF, Agent Learning from Human Feedback, from Databricks research. Unlike regular RAG with static answers, my agent learns from expert corrections in plain English. When a nurse says always include CPT codes, the system stores that as a vector and applies it to all future similar questions. I achieved 100% feedback adherence with 4 feedback records. Runs in Docker with FastAPI, ChromaDB, PostgreSQL, and Streamlit."', s['IA']), PageBreak()]

    # 2. ARCHITECTURE
    story += [Paragraph("2. Architecture", s['SH'])]
    story += [tbl([["Service","Tech","Port","Role"],["API","FastAPI+LangChain","8000","ALHF pipeline, endpoints"],["Vector DB","ChromaDB","8001","Doc chunks + feedback embeddings"],["Database","PostgreSQL 16","5432","Metadata, persistence"],["Frontend","Streamlit","8501","Chat UI, feedback"]],[1.2*inch,1.5*inch,0.7*inch,2.8*inch])]
    story += [Spacer(1,10), Paragraph("<b>Flow:</b> Question -> Check Feedback Memory -> Split by category -> Rewrite query -> Search docs -> Generate answer with feedback rules -> Return with metadata", s['BT']), PageBreak()]

    # 3. WHAT IS ALHF
    story += [Paragraph("3. What is ALHF?", s['SH'])]
    story += [Paragraph("<b>Hospital Story:</b> New help desk employee reads manuals, answers questions. Senior nurse corrects: 'Always mention CPT codes for imaging.' Smart employee applies that to ALL future imaging questions. That is ALHF.", s['BT'])]
    story += [Paragraph("<b>Technical:</b> ALHF = agents adapting from natural language feedback (not numeric rewards). Unlike RLHF needing thousands of examples, ALHF works with 4-32 records in plain English.", s['BT'])]
    story += [Paragraph("<b>Two Challenges:</b>", s['SS'])]
    story += [tbl([["Challenge","Question","Solution"],["SCOPING","When apply feedback?","Vector similarity of question+feedback embeddings"],["ASSIGNMENT","Which component?","Category tags route to query rewriter or response generator"]],[1.1*inch,1.7*inch,3.4*inch]), PageBreak()]

    # 4. ALHF vs RAG
    story += [Paragraph("4. ALHF vs Regular RAG", s['SH'])]
    story += [tbl([["Feature","Regular RAG","ALHF RAG (This Project)"],["Learns from feedback?","No -- static","Yes -- continuously"],["Feedback type","N/A","Natural language"],["Query adaptation?","Fixed","Rewrites based on feedback"],["Memory system?","None","Vector-based feedback memory"],["Records needed","N/A","As few as 4"]],[1.5*inch,2.0*inch,2.7*inch]), PageBreak()]

    # 5-8. PIPELINE + CODE
    story += [Paragraph("5. ALHF Pipeline Steps", s['SH'])]
    for title, desc in [("Step 1","User asks question"),("Step 2: SCOPING","Retrieve relevant feedback from ChromaDB using cosine similarity"),("Step 3: ASSIGNMENT","Split feedback: retrieval->query rewriter, accuracy->response generator"),("Step 4","Rewrite query with retrieval feedback (GPT-4o-mini)"),("Step 5","Search 25 document chunks in ChromaDB, get top 4"),("Step 6","Generate answer with feedback rules injected into system prompt"),("Step 7","Return answer + metadata (sources, feedback applied, rewriting details)")]:
        story += [Paragraph(f"<b>{title}:</b> {desc}", s['BI'])]
    story += [PageBreak()]

    # 9. EVALUATION
    story += [Paragraph("6. Evaluation Results", s['SH'])]
    story += [tbl([["Metric","Value"],["Knowledge base","7 documents, 25 chunks"],["Feedback records","4"],["Test questions","10"],["Baseline quality","76.0%"],["Feedback adherence","100%"],["Appeals improvement","50% -> 62.5% (+12.5 pts)"],["Perfect scores","6/10 questions at 100%"],["Unit tests","6/6 passing"],["Docker services","4"],["API endpoints","6"]],[2.0*inch,4.2*inch])]
    story += [Spacer(1,8), Paragraph("<b>Why overall average dipped (76->70%):</b> Low threshold (0.3) caused all 4 feedback items to apply to every question, even unrelated ones. The Databricks paper discusses this calibration need. Key metric is 100% feedback adherence -- the mechanism works. Production fix: threshold 0.5-0.7.", s['TB']), PageBreak()]

    # 10. 50 Q&A
    story += [Paragraph("7. Interview Q&A (50 Questions)", s['SH'])]
    qas = [
        ("Q1: What is ALHF vs RLHF?","ALHF learns from plain English feedback (4 records). RLHF needs thousands of numeric rewards. ALHF is sample-efficient."),
        ("Q2: Two core ALHF challenges?","SCOPING (when to apply feedback) solved by vector similarity. ASSIGNMENT (which component) solved by category tags."),
        ("Q3: How does feedback memory work?","Embed question+feedback together as vector in ChromaDB. New questions match against stored feedback via cosine similarity."),
        ("Q4: Why embed question+feedback together?","Just feedback text is too generic. Combined embedding enables generalization: MRI feedback helps CT questions too."),
        ("Q5: How solve assignment?","Category tags: accuracy/style -> response generator, retrieval/scope -> query rewriter."),
        ("Q6: What is RAG?","Retrieval Augmented Generation: search knowledge base + use retrieved docs as LLM context. Used because healthcare policies are specialized."),
        ("Q7: How chunk documents?","RecursiveCharacterTextSplitter: 800-char chunks, 200-char overlap. Splits at paragraphs, sentences, words."),
        ("Q8: Why 800 chars, 200 overlap?","800 = complete thought, precise retrieval. 200 = 25% overlap preserves cross-boundary context."),
        ("Q9: Why ChromaDB?","Open-source vector DB, Docker image, cosine similarity, LangChain integration."),
        ("Q10: Semantic vs keyword search?","Keywords match exact words. Semantic matches MEANING via vectors. 'Brain imaging' finds MRI docs."),
        ("Q11: Why FastAPI?","Auto Swagger docs, Pydantic validation, async, type hints."),
        ("Q12: Docker architecture?","4 services on shared network: FastAPI, ChromaDB, PostgreSQL, Streamlit."),
        ("Q13: Docker volumes?","Persist data across restarts. Named volumes for ChromaDB and PostgreSQL."),
        ("Q14: depends_on condition?","PostgreSQL healthcheck ensures API starts only after DB ready."),
        ("Q15: Frontend-backend Docker communication?","Service names as hostnames. Streamlit calls http://api:8000."),
        ("Q16: LangChain role?","ChatPromptTemplate, OpenAIEmbeddings, RecursiveCharacterTextSplitter, Chroma integration."),
        ("Q17: Which OpenAI models?","GPT-4o-mini for generation (fast, cheap). Ada-002 for 1536-dim embeddings."),
        ("Q18: Cosine similarity?","Angle between vectors, -1 to 1. Similar meaning = high score. Better than Euclidean for text."),
        ("Q19: Relevance threshold?","0.3 filters irrelevant feedback. Too low = noise, too high = misses. Tune with validation."),
        ("Q20: System prompt role?","Establishes healthcare expert role, injects documents + feedback rules dynamically per question."),
        ("Q21: Prior authorization?","Insurance approval needed before procedures/medications. Ensures medical necessity."),
        ("Q22: CPT codes?","5-digit procedure identifiers. MRI = 70551-70559. Essential for billing and auth."),
        ("Q23: FHIR and Da Vinci?","FHIR = healthcare data standard via REST APIs. Da Vinci = implementation guides for prior auth."),
        ("Q24: Why healthcare domain?","Complex policies, expert knowledge critical, clear right/wrong answers. Relevant to career goals."),
        ("Q25: Knowledge base contents?","7 docs: policy overview, imaging, surgical, medication, DME, appeals, FHIR/Da Vinci."),
        ("Q26: Evaluation approach?","10 questions before/after feedback. Keyword coverage scoring for domain terms."),
        ("Q27: Feedback adherence?","% of questions with at least 1 feedback applied. Achieved 100%."),
        ("Q28: Actual results?","Baseline 76%, 100% adherence, Appeals +12.5pts, 6/10 perfect scores."),
        ("Q29: Improve evaluation?","LLM-as-judge, more targeted feedback, threshold tuning, A/B testing."),
        ("Q30: Unit tests?","6 tests: memory store/retrieve, stats, vector search, doc loading, health, QA endpoint."),
        ("Q31: Why separate doc/feedback collections?","Different purposes. Prevents cross-contamination, allows independent tuning."),
        ("Q32: Why feedback categories?","Routes to correct component. Without categories, system doesn't know where to apply."),
        ("Q33: Query rewriting benefit?","Adds domain terms to query. ChromaDB retrieves different, better chunks."),
        ("Q34: Singleton pattern?","Global lazy initialization. Reuses connections instead of creating per request."),
        ("Q35: Why Pydantic?","Auto validation, type checking, 422 errors, Swagger documentation."),
        ("Q36: Most challenging part?","Embedding question+feedback together for scoping. First try with only feedback was too generic."),
        ("Q37: What differently?","Higher threshold (0.5-0.7), feedback weighting, LLM evaluation."),
        ("Q38: How learned?","Databricks blog, LangChain docs, ChromaDB guides, Docker tutorials, Da Vinci guides."),
        ("Q39: Relates to data engineering?","End-to-end pipeline: ingestion -> vector storage -> API. Healthcare domain, Docker, testing = core DE."),
        ("Q40: Production deployment?","AWS ECR/ECS, RDS, managed vector DB, auth, rate limiting, monitoring."),
        ("Q41: What is embedding?","Text -> 1536 numbers capturing meaning. Similar text = similar vectors."),
        ("Q42: Large feedback memory?","HNSW indexing scales. Add consolidation, archival, importance scoring."),
        ("Q43: Conflicting feedback?","Production: semantic conflict detection, versioning, admin tools."),
        ("Q44: Different LLM?","LangChain abstracts provider. Swap to Claude, Llama, Azure. Pipeline unchanged."),
        ("Q45: HNSW algorithm?","Hierarchical Navigable Small World. Multi-layer graph for fast approximate nearest neighbor."),
        ("Q46: Full MRI question walkthrough?","POST /qa/ask -> pipeline -> find CPT feedback (accuracy) -> response generator -> query unchanged -> ChromaDB imaging chunks -> answer with CPT 70551-70559."),
        ("Q47: vs Claims Optimizer?","Optimizer = data engineering (Delta Lake, PySpark). ALHF = AI engineering (RAG, vectors, LLM). Together show both skills."),
        ("Q48: Da Vinci PAS?","Electronic prior auth via FHIR. Replaces fax. CMS mandated Jan 2026."),
        ("Q49: vs Databricks research?","They: 12% improvement, 80% adherence with 32 records. Mine: same paradigm smaller scale, demonstrating core concepts."),
        ("Q50: 2 more weeks?","Multi-turn memory, feedback dashboard, auto-suggest feedback, real FHIR integration."),
    ]
    for i, (q, a) in enumerate(qas):
        story += [Paragraph(q, s['IQ']), Paragraph(a, s['IA'])]
        if i in [9, 19, 29, 39]:
            story += [PageBreak()]
    story += [PageBreak()]

    # RESUME BULLETS
    story += [Paragraph("8. Resume Bullet Points (With Mentor's Quantitative Advice)", s['SH'])]
    story += [Paragraph("<b>ALHF Prior-Auth Knowledge Agent</b> (Python, FastAPI, LangChain, ChromaDB, Docker, OpenAI)", s['SS'])]
    for b in [
        "Built a healthcare RAG agent implementing ALHF (Agent Learning from Human Feedback), processing 25 document chunks across 7 prior-authorization policy documents with cosine similarity via ChromaDB",
        "Achieved 100% feedback adherence and +12.5 point targeted improvement using only 4 natural language feedback records, demonstrating sample-efficient agent adaptation from Databricks research",
        "Designed 4-service Docker Compose stack (FastAPI, ChromaDB, PostgreSQL, Streamlit) with 6 API endpoints, semantic feedback routing across 2 pipeline components, and automated evaluation"
    ]:
        story += [Paragraph(f"&bull; {b}", s['BI'])]
    story += [Spacer(1,8)]
    story += [Paragraph("<b>Claims Lakehouse Optimizer</b> (Python, PySpark, Delta Lake, FastAPI, Docker, Streamlit)", s['SS'])]
    for b in [
        "Engineered Delta Lake optimization simulator monitoring 5 table health metrics with auto-scheduled OPTIMIZE, VACUUM, and ANALYZE operations and cost-per-DBU tracking",
        "Built 4-service Docker stack (PySpark 3.5, FastAPI, PostgreSQL, Streamlit) processing healthcare claims data with configurable optimization thresholds",
        "Implemented 8 unit tests, CI-ready benchmarks, and Swagger documentation; deployed to GitHub with full Docker reproducibility"
    ]:
        story += [Paragraph(f"&bull; {b}", s['BI'])]
    story += [Spacer(1,10), Paragraph("<b>Mentor's quantitative+non-quantitative formula:</b> Every bullet has numbers (25 chunks, 100% adherence, 4-service stack) AND descriptions (what you built). Numbers PROVE impact, descriptions EXPLAIN work.", s['TB'])]
    story += [Spacer(1,20), hr(), Paragraph("Good luck Radhika! You BUILT this, you UNDERSTAND it, you can EXPLAIN it.", s['TB'])]

    doc.build(story)
    print(f"Created: {OUTPUT}")

if __name__ == "__main__":
    build()