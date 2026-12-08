import streamlit as st
import requests
from openai import OpenAI

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Local SEO Command Center & Directory Launcher",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CURATED 105+ DIRECTORIES DATABASE
# ==========================================
DIRECTORIES = [
    # Major Search Engines & Maps
    {"name": "Google Business Profile", "category": "Search & Maps", "priority": "High", "url": "https://business.google.com/create"},
    {"name": "Apple Business Connect (Apple Maps)", "category": "Search & Maps", "priority": "High", "url": "https://businessconnect.apple.com/"},
    {"name": "Bing Places for Business", "category": "Search & Maps", "priority": "High", "url": "https://www.bingplaces.com/"},
    {"name": "Yahoo Local", "category": "Search & Maps", "priority": "Medium", "url": "https://www.yext.com/pl/yahoo-claims/index.html"},
    {"name": "DuckDuckGo (via Apple Maps & Yelp)", "category": "Search & Maps", "priority": "Medium", "url": "https://businessconnect.apple.com/"},
    {"name": "Waze Local", "category": "Search & Maps", "priority": "Medium", "url": "https://www.waze.com/business/"},
    {"name": "MapQuest", "category": "Search & Maps", "priority": "Medium", "url": "https://www.mapquest.com/"},
    {"name": "HERE WeGo", "category": "Search & Maps", "priority": "Low", "url": "https://mapcreator.here.com/"},
    {"name": "TomTom MapShare", "category": "Search & Maps", "priority": "Low", "url": "https://www.tomtom.com/mapshare/tools/"},
    {"name": "OpenStreetMap", "category": "Search & Maps", "priority": "Medium", "url": "https://www.openstreetmap.org/"},

    # Major Social Media & Discovery Platforms
    {"name": "Facebook Business Page", "category": "Social & Discovery", "priority": "High", "url": "https://www.facebook.com/pages/create"},
    {"name": "X (Twitter) Business Profile", "category": "Social & Discovery", "priority": "High", "url": "https://x.com/i/flow/signup"},
    {"name": "Instagram Professional Account", "category": "Social & Discovery", "priority": "High", "url": "https://business.instagram.com/"},
    {"name": "LinkedIn Company Page", "category": "Social & Discovery", "priority": "High", "url": "https://www.linkedin.com/company/setup/new/"},
    {"name": "Nextdoor Business Page", "category": "Social & Discovery", "priority": "High", "url": "https://business.nextdoor.com/"},
    {"name": "Pinterest Business", "category": "Social & Discovery", "priority": "Medium", "url": "https://www.pinterest.com/business/create/"},
    {"name": "YouTube Brand Channel", "category": "Social & Discovery", "priority": "Medium", "url": "https://www.youtube.com/channel_switcher"},
    {"name": "TikTok Business Center", "category": "Social & Discovery", "priority": "Medium", "url": "https://getstarted.tiktok.com/"},
    {"name": "Alignable Local Network", "category": "Social & Discovery", "priority": "Medium", "url": "https://www.alignable.com/"},
    {"name": "Snapchat Business", "category": "Social & Discovery", "priority": "Low", "url": "https://forbusiness.snapchat.com/"},

    # Primary Data Aggregators
    {"name": "Data Axle (Infogroup)", "category": "Data Aggregators", "priority": "High", "url": "https://www.data-axle.com/our-data/local-business-listings/"},
    {"name": "Neustar Localeze", "category": "Data Aggregators", "priority": "High", "url": "https://www.neustarlocaleze.biz/manage/"},
    {"name": "Foursquare City Guide", "category": "Data Aggregators", "priority": "High", "url": "https://foursquare.com/add-place"},
    {"name": "Factual (via Foursquare)", "category": "Data Aggregators", "priority": "Medium", "url": "https://location.foursquare.com/"},

    # Core Review & General Directories
    {"name": "Yelp for Business", "category": "Core Directories", "priority": "High", "url": "https://biz.yelp.com/claim"},
    {"name": "Better Business Bureau (BBB)", "category": "Core Directories", "priority": "High", "url": "https://www.bbb.org/get-listed"},
    {"name": "YellowPages (YP.com)", "category": "Core Directories", "priority": "High", "url": "https://adsolutions.yp.com/free-listing"},
    {"name": "Superpages", "category": "Core Directories", "priority": "Medium", "url": "https://www.superpages.com/"},
    {"name": "DexKnows", "category": "Core Directories", "priority": "Medium", "url": "https://www.dexknows.com/"},
    {"name": "Manta", "category": "Core Directories", "priority": "High", "url": "https://www.manta.com/claim"},
    {"name": "MerchantCircle", "category": "Core Directories", "priority": "Medium", "url": "https://www.merchantcircle.com/signup"},
    {"name": "Citysearch", "category": "Core Directories", "priority": "Medium", "url": "http://www.citysearch.com/"},
    {"name": "Hotfrog US", "category": "Core Directories", "priority": "Medium", "url": "https://www.hotfrog.com/add-a-business"},
    {"name": "Brownbook", "category": "Core Directories", "priority": "Low", "url": "https://www.brownbook.net/business/add/"},
    {"name": "Cylex US", "category": "Core Directories", "priority": "Low", "url": "https://www.cylex.us.com/"},
    {"name": "eLocal", "category": "Core Directories", "priority": "Medium", "url": "https://www.elocal.com/"},
    {"name": "EZlocal", "category": "Core Directories", "priority": "Medium", "url": "https://ezlocal.com/newbusiness.aspx"},
    {"name": "Judy's Book", "category": "Core Directories", "priority": "Low", "url": "https://www.judysbook.com/"},
    {"name": "Kudzu", "category": "Core Directories", "priority": "Low", "url": "https://www.kudzu.com/"},
    {"name": "Local.com", "category": "Core Directories", "priority": "Medium", "url": "https://www.local.com/"},
    {"name": "LocalStack", "category": "Core Directories", "priority": "Low", "url": "https://www.localstack.com/"},
    {"name": "MyLocalServices", "category": "Core Directories", "priority": "Low", "url": "https://www.mylocalservices.com/add_business.php"},
    {"name": "n49", "category": "Core Directories", "priority": "Low", "url": "https://www.n49.com/"},
    {"name": "ShowMeLocal", "category": "Core Directories", "priority": "Medium", "url": "https://www.showmelocal.com/"},
    {"name": "Tupalo", "category": "Core Directories", "priority": "Low", "url": "https://tupalo.com/en/spots/new"},
    {"name": "USCity.net", "category": "Core Directories", "priority": "Low", "url": "https://uscity.net/"},
    {"name": "Whitepages", "category": "Core Directories", "priority": "Medium", "url": "https://www.whitepages.com/business"},
    {"name": "YellowBot", "category": "Core Directories", "priority": "Low", "url": "https://www.yellowbot.com/"},
    {"name": "Yalwa", "category": "Core Directories", "priority": "Low", "url": "https://www.yalwa.com/"},
    {"name": "2findLocal", "category": "Core Directories", "priority": "Low", "url": "https://www.2findlocal.com/"},
    {"name": "8coupons", "category": "Core Directories", "priority": "Low", "url": "https://www.8coupons.com/"},
    {"name": "ABLocal", "category": "Core Directories", "priority": "Low", "url": "https://www.ablocal.com/"},
    {"name": "AmericanTowns", "category": "Core Directories", "priority": "Low", "url": "https://www.americantowns.com/"},
    {"name": "BizJournals", "category": "Core Directories", "priority": "Medium", "url": "https://www.bizjournals.com/"},
    {"name": "ChamberofCommerce.com", "category": "Core Directories", "priority": "High", "url": "https://www.chamberofcommerce.com/add-business"},
    {"name": "CitySquares", "category": "Core Directories", "priority": "Low", "url": "https://citysquares.com/"},
    {"name": "Co-op Directory", "category": "Core Directories", "priority": "Low", "url": "https://www.coopdirectory.org/"},
    {"name": "D&B Business Directory (Dun & Bradstreet)", "category": "Core Directories", "priority": "High", "url": "https://www.dnb.com/duns/get-a-duns.html"},
    {"name": "FindOpen", "category": "Core Directories", "priority": "Low", "url": "https://www.findopen.com/"},
    {"name": "GoLocal247", "category": "Core Directories", "priority": "Low", "url": "https://www.golocal247.com/"},
    {"name": "iBegin", "category": "Core Directories", "priority": "Low", "url": "https://www.ibegin.com/business-center/submit/"},
    {"name": "Insider Pages", "category": "Core Directories", "priority": "Low", "url": "http://www.insiderpages.com/"},
    {"name": "Kompass", "category": "Core Directories", "priority": "Medium", "url": "https://us.kompass.com/"},
    {"name": "LocalDatabase", "category": "Core Directories", "priority": "Low", "url": "https://www.localdatabase.com/"},
    {"name": "LocalPages", "category": "Core Directories", "priority": "Low", "url": "https://www.localpages.com/"},
    {"name": "Mojopages", "category": "Core Directories", "priority": "Low", "url": "https://www.mojopages.com/"},
    {"name": "Opendi US", "category": "Core Directories", "priority": "Low", "url": "https://www.opendi.us/"},
    {"name": "Spoke", "category": "Core Directories", "priority": "Low", "url": "https://www.spoke.com/"},
    {"name": "Tuugo US", "category": "Core Directories", "priority": "Low", "url": "https://www.tuugo.us/"},
    {"name": "USDirectory", "category": "Core Directories", "priority": "Low", "url": "https://www.usdirectory.com/"},
    {"name": "WhereToApp", "category": "Core Directories", "priority": "Low", "url": "https://www.wheretoapp.com/"},
    {"name": "Yellowise", "category": "Core Directories", "priority": "Low", "url": "https://www.yellowise.com/"},
    {"name": "YellowMoxie", "category": "Core Directories", "priority": "Low", "url": "https://www.yellowmoxie.com/"},
    {"name": "YellowPageCity", "category": "Core Directories", "priority": "Low", "url": "https://www.yellowpagecity.com/"},
    {"name": "ZoomInfo", "category": "Core Directories", "priority": "Medium", "url": "https://www.zoominfo.com/"},

    # Home Services & Trades
    {"name": "Angi (Angie's List)", "category": "Industry Specific", "priority": "High", "url": "https://www.angi.com/pro"},
    {"name": "HomeAdvisor", "category": "Industry Specific", "priority": "High", "url": "https://pro.homeadvisor.com/"},
    {"name": "Thumbtack", "category": "Industry Specific", "priority": "High", "url": "https://www.thumbtack.com/pro"},
    {"name": "Houzz", "category": "Industry Specific", "priority": "High", "url": "https://www.houzz.com/pro"},
    {"name": "Porch", "category": "Industry Specific", "priority": "Medium", "url": "https://pro.porch.com/"},
    {"name": "Bark.com", "category": "Industry Specific", "priority": "Medium", "url": "https://www.bark.com/en/us/sellers/create/"},
    {"name": "BuildZoom", "category": "Industry Specific", "priority": "Medium", "url": "https://www.buildzoom.com/"},
    {"name": "Networx", "category": "Industry Specific", "priority": "Low", "url": "https://www.networx.com/"},

    # Hospitality, Dining & Travel
    {"name": "Tripadvisor", "category": "Industry Specific", "priority": "High", "url": "https://www.tripadvisor.com/Owners"},
    {"name": "OpenTable", "category": "Industry Specific", "priority": "Medium", "url": "https://restaurant.opentable.com/"},
    {"name": "Zomato / Urbanspoon", "category": "Industry Specific", "priority": "Low", "url": "https://www.zomato.com/business"},
    {"name": "MenuPix", "category": "Industry Specific", "priority": "Low", "url": "https://www.menupix.com/"},
    {"name": "Allmenus", "category": "Industry Specific", "priority": "Low", "url": "https://www.allmenus.com/"},

    # Healthcare & Medical
    {"name": "Healthgrades", "category": "Industry Specific", "priority": "High", "url": "https://update.healthgrades.com/"},
    {"name": "Zocdoc", "category": "Industry Specific", "priority": "High", "url": "https://www.zocdoc.com/join"},
    {"name": "WebMD Care", "category": "Industry Specific", "priority": "Medium", "url": "https://doctor.webmd.com/"},
    {"name": "Vitals", "category": "Industry Specific", "priority": "Medium", "url": "https://www.vitals.com/"},
    {"name": "RateMDs", "category": "Industry Specific", "priority": "Low", "url": "https://www.ratemds.com/"},

    # Legal & Financial
    {"name": "Avvo", "category": "Industry Specific", "priority": "High", "url": "https://www.avvo.com/claim_profile"},
    {"name": "FindLaw", "category": "Industry Specific", "priority": "High", "url": "https://www.findlaw.com/"},
    {"name": "Justia", "category": "Industry Specific", "priority": "Medium", "url": "https://www.justia.com/"},
    {"name": "Martindale-Hubbell", "category": "Industry Specific", "priority": "Medium", "url": "https://www.martindale.com/"},
    {"name": "Nolo", "category": "Industry Specific", "priority": "Low", "url": "https://www.nolo.com/"},

    # Real Estate & Automotive
    {"name": "Zillow Premier Agent", "category": "Industry Specific", "priority": "High", "url": "https://www.zillow.com/agent-finder/"},
    {"name": "Realtor.com", "category": "Industry Specific", "priority": "High", "url": "https://www.realtor.com/"},
    {"name": "Trulia", "category": "Industry Specific", "priority": "Medium", "url": "https://www.trulia.com/"},
    {"name": "Cars.com", "category": "Industry Specific", "priority": "Medium", "url": "https://www.cars.com/"},
    {"name": "Edmunds", "category": "Industry Specific", "priority": "Medium", "url": "https://www.edmunds.com/"},
    {"name": "RepairPal", "category": "Industry Specific", "priority": "Medium", "url": "https://repairpal.com/shops"},
    {"name": "Carfax Service Shops", "category": "Industry Specific", "priority": "Medium", "url": "https://www.carfax.com/"}
]

# ==========================================
# HELPER FUNCTIONS
# ==========================================
def get_api_keys():
    default_openai = st.secrets.get("OPENAI_API_KEY", "") if hasattr(st, "secrets") else ""
    default_serp = st.secrets.get("SERPAPI_API_KEY", "") if hasattr(st, "secrets") else ""
    return default_openai, default_serp

def call_openai(api_key, system_prompt, user_prompt, model="gpt-4o-mini"):
    if not api_key:
        st.error("Please enter your OpenAI API Key in the left sidebar first.")
        return None
    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"OpenAI Error: {str(e)}")
        return None

def search_serpapi(api_key, query, engine="google"):
    if not api_key:
        st.error("Please enter your SerpAPI Key in the left sidebar first.")
        return None
    try:
        params = {
            "q": query,
            "engine": engine,
            "api_key": api_key,
            "num": 10
        }
        res = requests.get("https://serpapi.com/search", params=params, timeout=20)
        res.raise_for_status()
        return res.json()
    except Exception as e:
        st.error(f"SerpAPI Error: {str(e)}")
        return None

# ==========================================
# SIDEBAR: API KEYS & CLIENT BUSINESS PROFILE
# ==========================================
default_openai_key, default_serp_key = get_api_keys()

with st.sidebar:
    st.header("🔑 1. API Configuration")
    openai_key = st.text_input("OpenAI API Key", value=default_openai_key, type="password", help="Used for AI directory recommendations, review responses, and social posts.")
    serp_key = st.text_input("SerpAPI Key", value=default_serp_key, type="password", help="Used to scan live Google Search & Maps listings for accuracy.")

    st.divider()
    st.header("🏢 2. Client Business Profile (NAP)")
    st.caption("Enter exact details to copy-paste into directories and power AI generation.")

    biz_name = st.text_input("Business Name", placeholder="e.g., Palmetto Plumbing & Drain")
    biz_category = st.selectbox(
        "Primary Industry / Niche",
        [
            "Home Services & Contractors",
            "Restaurant, Cafe & Hospitality",
            "Healthcare, Dental & Medical",
            "Legal & Financial Services",
            "Real Estate & Property",
            "Automotive & Repair",
            "Retail & Local Shop",
            "Professional & B2B Services",
            "Beauty, Salon & Wellness",
            "Other Local Business"
        ]
    )
    biz_address = st.text_input("Street Address, City, State, ZIP", placeholder="e.g., 123 Main St, North Charleston, SC 29405")
    biz_phone = st.text_input("Primary Phone Number", placeholder="e.g., (843) 555-0199")
    biz_website = st.text_input("Website URL", placeholder="e.g., https://www.palmettoplumbingsc.com")
    biz_hours = st.text_input("Business Hours", placeholder="e.g., Mon-Fri 8:00 AM - 6:00 PM")
    biz_services = st.text_area("Core Services & Description", placeholder="e.g., 24/7 emergency plumbing, water heater installation, drain cleaning, and leak repair.")

# ==========================================
# MAIN DASHBOARD HEADER
# ==========================================
st.title("📍 Local SEO Command Center & Directory Launcher")
st.markdown("Help clients show up everywhere customers search—across **Google, Apple Maps, Facebook, X, AI assistants, and 105+ high-authority directories**—from one dashboard.")

# ==========================================
# NAVIGATION TABS
# ==========================================
tab1, tab2, tab3, tab4 = st.tabs([
    "🚀 105+ Directory Launcher",
    "🔍 Live Search & NAP Audit",
    "⭐ AI Review Responder",
    "📣 Localized Social & AI Posts"
])

# ==========================================
# TAB 1: 105+ DIRECTORY LAUNCHER
# ==========================================
with tab1:
    st.subheader("Direct Submission Links to 105+ Directories")
    st.write("Click any button below to open the official listing or claim page in a new tab. Use the standardized NAP block on the right to copy and paste consistent info everywhere.")

    col_filters, col_nap = st.columns([2, 1])

    with col_filters:
        f_col1, f_col2, f_col3 = st.columns(3)
        with f_col1:
            selected_cat = st.selectbox(
                "Filter by Category",
                ["All Categories", "Search & Maps", "Social & Discovery", "Data Aggregators", "Core Directories", "Industry Specific"]
            )
        with f_col2:
            selected_prio = st.selectbox(
                "Filter by Priority",
                ["All Priorities", "High", "Medium", "Low"]
            )
        with f_col3:
            search_dir = st.text_input("Search Directory Name", placeholder="e.g., Apple, Yelp, BBB...")

        # AI Directory Strategy Recommendation
        if st.button("✨ Ask AI Which Directories to Prioritize First for This Client"):
            if not biz_name:
                st.warning("Enter a Business Name in the sidebar first so AI can tailor the list.")
            else:
                with st.spinner("Analyzing best directories for your client's niche and location..."):
                    prompt = (
                        f"Business Name: {biz_name}\n"
                        f"Industry: {biz_category}\n"
                        f"Location/Address: {biz_address}\n"
                        f"Services: {biz_services}\n\n"
                        "Based on this business profile, give a prioritized top-15 checklist of the exact directories, maps, "
                        "social platforms, and data aggregators we should claim first so customers and AI search tools find them fast. "
                        "Explain briefly why each matters."
                    )
                    ai_plan = call_openai(
                        openai_key,
                        "You are an expert Local SEO strategist helping an agency list a client across search engines, maps, social platforms, and directories.",
                        prompt
                    )
                    if ai_plan:
                        st.info(ai_plan)

    with col_nap:
        st.markdown("**📋 Quick-Copy Standardized NAP Block**")
        nap_text = (
            f"Business Name: {biz_name or '[Enter Name]'}\n"
            f"Address: {biz_address or '[Enter Address]'}\n"
            f"Phone: {biz_phone or '[Enter Phone]'}\n"
            f"Website: {biz_website or '[Enter Website]'}\n"
            f"Hours: {biz_hours or '[Enter Hours]'}\n"
            f"Description: {biz_services or '[Enter Description]'}"
        )
        st.code(nap_text, language="text")

    st.divider()

    # Filter directories
    filtered_dirs = []
    for d in DIRECTORIES:
        if selected_cat != "All Categories" and d["category"] != selected_cat:
            continue
        if selected_prio != "All Priorities" and d["priority"] != selected_prio:
            continue
        if search_dir and search_dir.lower() not in d["name"].lower():
            continue
        filtered_dirs.append(d)

    st.markdown(f"**Showing {len(filtered_dirs)} of {len(DIRECTORIES)} Direct Directory Links**")

    # Render directories in a clean 3-column grid with completion checkboxes
    cols = st.columns(3)
    for idx, item in enumerate(filtered_dirs):
        with cols[idx % 3]:
            with st.container(border=True):
                badge = "🔴 High" if item["priority"] == "High" else ("🟡 Medium" if item["priority"] == "Medium" else "⚪ Low")
                st.markdown(f"**{item['name']}**")
                st.caption(f"{item['category']} • {badge}")
                c_btn, c_chk = st.columns([2, 1])
                with c_btn:
                    st.link_button("Open Listing Page ↗", item["url"], use_container_width=True)
                with c_chk:
                    st.checkbox("Done", key=f"dir_done_{idx}_{item['name']}")

# ==========================================
# TAB 2: LIVE SEARCH & NAP ACCURACY AUDIT
# ==========================================
with tab2:
    st.subheader("Live Google Presence & NAP Consistency Scanner")
    st.write("Use **SerpAPI** to inspect how this business currently appears across Google Search and Maps, then let **OpenAI** flag missing directories or mismatched phone numbers/addresses.")

    audit_query = st.text_input(
        "Search Query to Audit",
        value=f"{biz_name} {biz_address}".strip() if (biz_name or biz_address) else "",
        placeholder="e.g., Palmetto Plumbing & Drain North Charleston SC"
    )

    if st.button("🔍 Scan Live Search Presence & Audit Accuracy", type="primary"):
        if not audit_query:
            st.warning("Please enter a business name and location above or in the sidebar.")
        else:
            with st.spinner("Scanning Google via SerpAPI..."):
                serp_data = search_serpapi(serp_key, audit_query, engine="google")

            if serp_data:
                kg = serp_data.get("knowledge_graph", {})
                local_results = serp_data.get("local_results", {}).get("places", []) if isinstance(serp_data.get("local_results"), dict) else serp_data.get("local_results", [])
                organic = serp_data.get("organic_results", [])

                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("### 📌 Google Knowledge Graph / Map Card")
                    if kg:
                        st.write(f"**Title:** {kg.get('title', 'N/A')}")
                        st.write(f"**Address:** {kg.get('address', 'N/A')}")
                        st.write(f"**Phone:** {kg.get('phone', 'N/A')}")
                        st.write(f"**Website:** {kg.get('website', 'N/A')}")
                        st.write(f"**Rating:** {kg.get('rating', 'N/A')} ({kg.get('review_count', '0')} reviews)")
                    elif local_results:
                        top_place = local_results[0]
                        st.write(f"**Title:** {top_place.get('title', 'N/A')}")
                        st.write(f"**Address:** {top_place.get('address', 'N/A')}")
                        st.write(f"**Phone:** {top_place.get('phone', 'N/A')}")
                        st.write(f"**Rating:** {top_place.get('rating', 'N/A')} ({top_place.get('reviews', '0')} reviews)")
                    else:
                        st.warning("No Knowledge Graph or Local Pack card detected for this exact search.")

                with col_b:
                    st.markdown("### 🌐 Top Indexed Listings & Mentions")
                    if organic:
                        for res in organic[:7]:
                            st.markdown(f"- [{res.get('title')}]({res.get('link')}) — *{res.get('displayed_link', '')}*")
                    else:
                        st.info("No organic results returned.")

                # AI NAP Accuracy Comparison
                if openai_key:
                    st.divider()
                    st.markdown("### 🤖 AI NAP Accuracy & Visibility Report")
                    with st.spinner("Comparing official sidebar NAP against live search results..."):
                        found_summary = (
                            f"Knowledge Graph: {kg}\n"
                            f"Local Pack Top Match: {local_results[0] if local_results else 'None'}\n"
                            f"Top Organic URLs: {[r.get('link') for r in organic[:8]]}"
                        )
                        audit_prompt = (
                            f"Official Client Info:\n"
                            f"Name: {biz_name}\nAddress: {biz_address}\nPhone: {biz_phone}\nWebsite: {biz_website}\n\n"
                            f"Live Search Findings:\n{found_summary}\n\n"
                            "Compare the official business info vs. what was found on Google and flag any mismatches in Name, Address, Phone, or Website. "
                            "Also list which major directories (like Yelp, BBB, Apple Maps, Facebook, YellowPages) are missing from the top search results and should be claimed next."
                        )
                        audit_report = call_openai(
                            openai_key,
                            "You are a Local SEO Citation Auditor. Be concise, practical, and highlight exact NAP discrepancies.",
                            audit_prompt
                        )
                        if audit_report:
                            st.success(audit_report)

# ==========================================
# TAB 3: AI REVIEW RESPONDER
# ==========================================
with tab3:
    st.subheader("Respond to Customer Reviews Faster & Stay On-Brand")
    st.write("Paste any customer review from Google, Yelp, Facebook, or Apple Maps to generate a natural, brand-safe response.")

    r_col1, r_col2 = st.columns([2, 1])
    with r_col1:
        customer_name = st.text_input("Customer Name (Optional)", placeholder="e.g., Sarah M.")
        review_text = st.text_area("Paste Customer Review Here", height=150, placeholder="e.g., Fast service! They arrived on time and fixed our kitchen sink leak in under an hour.")
    with r_col2:
        star_rating = st.selectbox("Star Rating", ["5 Stars ⭐⭐⭐⭐⭐", "4 Stars ⭐⭐⭐⭐", "3 Stars ⭐⭐⭐", "2 Stars ⭐⭐", "1 Star ⭐"])
        brand_tone = st.selectbox("Brand Voice / Tone", ["Warm & Grateful", "Professional & Polished", "Empathetic & Solution-Focused", "Friendly & Neighborly"])
        include_seo = st.checkbox("Subtly weave in city & service keywords", value=True)

    if st.button("✍️ Generate On-Brand Review Reply", type="primary"):
        if not review_text.strip():
            st.warning("Please paste a customer review first.")
        else:
            with st.spinner("Writing response..."):
                rev_prompt = (
                    f"Business Name: {biz_name or 'Our Business'}\n"
                    f"Industry: {biz_category}\n"
                    f"Location: {biz_address}\n"
                    f"Customer Name: {customer_name or 'Valued Customer'}\n"
                    f"Star Rating: {star_rating}\n"
                    f"Tone: {brand_tone}\n"
                    f"Include Local SEO Keywords: {'Yes, naturally mention the service/city without sounding robotic' if include_seo else 'No'}\n\n"
                    f"Customer Review:\n{review_text}\n\n"
                    "Write 2 distinct reply options (one short & punchy, one slightly more detailed) ready to copy and paste."
                )
                reply_output = call_openai(
                    openai_key,
                    "You are a customer reputation manager writing authentic, human-sounding replies to online business reviews.",
                    rev_prompt
                )
                if reply_output:
                    st.markdown(reply_output)

# ==========================================
# TAB 4: LOCALIZED SOCIAL & AI POSTS
# ==========================================
with tab4:
    st.subheader("Create Localized Social Posts Without the Time Sink")
    st.write("Generate ready-to-publish posts tailored for **Google Business Profile, Facebook, X (Twitter), Instagram, and Nextdoor**.")

    s_col1, s_col2 = st.columns(2)
    with s_col1:
        platforms = st.multiselect(
            "Select Platforms",
            ["Google Business Profile Update", "Facebook", "X (Twitter)", "Instagram", "Nextdoor", "LinkedIn"],
            default=["Google Business Profile Update", "Facebook", "X (Twitter)"]
        )
        post_goal = st.selectbox(
            "Post Goal / Angle",
            [
                "Spotlight a Core Service",
                "Seasonal Tip / Local Advice",
                "Special Offer or Free Estimate",
                "Customer Trust & Community Shoutout",
                "FAQ Answer (Helps AI Search Engines Recommend You)"
            ]
        )
    with s_col2:
        local_landmark = st.text_input("Neighborhood, City, or Local Hook", placeholder="e.g., Park Circle in North Charleston, SC")
        promo_details = st.text_area("Specific Topic, Offer, or Details (Optional)", height=100, placeholder="e.g., $50 off water heater tune-ups before winter hits.")

    if st.button("🚀 Generate Localized Social Posts", type="primary"):
        if not platforms:
            st.warning("Select at least one platform.")
        else:
            with st.spinner("Creating localized social content..."):
                social_prompt = (
                    f"Business Name: {biz_name or 'Local Business'}\n"
                    f"Industry: {biz_category}\n"
                    f"Phone: {biz_phone}\n"
                    f"Website: {biz_website}\n"
                    f"Services: {biz_services}\n"
                    f"Local Neighborhood/City Hook: {local_landmark or biz_address}\n"
                    f"Post Goal: {post_goal}\n"
                    f"Extra Details: {promo_details}\n"
                    f"Platforms Requested: {', '.join(platforms)}\n\n"
                    "Write a tailored, engaging post for EACH selected platform. "
                    "Follow platform best practices (e.g., under 280 characters for X/Twitter, clear call-to-action for Google Business Profile, "
                    "community-friendly tone for Nextdoor/Facebook, relevant local hashtags). Separate each platform clearly."
                )
                social_output = call_openai(
                    openai_key,
                    "You are a Local Social Media & SEO Copywriter who creates hyper-local posts that build community trust and improve local search visibility.",
                    social_prompt
                )
                if social_output:
                    st.markdown(social_output)
