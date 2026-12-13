
import streamlit as st
import requests, re, json, csv, io, zipfile, time, hashlib
import pandas as pd
import trafilatura
import xml.etree.ElementTree as ET
from urllib.parse import quote_plus, urlparse
from datetime import datetime
from collections import Counter
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# ------------------------------------------------
# CONFIGURATION
# ------------------------------------------------

st.set_page_config(
    page_title="Business Research & Intelligence Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Original Business Intel AI navy dashboard theme
st.markdown('\n<style>\n:root { color-scheme: dark; }\n.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {\n    background: #080F1C !important;\n    color: #E8F0FA !important;\n}\n[data-testid="stHeader"] { background: rgba(8,15,28,.92) !important; }\n[data-testid="stSidebar"] {\n    background: #0B1422 !important;\n    border-right: 1px solid #243449 !important;\n}\n[data-testid="stSidebar"] * { color: #E2E8F0 !important; }\n[data-testid="stMain"] h1, [data-testid="stMain"] h2,\n[data-testid="stMain"] h3, [data-testid="stMain"] h4,\n[data-testid="stMain"] p, [data-testid="stMain"] li,\n[data-testid="stMain"] label { color: #E8F0FA; }\n[data-testid="stMain"] .hero {\n    background: linear-gradient(120deg,#10213F,#174B78) !important;\n    border: 1px solid #245477;\n}\n[data-testid="stMain"] .metric {\n    background: #102A43 !important;\n    border: 1px solid #245477 !important;\n    border-radius: 16px !important;\n    padding: 22px !important;\n    box-shadow: 0 5px 18px rgba(0,0,0,.25) !important;\n}\n[data-testid="stMain"] .metric-label {\n    color: #B8C9D9 !important;\n    font-size: 13px !important;\n    font-weight: 700 !important;\n}\n[data-testid="stMain"] .metric-value {\n    color: #FFFFFF !important;\n    font-size: 32px !important;\n    font-weight: 800 !important;\n}\n[data-testid="stMain"] .source-card {\n    background: #102A43 !important;\n    border: 1px solid #245477 !important;\n    border-radius: 16px !important;\n    padding: 20px !important;\n    margin-bottom: 14px !important;\n}\n[data-testid="stMain"] .source-card p {\n    color: #FFFFFF !important;\n    background: transparent !important;\n    font-size: 16px !important;\n    line-height: 1.7 !important;\n}\n[data-testid="stMain"] .source-card .tag {\n    background: #164E63 !important;\n    color: #FFFFFF !important;\n    border: 1px solid #20C6B7 !important;\n    padding: 6px 12px !important;\n    border-radius: 20px !important;\n}\n[data-testid="stMain"] .source-card .small-muted { color: #B8C9D9 !important; }\n[data-testid="stMain"] .section { color: #FFFFFF !important; }\n[data-testid="stMain"] [data-testid="stMetric"] {\n    background: #142238 !important;\n    border: 1px solid #2A4059 !important;\n    border-radius: 14px !important;\n}\n[data-testid="stMain"] [data-testid="stMetricLabel"] { color: #B8C9D9 !important; }\n[data-testid="stMain"] [data-testid="stMetricValue"] { color: #5EEAD4 !important; }\n.stButton > button, .stDownloadButton > button {\n    background: linear-gradient(100deg,#0D9488,#0891B2) !important;\n    color: white !important;\n    border: none !important;\n    border-radius: 10px !important;\n    font-weight: 700 !important;\n}\n.stTextInput input, .stTextArea textarea {\n    background: #17263A !important;\n    color: #F8FAFC !important;\n    border-color: #38516B !important;\n}\n[data-testid="stExpander"] {\n    background: #142236 !important;\n    border: 1px solid #2A4059 !important;\n    border-radius: 10px !important;\n}\n[data-testid="stDataFrame"], [data-testid="stTable"] {\n    background: #142236 !important;\n    border: 1px solid #2A4059 !important;\n}\n[data-testid="stAlert"] { background: #17263A !important; }\n[data-testid="stMain"] a { color: #55D6CE !important; }\nhr { border-color: #2A4059 !important; }\n</style>\n', unsafe_allow_html=True)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
.stApp {
    background: #f5f7fb;
}
[data-testid="stSidebar"] {
    background: #101c35;
}
[data-testid="stSidebar"] * {
    color: #edf3ff !important;
}
.hero {
    background: linear-gradient(120deg,#10213f,#174b78);
    padding: 30px;
    border-radius: 18px;
    color: white;
    margin-bottom: 22px;
}
.hero h1 {font-size: 32px; font-weight: 800; margin: 0;}
.hero p {color: #d4e6f8; margin-bottom: 0;}
.metric {
    background: white;
    padding: 20px;
    border: 1px solid #e5eaf2;
    border-radius: 13px;
    box-shadow: 0 2px 9px rgba(20,40,70,.04);
}
.metric-label {font-size: 12px;color:#738198;font-weight:600;}
.metric-value {font-size: 27px;color:#172b4d;font-weight:800;}
.section {
    color: #183451;
    font-size: 21px;
    font-weight: 750;
    margin-top: 20px;
}
.source-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 10px;
    padding: 14px;
    margin-bottom: 10px;
}
.tag {
    display: inline-block;
    padding: 4px 9px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    background: #e9f2ff;
    color: #205b9c;
}
.small-muted {color:#77859b;font-size:12px;}
div.stButton > button {
    border-radius: 9px;
    font-weight: 650;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------
# SEARCH ENGINE
# ------------------------------------------------

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"
}

def bing_search(query, limit=8):
    """Search public Bing RSS results. No API key."""
    url = "https://www.bing.com/search"
    params = {"q": query, "format": "rss", "count": limit}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=15)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        items = []
        for item in root.findall(".//item"):
            title = item.findtext("title", "")
            link = item.findtext("link", "")
            desc = item.findtext("description", "")
            if link.startswith("http"):
                items.append({
                    "title": title,
                    "url": link,
                    "snippet": re.sub("<.*?>", " ", desc),
                })
        return items
    except Exception:
        return []

def google_news_search(query, limit=5):
    """Search Google News public RSS."""
    url = "https://news.google.com/rss/search?q=" + quote_plus(query)
    try:
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        root = ET.fromstring(r.content)
        out = []
        for item in root.findall(".//item")[:limit]:
            out.append({
                "title": item.findtext("title", ""),
                "url": item.findtext("link", ""),
                "snippet": item.findtext("description", "")
            })
        return out
    except Exception:
        return []

def clean_text(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()

def fetch_page(url):
    """Extract readable webpage text. Some sites may block automated access."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=18)
        if r.status_code != 200:
            return "", "HTTP " + str(r.status_code)
        text = trafilatura.extract(
            r.text,
            include_comments=False,
            include_tables=True,
            favor_precision=True
        )
        if not text:
            return "", "No readable article text extracted"
        return clean_text(text)[:14000], "Extracted"
    except Exception as e:
        return "", "Fetch failed: " + str(e)[:100]

# ------------------------------------------------
# RESEARCH ENGINE
# ------------------------------------------------

RESEARCH_AREAS = {
    "Company overview": [
        "{company} official company overview about us",
        "{company} business profile what does it do"
    ],
    "Products and services": [
        "{company} products services solutions official",
        "{company} product portfolio services"
    ],
    "Customers and markets": [
        "{company} customers clients industries served",
        "{company} customer case studies clients"
    ],
    "Competitors and market": [
        "{company} competitors market alternatives",
        "{company} industry market position competitors"
    ],
    "Online presence": [
        "{company} official website LinkedIn news social media",
        "{company} digital presence official"
    ],
    "Recent developments": [
        "{company} latest news announcements developments",
        "{company} recent business expansion partnerships"
    ]
}

def domain_of(url):
    try:
        return urlparse(url).netloc.lower().replace("www.", "")
    except Exception:
        return ""

def run_research(company, official_url="", progress=None):
    all_sources = {}
    area_results = {}
    logs = []
    total = sum(len(v) for v in RESEARCH_AREAS.values())
    done = 0

    for area, queries in RESEARCH_AREAS.items():
        area_results[area] = []
        for template in queries:
            query = template.format(company=company)
            results = bing_search(query, limit=7)
            if area == "Recent developments":
                results += google_news_search(company + " business news", limit=4)

            for item in results:
                url = item["url"].split("&")[0]
                if not url.startswith("http"):
                    continue
                key = hashlib.md5(url.encode()).hexdigest()
                if key not in all_sources:
                    all_sources[key] = {
                        "id": "S" + str(len(all_sources) + 1),
                        "title": clean_text(item["title"]),
                        "url": url,
                        "domain": domain_of(url),
                        "snippet": clean_text(item["snippet"]),
                        "areas": [],
                        "text": "",
                        "extraction": "Not attempted"
                    }
                if area not in all_sources[key]["areas"]:
                    all_sources[key]["areas"].append(area)
                area_results[area].append(key)

            done += 1
            if progress:
                progress.progress(done / total, text=f"Searching: {area}")

    sources = list(all_sources.values())

    # Optional official website URL
    if official_url.strip():
        url = official_url.strip()
        if not url.startswith("http"):
            url = "https://" + url
        key = hashlib.md5(url.encode()).hexdigest()
        if key not in all_sources:
            all_sources[key] = {
                "id": "S" + str(len(all_sources) + 1),
                "title": "User-provided official website",
                "url": url,
                "domain": domain_of(url),
                "snippet": "Website supplied by user; ownership not independently confirmed.",
                "areas": ["Company overview", "Products and services", "Online presence"],
                "text": "",
                "extraction": "Not attempted"
            }
        sources = list(all_sources.values())

    # Extract a limited number of pages to keep research manageable
    extraction_limit = min(18, len(sources))
    for i, source in enumerate(sources[:extraction_limit]):
        if progress:
            progress.progress(
                min(0.96, 0.72 + 0.24 * (i + 1) / max(1, extraction_limit)),
                text=f"Extracting source {i+1}/{extraction_limit}"
            )
        text, status = fetch_page(source["url"])
        source["text"] = text
        source["extraction"] = status

    for source in sources:
        source["primary_candidate"] = False
        if official_url.strip():
            supplied_domain = domain_of(official_url)
            source["primary_candidate"] = (
                bool(supplied_domain) and source["domain"] == supplied_domain
            )

    return sources, area_results

# ------------------------------------------------
# EVIDENCE ANALYSIS
# ------------------------------------------------

def snippets_for_terms(text, terms, max_items=4):
    sentences = re.split(r"(?<=[.!?])\s+", text or "")
    found = []
    for sentence in sentences:
        if any(term.lower() in sentence.lower() for term in terms):
            sentence = clean_text(sentence)
            if len(sentence) > 45:
                found.append(sentence[:380])
        if len(found) >= max_items:
            break
    return found

def build_evidence(sources, company):
    evidence = []
    patterns = {
        "Company description": [
            "provides", "offers", "is a leading", "specializes",
            "company", "business", "solutions"
        ],
        "Products and services": [
            "services", "products", "platform", "software",
            "solutions", "consulting", "technology"
        ],
        "Customers and markets": [
            "customers", "clients", "industries", "enterprise",
            "businesses", "serves", "customer"
        ],
        "Competitor signals": [
            "competitors", "competition", "market share",
            "alternative", "rivals"
        ],
        "Recent developments": [
            "announced", "partnership", "launch", "expansion",
            "acquisition", "investment", "2026", "2025"
        ]
    }

    for source in sources:
        combined = source["text"] or source["snippet"]
        if not combined:
            continue
        for category, terms in patterns.items():
            matches = snippets_for_terms(combined, terms, 3)
            for sentence in matches:
                evidence.append({
                    "category": category,
                    "statement": sentence,
                    "source_id": source["id"],
                    "source_title": source["title"],
                    "url": source["url"],
                    "source_domain": source["domain"],
                    "page_extracted": bool(source["text"]),
                    "primary_candidate": source["primary_candidate"],
                    "verification": "REQUIRES HUMAN VERIFICATION"
                })
    return evidence

def get_area_sources(sources, area):
    return [
        s for s in sources
        if area in s["areas"]
    ]

def build_growth_ideas(company, evidence, sources):
    combined = " ".join(e["statement"].lower() for e in evidence)
    extracted = sum(bool(s["text"]) for s in sources)
    ideas = []

    if any(x in combined for x in ["cloud", "digital", "software", "technology", "platform"]):
        ideas.append({
            "title": "Expand digital solution adoption",
            "reason": "Technology and digital solution references appear in the collected evidence.",
            "action": "Evaluate underserved customer segments and create focused solution packages.",
            "measure": "New qualified leads, adoption rate and recurring revenue.",
            "basis": "Evidence signal; commercial opportunity not independently validated."
        })
    else:
        ideas.append({
            "title": "Strengthen digital discovery",
            "reason": "The collected material does not establish a strong digital product story.",
            "action": "Improve searchable product pages, demonstrations and clear service descriptions.",
            "measure": "Organic traffic, enquiries and qualified conversions.",
            "basis": "Research-gap-based hypothesis."
        })

    if any(x in combined for x in ["customer", "client", "industry", "enterprise"]):
        ideas.append({
            "title": "Develop industry-specific customer journeys",
            "reason": "Customer or industry references appear in the evidence.",
            "action": "Create case studies and targeted offerings for the strongest documented industries.",
            "measure": "Case-study engagement, sales-qualified leads and conversion.",
            "basis": "Evidence signal; customer demand needs validation."
        })
    else:
        ideas.append({
            "title": "Build stronger customer proof",
            "reason": "The research did not identify enough extractable customer evidence.",
            "action": "Publish approved customer stories, measurable outcomes and sector-specific examples.",
            "measure": "Case-study views, enquiries and customer trust feedback.",
            "basis": "Research-gap-based hypothesis."
        })

    ideas.append({
        "title": "Improve public evidence and market visibility",
        "reason": f"Only {extracted} of {len(sources)} collected pages yielded readable content.",
        "action": "Maintain accessible product, leadership, investor, news and customer information pages.",
        "measure": "Search visibility, source coverage and qualified referral traffic.",
        "basis": "Directly based on this research run's extraction limitations."
    })
    return ideas

def calculate_quality(sources, evidence):
    total = len(sources)
    extracted = sum(bool(s["text"]) for s in sources)
    evidence_count = len(evidence)
    return {
        "sources": total,
        "extracted": extracted,
        "extraction_rate": round(100 * extracted / total, 1) if total else 0,
        "evidence": evidence_count,
        "primary_candidates": sum(s["primary_candidate"] for s in sources),
        "areas_covered": len(set(a for s in sources for a in s["areas"]))
    }

# ------------------------------------------------
# REPORT EXPORT
# ------------------------------------------------

def create_markdown(company, sources, evidence, ideas, quality):
    lines = [
        f"# Business Intelligence Brief: {company}",
        f"**Generated:** {datetime.now().strftime('%d %B %Y, %H:%M')}",
        "",
        "## Executive summary",
        f"Research collected {quality['sources']} public search sources and extracted readable content from {quality['extracted']}.",
        "This is an automated preliminary research brief, not a certified due-diligence report.",
        "",
        "## Products, services and business signals"
    ]
    for e in evidence:
        if e["category"] in ["Company description", "Products and services"]:
            lines.append(f"- {e['statement']} [{e['source_id']}]")
    lines += ["", "## Customers and markets"]
    for e in evidence:
        if e["category"] == "Customers and markets":
            lines.append(f"- {e['statement']} [{e['source_id']}]")
    lines += ["", "## Competitor and market signals"]
    comp = [e for e in evidence if e["category"] == "Competitor signals"]
    if comp:
        for e in comp:
            lines.append(f"- {e['statement']} [{e['source_id']}]")
    else:
        lines.append("- No reliable competitor evidence was extracted. Competitor identification remains unverified.")
    lines += ["", "## Online presence"]
    for s in sources:
        if "Online presence" in s["areas"]:
            lines.append(f"- [{s['title']}]({s['url']}) — {s['extraction']}")
    lines += ["", "## Three growth opportunities"]
    for i, idea in enumerate(ideas, 1):
        lines += [
            f"### {i}. {idea['title']}",
            idea["reason"],
            f"**Action:** {idea['action']}",
            f"**Measure:** {idea['measure']}",
            f"**Basis:** {idea['basis']}",
            ""
        ]
    lines += [
        "## Verification and limitations",
        "- All extracted statements require human verification.",
        "- Search-result snippets are leads, not proof.",
        "- A primary-source candidate is not automatically authenticated.",
        "- Missing evidence does not prove that a business activity does not exist.",
        f"- Page extraction success: {quality['extracted']}/{quality['sources']}.",
        "",
        "## Source register"
    ]
    for s in sources:
        lines.append(f"- [{s['id']}] {s['title']} — {s['url']} — {s['extraction']}")
    return "\n".join(lines)

def create_pdf(company, markdown, sources):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=38, leftMargin=38,
        topMargin=35, bottomMargin=35
    )
    styles = getSampleStyleSheet()
    styles["Title"].textColor = colors.HexColor("#173a5e")
    story = [Paragraph("BUSINESS INTELLIGENCE BRIEF", styles["Title"]),
             Paragraph(company, styles["Heading2"]),
             Spacer(1, 10)]
    for line in markdown.splitlines():
        line = line.strip()
        if not line:
            story.append(Spacer(1, 5))
            continue
        safe = (line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
        if line.startswith("# "):
            story.append(Paragraph(safe[2:], styles["Heading1"]))
        elif line.startswith("## "):
            story.append(Paragraph(safe[3:], styles["Heading2"]))
        elif line.startswith("### "):
            story.append(Paragraph(safe[4:], styles["Heading3"]))
        else:
            story.append(Paragraph(safe.replace("**", ""), styles["BodyText"]))
        story.append(Spacer(1, 4))
    doc.build(story)
    return buffer.getvalue()

def make_package(company, sources, evidence, ideas, quality):
    md = create_markdown(company, sources, evidence, ideas, quality)
    pdf = create_pdf(company, md, sources)
    data = {
        "company": company,
        "generated_at": datetime.now().isoformat(),
        "quality": quality,
        "sources": sources,
        "evidence": evidence,
        "growth_ideas": ideas,
        "verification_note": "All extracted claims require human verification."
    }
    csv_buffer = io.StringIO()
    fields = ["category", "statement", "source_id", "source_title", "url", "verification"]
    writer = csv.DictWriter(csv_buffer, fieldnames=fields)
    writer.writeheader()
    for e in evidence:
        writer.writerow({k:e.get(k,"") for k in fields})

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Business_Intelligence_Report.md", md)
        z.writestr("Business_Intelligence_Report.pdf", pdf)
        z.writestr("Research_Evidence.json", json.dumps(data, indent=2, ensure_ascii=False))
        z.writestr("Evidence_Register.csv", csv_buffer.getvalue())
    return md, pdf, data, csv_buffer.getvalue(), zip_buffer.getvalue()

# ------------------------------------------------
# USER INTERFACE
# ------------------------------------------------

if "research" not in st.session_state:
    st.session_state.research = None

with st.sidebar:
    st.markdown("## 📊 BUSINESS INTEL AI")
    st.caption("Research • Evidence • Intelligence")
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Research Dashboard", "Evidence Explorer", "Growth Strategy", "Reports & Exports", "About Project"]
    )
    st.divider()
    st.markdown("**ENGINE STATUS**")
    st.success("Public research engine ready")
    st.info("No paid API configured")
    st.caption("Version 2.0 | Zero-API prototype")

st.markdown("""
<div class="hero">
  <h1>Business Intelligence Platform</h1>
  <p>Autonomous public-source research, evidence analysis and strategic business insights.</p>
</div>
""", unsafe_allow_html=True)

if page == "Research Dashboard":
    st.markdown("### Start a new research investigation")
    col1, col2 = st.columns([2, 2])
    with col1:
        company = st.text_input("Business / Company Name", placeholder="Example: Infosys")
    with col2:
        official_url = st.text_input(
            "Official website (optional)",
            placeholder="https://www.example.com"
        )

    st.caption("The optional website is user-provided and is not automatically authenticated.")
    run = st.button("🔎 START BUSINESS RESEARCH", type="primary", use_container_width=True)

    if run:
        if not company.strip():
            st.warning("Enter a company name to begin.")
        else:
            progress = st.progress(0, text="Initializing research...")
            with st.spinner("Researching public sources. This may take a few minutes..."):
                try:
                    sources, area_results = run_research(company.strip(), official_url, progress)
                    evidence = build_evidence(sources, company.strip())
                    ideas = build_growth_ideas(company.strip(), evidence, sources)
                    quality = calculate_quality(sources, evidence)
                    st.session_state.research = {
                        "company": company.strip(),
                        "sources": sources,
                        "evidence": evidence,
                        "ideas": ideas,
                        "quality": quality,
                        "area_results": area_results,
                        "time": datetime.now().isoformat()
                    }
                    progress.progress(1.0, text="Research run completed")
                except Exception as e:
                    st.error("Research error: " + str(e))
                    st.stop()

    r = st.session_state.research
    if r:
        q = r["quality"]
        st.divider()
        st.markdown(f"### Research results: {r['company']}")
        a,b,c,d = st.columns(4)
        metrics = [
            ("SOURCES COLLECTED", q["sources"]),
            ("PAGES EXTRACTED", q["extracted"]),
            ("EVIDENCE ITEMS", q["evidence"]),
            ("GROWTH IDEAS", len(r["ideas"]))
        ]
        for col, (label, value) in zip([a,b,c,d], metrics):
            with col:
                st.markdown(
                    f'<div class="metric"><div class="metric-label">{label}</div>'
                    f'<div class="metric-value">{value}</div></div>',
                    unsafe_allow_html=True
                )
        st.markdown('<div class="section">Research coverage</div>', unsafe_allow_html=True)
        for area in RESEARCH_AREAS:
            count = len(r["area_results"].get(area, []))
            st.write(f"**{area}**")
            st.progress(min(1.0, count / 8))
            st.caption(f"{count} search-result appearances. This is not proof of factual coverage.")
        st.markdown('<div class="section">Research quality and limitations</div>', unsafe_allow_html=True)
        st.warning(
            f"Readable-page extraction: {q['extracted']}/{q['sources']} "
            f"({q['extraction_rate']}%). Search snippets and extracted claims are leads "
            "and must be checked by a human before use."
        )
        st.info(
            f"Primary-source candidates: {q['primary_candidates']}. "
            "A candidate is not automatically authenticated."
        )
        st.markdown('<div class="section">Latest evidence signals</div>', unsafe_allow_html=True)
        for e in r["evidence"][:8]:
            st.markdown(
                f'<div class="source-card"><span class="tag">{e["category"]}</span>'
                f'<p>{e["statement"]}</p><span class="small-muted">'
                f'{e["source_id"]} · {e["source_domain"]} · '
                f'{e["verification"]}</span></div>',
                unsafe_allow_html=True
            )

elif page == "Evidence Explorer":
    r = st.session_state.research
    st.markdown("### Evidence and source register")
    if not r:
        st.info("Run a company investigation first.")
    else:
        df = pd.DataFrame(r["evidence"])
        if not df.empty:
            categories = ["All"] + sorted(df["category"].dropna().unique().tolist())
            selected = st.selectbox("Filter evidence category", categories)
            if selected != "All":
                df = df[df["category"] == selected]
            st.dataframe(
                df[["category","statement","source_id","source_domain","verification"]],
                use_container_width=True,
                hide_index=True
            )
        st.markdown("### Collected sources")
        for s in r["sources"]:
            with st.expander(f'{s["id"]} — {s["title"][:100]}'):
                st.write("URL:", s["url"])
                st.write("Domain:", s["domain"])
                st.write("Research areas:", ", ".join(s["areas"]))
                st.write("Extraction:", s["extraction"])
                st.write("Primary candidate:", s["primary_candidate"])
                if s["text"]:
                    st.write(s["text"][:1800])
                else:
                    st.caption("No readable page content extracted.")

elif page == "Growth Strategy":
    r = st.session_state.research
    st.markdown("### Strategic growth opportunities")
    if not r:
        st.info("Run a company investigation first.")
    else:
        for i, idea in enumerate(r["ideas"], 1):
            with st.container(border=True):
                st.markdown(f"#### {i}. {idea['title']}")
                st.write(idea["reason"])
                st.markdown("**Recommended action**")
                st.write(idea["action"])
                st.markdown("**Suggested success measures**")
                st.write(idea["measure"])
                st.caption(idea["basis"])
        st.warning("These are research-informed hypotheses, not guaranteed business opportunities.")

elif page == "Reports & Exports":
    r = st.session_state.research
    st.markdown("### Report centre")
    if not r:
        st.info("Complete a research run to generate reports.")
    else:
        md, pdf, data, csv_data, zip_data = make_package(
            r["company"], r["sources"], r["evidence"], r["ideas"], r["quality"]
        )
        st.success("Report package generated successfully.")
        c1,c2 = st.columns(2)
        with c1:
            st.download_button(
                "📄 Download PDF report", pdf,
                file_name="Business_Intelligence_Report.pdf",
                mime="application/pdf", use_container_width=True
            )
            st.download_button(
                "📝 Download Markdown", md,
                file_name="Business_Intelligence_Report.md",
                mime="text/markdown", use_container_width=True
            )
        with c2:
            st.download_button(
                "📊 Download Evidence CSV", csv_data,
                file_name="Evidence_Register.csv",
                mime="text/csv", use_container_width=True
            )
            st.download_button(
                "📦 Download complete ZIP", zip_data,
                file_name="Business_Intel_AI_Submission.zip",
                mime="application/zip", use_container_width=True
            )
        st.download_button(
            "🗂️ Download raw research JSON",
            json.dumps(data, indent=2, ensure_ascii=False),
            file_name="Research_Evidence.json",
            mime="application/json",
            use_container_width=True
        )
        with st.expander("Preview report"):
            st.markdown(md)

elif page == "About Project":
    st.markdown("### About Business Intel AI")
    st.write("""
    Business Intel AI is a zero-paid-API research prototype designed to
    collect public business information, extract readable webpage content,
    organize evidence, identify research gaps and prepare strategic hypotheses.
    """)
    st.markdown("#### Architecture")
    st.code("""
    User Input
        |
        v
    Public Search (Bing RSS / Google News RSS)
        |
        v
    URL Collection and Deduplication
        |
        v
    Webpage Extraction (Trafilatura)
        |
        v
    Evidence Register and Source IDs
        |
        v
    Rule-based Analysis and Research Gaps
        |
        v
    Growth Hypotheses
        |
        v
    Dashboard + PDF / CSV / JSON / ZIP
    """)
    st.markdown("#### Important limitations")
    st.warning("""
    This is a rule-based research assistant, not a fully autonomous
    generative AI agent. Search engines and websites may block requests,
    return incomplete results or change their formats. Search snippets
    are not proof. All claims require human verification. Competitor
    discovery is especially limited and must not be inferred from a
    company's name alone.
    """)
    st.markdown("#### Technologies")
    st.write("Python · Streamlit · Requests · Trafilatura · BeautifulSoup · Pandas · ReportLab")
