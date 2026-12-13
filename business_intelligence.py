
import streamlit as st
import requests
import pandas as pd
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
from urllib.parse import quote
from datetime import datetime
from io import StringIO

# --------------------------------------------------
# BUSINESS RESEARCH & INTELLIGENCE AGENT
# --------------------------------------------------

st.set_page_config(
    page_title="Business Research & Intelligence",
    page_icon="🔍",
    layout="wide"
)

st.markdown("""
<style>
.main {
    background-color: #f6f8fc;
}
.block-container {
    padding-top: 2rem;
}
.metric-card {
    background: white;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #e5eaf2;
}
</style>
""", unsafe_allow_html=True)

st.title("🔍 Business Research & Intelligence Agent")
st.caption("Turning Public Information into Business Insights")

st.markdown("""
Research companies using publicly available information.
Explore sources, review evidence, identify possible growth
opportunities, and export a structured research report.
""")

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "results" not in st.session_state:
    st.session_state.results = []

if "company" not in st.session_state:
    st.session_state.company = ""

if "research_time" not in st.session_state:
    st.session_state.research_time = ""

# --------------------------------------------------
# SEARCH ENGINE
# --------------------------------------------------

def search_company(company, limit=12):
    url = (
        "https://www.bing.com/news/search?q="
        + quote(company)
        + "&format=rss"
    )

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )
        response.raise_for_status()

        root = ET.fromstring(response.content)
        items = []

        for item in root.findall(".//item")[:limit]:
            title = item.findtext("title", default="Untitled")
            link = item.findtext("link", default="")
            description = item.findtext(
                "description",
                default=""
            )
            pub_date = item.findtext(
                "pubDate",
                default="Not available"
            )

            clean_description = BeautifulSoup(
                description,
                "html.parser"
            ).get_text(" ", strip=True)

            items.append({
                "title": title,
                "url": link,
                "description": clean_description,
                "date": pub_date,
                "source": "Bing News RSS",
                "verification": "Requires human verification"
            })

        return items

    except Exception as error:
        st.warning(
            "The public news search could not be completed: "
            + str(error)
        )
        return []


# --------------------------------------------------
# PAGE EXTRACTION
# --------------------------------------------------

def extract_page(url):
    if not url:
        return ""

    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=12
        )
        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript"
        ]):
            tag.decompose()

        text = soup.get_text(" ", strip=True)

        return text[:3000]

    except Exception:
        return ""


# --------------------------------------------------
# GROWTH IDEAS
# --------------------------------------------------

def generate_growth_ideas(company):
    return [
        {
            "idea": "Improve digital visibility",
            "description": (
                "Review website content, search visibility, "
                "and social media communication."
            )
        },
        {
            "idea": "Strengthen customer engagement",
            "description": (
                "Explore educational content, customer feedback, "
                "and useful support resources."
            )
        },
        {
            "idea": "Explore new market opportunities",
            "description": (
                "Investigate relevant customer segments, "
                "partnerships, and underserved markets."
            )
        }
    ]


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:
    st.title("📊 Navigation")

    page = st.radio(
        "Choose a section",
        [
            "Research Dashboard",
            "Evidence Explorer",
            "Growth Strategy",
            "Reports & Exports",
            "About Project"
        ]
    )

    st.divider()

    st.caption("Business Research & Intelligence Agent")
    st.caption("Python • Streamlit • Public Information")


# --------------------------------------------------
# RESEARCH DASHBOARD
# --------------------------------------------------

if page == "Research Dashboard":

    st.header("Company Research Dashboard")

    company_input = st.text_input(
        "Enter a company name",
        placeholder="Example: Infosys, TCS, Microsoft"
    )

    if st.button(
        "🚀 Start Company Research",
        type="primary",
        use_container_width=True
    ):

        if not company_input.strip():
            st.error("Please enter a company name.")

        else:
            with st.spinner(
                "Collecting publicly available research sources..."
            ):
                results = search_company(
                    company_input.strip()
                )

                st.session_state.company = company_input.strip()
                st.session_state.results = results
                st.session_state.research_time = (
                    datetime.now().strftime("%d %b %Y, %I:%M %p")
                )

            if results:
                st.success(
                    "Research collection completed. "
                    "Please review the evidence."
                )
            else:
                st.warning(
                    "No research results were collected. "
                    "Try another company name."
                )

    if st.session_state.company:

        results = st.session_state.results

        st.divider()

        st.subheader(
            "Research Results: "
            + st.session_state.company
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Sources Collected", len(results))

        with col2:
            st.metric(
                "Evidence Items",
                len(results)
            )

        with col3:
            st.metric(
                "Growth Ideas",
                3
            )

        st.caption(
            "Research generated: "
            + st.session_state.research_time
        )

        st.subheader("Company Overview")

        st.write(
            "This dashboard has collected public news and "
            "information associated with "
            + st.session_state.company
            + ". Review the source material before drawing "
            "conclusions about the company's business, "
            "customers, products, or performance."
        )

        st.subheader("Latest Research Sources")

        if results:
            for index, item in enumerate(results[:6], 1):
                with st.expander(
                    f"{index}. {item['title']}"
                ):
                    st.write(item["description"])
                    st.caption("Source: " + item["source"])
                    st.caption("Published: " + item["date"])
                    st.warning(item["verification"])

                    if item["url"]:
                        st.markdown(
                            f"[Open original source]({item['url']})"
                        )
        else:
            st.info("No sources available yet.")


# --------------------------------------------------
# EVIDENCE EXPLORER
# --------------------------------------------------

elif page == "Evidence Explorer":

    st.header("🔎 Evidence Explorer")

    if not st.session_state.company:
        st.info(
            "Start company research from the Research Dashboard first."
        )

    else:
        st.subheader(
            "Evidence for " + st.session_state.company
        )

        results = st.session_state.results

        if results:

            for index, item in enumerate(results, 1):

                with st.container(border=True):

                    st.markdown(
                        f"**Evidence {index}: {item['title']}**"
                    )

                    st.write(item["description"])

                    st.caption(
                        "Publication date: " + item["date"]
                    )

                    st.caption(
                        "Collection source: " + item["source"]
                    )

                    st.warning(
                        "Requires human verification"
                    )

                    if item["url"]:
                        st.markdown(
                            f"[View source]({item['url']})"
                        )

        else:
            st.info("No evidence items have been collected.")


# --------------------------------------------------
# GROWTH STRATEGY
# --------------------------------------------------

elif page == "Growth Strategy":

    st.header("💡 Growth Strategy")

    if not st.session_state.company:
        st.info(
            "Start company research before exploring growth ideas."
        )

    else:
        company = st.session_state.company

        st.subheader("Potential Opportunities for " + company)

        st.caption(
            "These are general strategic hypotheses, "
            "not verified findings or company-specific recommendations."
        )

        ideas = generate_growth_ideas(company)

        for index, idea in enumerate(ideas, 1):

            with st.container(border=True):

                st.subheader(
                    f"{index}. {idea['idea']}"
                )

                st.write(idea["description"])

                st.caption(
                    "Status: Suggested opportunity — requires research"
                )


# --------------------------------------------------
# REPORTS AND EXPORTS
# --------------------------------------------------

elif page == "Reports & Exports":

    st.header("📑 Reports & Exports")

    if not st.session_state.company:
        st.info(
            "Complete company research to generate a report."
        )

    else:

        company = st.session_state.company
        results = st.session_state.results

        st.subheader(company + " — Research Report")

        report = f"""
BUSINESS RESEARCH & INTELLIGENCE REPORT

Company: {company}

Generated: {st.session_state.research_time}

1. RESEARCH OVERVIEW

This report contains publicly collected information
associated with {company}.

2. RESEARCH SOURCES

"""

        for index, item in enumerate(results, 1):

            report += f"""
{index}. {item['title']}

Description: {item['description']}

Publication date: {item['date']}

Source: {item['url']}

Verification: {item['verification']}

"""

        report += """
3. POTENTIAL GROWTH OPPORTUNITIES

"""

        for index, idea in enumerate(
            generate_growth_ideas(company),
            1
        ):

            report += (
                f"{index}. {idea['idea']}\n"
                f"{idea['description']}\n\n"
            )

        report += """
4. IMPORTANT DISCLAIMER

Public-source information may be incomplete or outdated.
All claims, company details, and strategic suggestions
must be independently reviewed and verified.
"""

        st.text_area(
            "Report Preview",
            report,
            height=350
        )

        st.download_button(
            "⬇️ Download Research Report",
            data=report,
            file_name=f"{company.replace(' ', '_')}_research_report.txt",
            mime="text/plain",
            use_container_width=True
        )

        if results:

            df = pd.DataFrame(results)

            st.download_button(
                "⬇️ Download Evidence CSV",
                data=df.to_csv(index=False),
                file_name="research_evidence.csv",
                mime="text/csv",
                use_container_width=True
            )


# --------------------------------------------------
# ABOUT PROJECT
# --------------------------------------------------

elif page == "About Project":

    st.header("About the Project")

    st.subheader(
        "Business Research & Intelligence Agent"
    )

    st.write(
        """
        An interactive business research application designed
        to help users explore publicly available company information.

        The application collects public news sources, presents
        evidence for human review, and suggests general growth
        opportunities.
        """
    )

    st.subheader("Technology Stack")

    st.markdown("""
    - Python
    - Streamlit
    - Requests
    - BeautifulSoup
    - Pandas
    - XML RSS processing
    """)

    st.subheader("Core Features")

    st.markdown("""
    - Company research dashboard
    - Public-source collection
    - Evidence exploration
    - Human-verification flags
    - Growth strategy suggestions
    - Research report export
    - CSV evidence export
    """)

    st.info(
        "This tool supports business research. "
        "It does not replace independent verification "
        "or professional business analysis."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Business Research & Intelligence Agent | "
    "Built with Python and Streamlit"
)
