import streamlit as st
from openai import OpenAI
import requests
import json

st.set_page_config(
    page_title="Local SEO Command Center & Directory Launcher",
    page_icon="📍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- SESSION STATE INITIALIZATION ---
DEFAULT_STATE = {
    "openai_key": "",
    "serpapi_key": "",
    "biz_name": "",
    "biz_category": "Plumber / Home Services",
    "biz_address": "",
    "biz_city_state_zip": "",
    "biz_phone": "",
    "biz_website": "",
    "biz_email": "",
    "biz_hours": "Mon-Fri 8:00 AM - 6:00 PM, Sat 9:00 AM - 2:00 PM, Sun Closed",
    "biz_desc": "",
    "biz_keywords": "",
    "dir_search": "",
    "dir_cat_filter": "All Categories",
    "dir_prio_filter": "All Priorities",
    "ai_dir_plan": "",
    "audit_results": None,
    "audit_ai_report": "",
    "review_author": "",
    "review_rating": "5 Stars",
    "review_tone": "Warm & Grateful",
    "review_text": "",
    "review_replies": "",
    "social_platform": "Google Business Profile",
    "social_topic": "",
    "social_cta": "Call Now",
    "social_tone": "Friendly & Local",
    "social_posts": ""
}

for key, val in DEFAULT_STATE.items():
    if key not in st.session_state:
        st.session_state[key] = val

def clear_all_session_data():
    saved_openai = st.session_state.get("openai_key", "")
    saved_serp = st.session_state.get("serpapi_key", "")
    keys_to_clear = list(st.session_state.keys())
    for k in keys_to_clear:
        del st.session_state[k]
    for key, val in DEFAULT_STATE.items():
        st.session_state[key] = val
    st.session_state["openai_key"] = saved_openai
    st.session_state["serpapi_key"] = saved_serp

def clear_entire_session_including_keys():
    keys_to_clear = list(st.session_state.keys())
    for k in keys_to_clear:
        del st.session_state[k]
    for key, val in DEFAULT_STATE.items():
        st.session_state[key] = val

def clear_directory_checks():
    for k in list(st.session_state.keys()):
        if k.startswith("dir_done_"):
            st.session_state[k] = False
    st.session_state["ai_dir_plan"] = ""

def clear_audit_session():
    st.session_state["audit_results"] = None
    st.session_state["audit_ai_report"] = ""

def clear_review_session():
    st.session_state["review_author"] = ""
    st.session_state["review_rating"] = "5 Stars"
    st.session_state["review_tone"] = "Warm & Grateful"
    st.session_state["review_text"] = ""
    st.session_state["review_replies"] = ""

def clear_social_session():
    st.session_state["social_platform"] = "Google Business Profile"
    st.session_state["social_topic"] = ""
    st.session_state["social_cta"] = "Call Now"
    st.session_state["social_tone"] = "Friendly & Local"
    st.session_state["social_posts"] = ""

# --- 108 DIRECTORIES DATABASE ---
DIRECTORIES = [
    # Core Search & Maps (Tier 1)
    {"name": "Google Business Profile", "cat": "Search & Maps", "prio": "Tier 1 - Essential", "url": "https://business.google.com/create"},
    {"name": "Apple Business Connect (Apple Maps)", "cat": "Search & Maps", "prio": "Tier 1 - Essential", "url": "https://businessconnect.apple.com/"},
    {"name": "Bing Places for Business", "cat": "Search & Maps", "prio": "Tier 1 - Essential", "url": "https://www.bingplaces.com/"},
    {"name": "Yahoo Local (via Yext / Direct)", "cat": "Search & Maps", "prio": "Tier 1 - Essential", "url": "https://www.yext.com/pl/yahoo-claims/index.html"},
    {"name": "DuckDuckGo (via Apple Maps & Yelp)", "cat": "Search & Maps", "prio": "Tier 1 - Essential", "url": "https://duckduckgo.com/duckduckgo-help-pages/results/sources/"},
    {"name": "Waze Local / Waze Map Editor", "cat": "Search & Maps", "prio": "Tier 2 - High Impact", "url": "https://www.waze.com/editor"},
    {"name": "HERE WeGo Map Creator", "cat": "Search & Maps", "prio": "Tier 2 - High Impact", "url": "https://mapcreator.here.com/"},
    {"name": "TomTom MapShare Reporter", "cat": "Search & Maps", "prio": "Tier 2 - High Impact", "url": "https://www.tomtom.com/mapshare/tools/"},
    {"name": "OpenStreetMap", "cat": "Search & Maps", "prio": "Tier 2 - High Impact", "url": "https://www.openstreetmap.org/"},
    {"name": "MapQuest Business", "cat": "Search & Maps", "prio": "Tier 2 - High Impact", "url": "https://www.mapquest.com/"},

    # Major Social & Community Platforms
    {"name": "Facebook Business Page", "cat": "Social & Community", "prio": "Tier 1 - Essential", "url": "https://www.facebook.com/pages/create"},
    {"name": "Instagram Professional Account", "cat": "Social & Community", "prio": "Tier 1 - Essential", "url": "https://business.instagram.com/"},
    {"name": "X (Twitter) Business Profile", "cat": "Social & Community", "prio": "Tier 1 - Essential", "url": "https://business.x.com/"},
    {"name": "LinkedIn Company Page", "cat": "Social & Community", "prio": "Tier 1 - Essential", "url": "https://www.linkedin.com/company/setup/new/"},
    {"name": "Nextdoor Business Page", "cat": "Social & Community", "prio": "Tier 1 - Essential", "url": "https://business.nextdoor.com/"},
    {"name": "YouTube Brand Channel", "cat": "Social & Community", "prio": "Tier 2 - High Impact", "url": "https://www.youtube.com/channel_switcher"},
    {"name": "Pinterest Business", "cat": "Social & Community", "prio": "Tier 2 - High Impact", "url": "https://www.pinterest.com/business/create/"},
    {"name": "TikTok Business Account", "cat": "Social & Community", "prio": "Tier 2 - High Impact", "url": "https://www.tiktok.com/business/"},
    {"name": "Threads Profile", "cat": "Social & Community", "prio": "Tier 3 - Supplemental", "url": "https://www.threads.net/"},
    {"name": "Reddit Community / Profile", "cat": "Social & Community", "prio": "Tier 3 - Supplemental", "url": "https://www.reddit.com/"},

    # Primary Data Aggregators (Feed 100s of Sites & AI)
    {"name": "Data Axle (Infogroup) Local Listings", "cat": "Data Aggregators", "prio": "Tier 1 - Essential", "url": "https://www.data-axle.com/our-data/local-business-listings/"},
    {"name": "Neustar Localeze", "cat": "Data Aggregators", "prio": "Tier 1 - Essential", "url": "https://www.neustarlocaleze.biz/manage/"},
    {"name": "Foursquare City Guide / Places", "cat": "Data Aggregators", "prio": "Tier 1 - Essential", "url": "https://foursquare.com/add-place"},
    {"name": "Acxiom My Business Listing Manager", "cat": "Data Aggregators", "prio": "Tier 2 - High Impact", "url": "https://www.acxiom.com/"},
    {"name": "D&B (Dun & Bradstreet) D-U-N-S Lookup", "cat": "Data Aggregators", "prio": "Tier 2 - High Impact", "url": "https://www.dnb.com/duns/get-a-duns.html"},

    # General & National Business Directories
    {"name": "Yelp for Business", "cat": "General Directories", "prio": "Tier 1 - Essential", "url": "https://biz.yelp.com/claim"},
    {"name": "Better Business Bureau (BBB)", "cat": "General Directories", "prio": "Tier 1 - Essential", "url": "https://www.bbb.org/get-listed"},
    {"name": "YellowPages (YP.com)", "cat": "General Directories", "prio": "Tier 1 - Essential", "url": "https://adsolutions.yp.com/free-listing"},
    {"name": "Superpages", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.superpages.com/"},
    {"name": "DexKnows", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.dexknows.com/"},
    {"name": "Manta", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.manta.com/claim"},
    {"name": "MerchantCircle", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.merchantcircle.com/signup"},
    {"name": "Citysearch", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "http://www.citysearch.com/"},
    {"name": "Local.com", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.local.com/"},
    {"name": "Whitepages", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.whitepages.com/"},
    {"name": "ChamberofCommerce.com", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.chamberofcommerce.com/add-business"},
    {"name": "Alignable Small Business Network", "cat": "General Directories", "prio": "Tier 2 - High Impact", "url": "https://www.alignable.com/"},
    {"name": "Hotfrog US", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.hotfrog.com/add-a-business"},
    {"name": "Brownbook.net", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.brownbook.net/"},
    {"name": "Cylex US", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.cylex.us.com/"},
    {"name": "eLocal", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.elocal.com/"},
    {"name": "EZLocal", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://ezlocal.com/"},
    {"name": "ShowMeLocal", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.showmelocal.com/"},
    {"name": "iBegin", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.ibegin.com/"},
    {"name": "Tupalo", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://tupalo.com/"},
    {"name": "USCity.net", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://uscity.net/"},
    {"name": "YellowBot", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.yellowbot.com/"},
    {"name": "n49", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.n49.com/"},
    {"name": "2findlocal", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.2findlocal.com/"},
    {"name": "Spoke", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.spoke.com/"},
    {"name": "Fyple", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.fyple.com/"},
    {"name": "Yalwa", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.yalwa.com/"},
    {"name": "WhereTo", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.whereto.com/"},
    {"name": "BizJournals Local", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.bizjournals.com/"},
    {"name": "Judy's Book", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.judysbook.com/"},
    {"name": "Kudzu", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.kudzu.com/"},
    {"name": "Insider Pages", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "http://www.insiderpages.com/"},
    {"name": "MyLocalServices", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.mylocalservices.com/"},
    {"name": "FindUsHere", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.findushere.com/"},
    {"name": "GoLocal247", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.golocal247.com/"},
    {"name": "Infobel USA", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.infobel.com/en/usa"},
    {"name": "Kompass USA", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://us.kompass.com/"},
    {"name": "Opendi US", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.opendi.us/"},
    {"name": "TownPlanner", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.townplanner.com/"},
    {"name": "Ailoq", "cat": "General Directories", "prio": "Tier 3 - Supplemental", "url": "https://www.ailoq.com/"},

    # Home Services & Contractors
    {"name": "Angi (formerly Angie's List)", "cat": "Home Services & Trade", "prio": "Tier 1 - Essential", "url": "https://office.angi.com/"},
    {"name": "HomeAdvisor", "cat": "Home Services & Trade", "prio": "Tier 1 - Essential", "url": "https://pro.homeadvisor.com/"},
    {"name": "Thumbtack Pro", "cat": "Home Services & Trade", "prio": "Tier 1 - Essential", "url": "https://www.thumbtack.com/pro/"},
    {"name": "Houzz Pro", "cat": "Home Services & Trade", "prio": "Tier 2 - High Impact", "url": "https://www.houzz.com/pro"},
    {"name": "Porch", "cat": "Home Services & Trade", "prio": "Tier 2 - High Impact", "url": "https://pro.porch.com/"},
    {"name": "Bark.com", "cat": "Home Services & Trade", "prio": "Tier 2 - High Impact", "url": "https://www.bark.com/en/us/sellers/create/"},
    {"name": "BuildZoom", "cat": "Home Services & Trade", "prio": "Tier 2 - High Impact", "url": "https://www.buildzoom.com/"},
    {"name": "Networx", "cat": "Home Services & Trade", "prio": "Tier 3 - Supplemental", "url": "https://www.networx.com/"},
    {"name": "CraftJack", "cat": "Home Services & Trade", "prio": "Tier 3 - Supplemental", "url": "https://craftjack.com/"},
    {"name": "RedBeacon", "cat": "Home Services & Trade", "prio": "Tier 3 - Supplemental", "url": "https://www.redbeacon.com/"},

    # Restaurants, Hospitality & Travel
    {"name": "TripAdvisor Owners", "cat": "Hospitality & Dining", "prio": "Tier 1 - Essential", "url": "https://www.tripadvisor.com/Owners"},
    {"name": "OpenTable for Restaurants", "cat": "Hospitality & Dining", "prio": "Tier 2 - High Impact", "url": "https://restaurant.opentable.com/"},
    {"name": "Zomato / UrbanSpoon", "cat": "Hospitality & Dining", "prio": "Tier 3 - Supplemental", "url": "https://www.zomato.com/"},
    {"name": "MenuPix", "cat": "Hospitality & Dining", "prio": "Tier 3 - Supplemental", "url": "https://www.menupix.com/"},
    {"name": "Allmenus", "cat": "Hospitality & Dining", "prio": "Tier 3 - Supplemental", "url": "https://www.allmenus.com/"},
    {"name": "Expedia Partner Central", "cat": "Hospitality & Dining", "prio": "Tier 2 - High Impact", "url": "https://www.expediapartnercentral.com/"},
    {"name": "Booking.com Partner Hub", "cat": "Hospitality & Dining", "prio": "Tier 2 - High Impact", "url": "https://join.booking.com/"},

    # Healthcare & Medical
    {"name": "Healthgrades", "cat": "Healthcare & Medical", "prio": "Tier 1 - Essential", "url": "https://update.healthgrades.com/"},
    {"name": "Zocdoc", "cat": "Healthcare & Medical", "prio": "Tier 1 - Essential", "url": "https://www.zocdoc.com/join"},
    {"name": "WebMD Physician Directory", "cat": "Healthcare & Medical", "prio": "Tier 2 - High Impact", "url": "https://doctor.webmd.com/"},
    {"name": "Vitals", "cat": "Healthcare & Medical", "prio": "Tier 2 - High Impact", "url": "https://www.vitals.com/"},
    {"name": "RateMDs", "cat": "Healthcare & Medical", "prio": "Tier 3 - Supplemental", "url": "https://www.ratemds.com/"},
    {"name": "Wellness.com", "cat": "Healthcare & Medical", "prio": "Tier 3 - Supplemental", "url": "https://www.wellness.com/"},

    # Legal & Financial
    {"name": "Avvo Legal Directory", "cat": "Legal & Financial", "prio": "Tier 1 - Essential", "url": "https://www.avvo.com/for-lawyers"},
    {"name": "FindLaw", "cat": "Legal & Financial", "prio": "Tier 1 - Essential", "url": "https://www.findlaw.com/"},
    {"name": "Justia Lawyer Directory", "cat": "Legal & Financial", "prio": "Tier 2 - High Impact", "url": "https://www.justia.com/lawyers"},
    {"name": "Martindale-Hubbell", "cat": "Legal & Financial", "prio": "Tier 2 - High Impact", "url": "https://www.martindale.com/"},
    {"name": "Nolo", "cat": "Legal & Financial", "prio": "Tier 3 - Supplemental", "url": "https://www.nolo.com/"},
    {"name": "Lawyers.com", "cat": "Legal & Financial", "prio": "Tier 3 - Supplemental", "url": "https://www.lawyers.com/"},

    # Real Estate & Automotive
    {"name": "Zillow Agent / Premier Profile", "cat": "Real Estate & Auto", "prio": "Tier 1 - Essential", "url": "https://www.zillow.com/agent-finder/"},
    {"name": "Realtor.com", "cat": "Real Estate & Auto", "prio": "Tier 1 - Essential", "url": "https://www.realtor.com/"},
    {"name": "Trulia", "cat": "Real Estate & Auto", "prio": "Tier 2 - High Impact", "url": "https://www.trulia.com/"},
    {"name": "Apartments.com", "cat": "Real Estate & Auto", "prio": "Tier 2 - High Impact", "url": "https://www.apartments.com/add-property/"},
    {"name": "Cars.com Dealer Portal", "cat": "Real Estate & Auto", "prio": "Tier 2 - High Impact", "url": "https://www.cars.com/"},
    {"name": "Carfax", "cat": "Real Estate & Auto", "prio": "Tier 2 - High Impact", "url": "https://www.carfax.com/"},
    {"name": "RepairPal", "cat": "Real Estate & Auto", "prio": "Tier 2 - High Impact", "url": "https://repairpal.com/shops"},
    {"name": "Edmunds", "cat": "Real Estate & Auto", "prio": "Tier 3 - Supplemental", "url": "https://www.edmunds.com/"},

    # Reviews, Trust & AI Discovery Signals
    {"name": "Trustpilot Business", "cat": "Reviews & Trust", "prio": "Tier 1 - Essential", "url": "https://business.trustpilot.com/signup"},
    {"name": "Birdeye Business Directory", "cat": "Reviews & Trust", "prio": "Tier 2 - High Impact", "url": "https://birdeye.com/"},
    {"name": "Sitejabber", "cat": "Reviews & Trust", "prio": "Tier 3 - Supplemental", "url": "https://www.sitejabber.com/business"},
    {"name": "G2 (for B2B / Software)", "cat": "Reviews & Trust", "prio": "Tier 3 - Supplemental", "url": "https://sell.g2.com/"},
    {"name": "Capterra (for B2B / Software)", "cat": "Reviews & Trust", "prio": "Tier 3 - Supplemental", "url": "https://www.capterra.com/vendors/sign-up"},
    {"name": "Glassdoor Employer Profile", "cat": "Reviews & Trust", "prio": "Tier 3 - Supplemental", "url": "https://www.glassdoor.com/employers/"}
]

# --- SIDEBAR: API KEYS, CLIENT PROFILE & SESSION CLEAR CONTROLS ---
with st.sidebar:
    st.title("⚙️ Control Panel")
    
    with st.expander("🔑 API Keys (Required for AI & Audit)", expanded=True):
        st.text_input("OpenAI API Key", type="password", key="openai_key", placeholder="sk-...")
        st.text_input("SerpAPI Key", type="password", key="serpapi_key", placeholder="Enter SerpAPI key...")
        st.caption("Keys stay strictly in your current browser session.")

    st.divider()
    st.subheader("🏢 Client NAP Profile")
    st.caption("Enter exact Name, Address, and Phone (NAP) to keep every directory 100% consistent.")

    st.text_input("Business Name *", key="biz_name", placeholder="e.g., Palmetto Plumbing Pros")
    st.selectbox(
        "Business Industry / Category",
        [
            "Plumber / Home Services",
            "Restaurant / Cafe / Bar",
            "Healthcare / Dental / Clinic",
            "Law Firm / Financial Advisor",
            "Real Estate / Property Management",
            "Automotive Repair / Dealer",
            "Retail / Local Shop",
            "B2B / Agency / Consulting",
            "Other Local Business"
        ],
        key="biz_category"
    )
    st.text_input("Street Address *", key="biz_address", placeholder="e.g., 123 King Street, Suite 200")
    st.text_input("City, State, ZIP *", key="biz_city_state_zip", placeholder="e.g., North Charleston, SC 29405")
    st.text_input("Main Phone Number *", key="biz_phone", placeholder="e.g., (843) 555-0199")
    st.text_input("Website URL *", key="biz_website", placeholder="e.g., https://palmettoplumbingpros.com")
    st.text_input("Public Business Email", key="biz_email", placeholder="e.g., info@palmettoplumbingpros.com")
    st.text_input("Business Hours", key="biz_hours")
    st.text_area("Short Business Description", key="biz_desc", height=85, placeholder="Briefly describe what the business does and the neighborhoods served...")
    st.text_input("Target Local Keywords", key="biz_keywords", placeholder="e.g., emergency plumber, water heater repair, North Charleston")

    st.divider()
    st.subheader("🧹 Session Cleanup")
    st.caption("Finished with a client? Reset fields cleanly.")
    col_clr1, col_clr2 = st.columns(2)
    with col_clr1:
        st.button(
            "Clear Client Data",
            on_click=clear_all_session_data,
            use_container_width=True,
            help="Clears all business info, audit results, reviews, social posts, and checkmarks while keeping your API keys."
        )
    with col_clr2:
        st.button(
            "Reset Everything",
            on_click=clear_entire_session_including_keys,
            use_container_width=True,
            help="Wipes all fields AND removes your OpenAI & SerpAPI keys from this session."
        )

# --- MAIN HEADER ---
st.title("📍 Local SEO Command Center & 100+ Directory Launcher")
st.markdown(
    "Keep business info accurate everywhere customers search, audit live Google visibility, "
    "respond to reviews on-brand, and generate localized social posts from one dashboard."
)

# --- TABS ---
tab1, tab2, tab3, tab4 = st.tabs([
    f"🚀 100+ Directory Launcher ({len(DIRECTORIES)})",
    "🔍 Live Search & NAP Audit",
    "⭐ AI Review Responder",
    "📣 Localized Social & AI Posts"
])

# ==============================================================================
# TAB 1: 100+ DIRECTORY LAUNCHER
# ==============================================================================
with tab1:
    top_col1, top_col2 = st.columns([4, 1])
    with top_col1:
        st.subheader("Direct Submission Links to 108 Search Engines, Maps, Socials & Directories")
        st.caption("Copy the standardized NAP block below, click any direct link to open the listing portal, and check off completed sites.")
    with top_col2:
        st.button("🧹 Clear Directory Session", on_click=clear_directory_checks, use_container_width=True)

    # Quick-Copy NAP Box
    if st.session_state["biz_name"] or st.session_state["biz_address"] or st.session_state["biz_phone"]:
        nap_block = (
            f"Business Name: {st.session_state['biz_name']}\n"
            f"Category: {st.session_state['biz_category']}\n"
            f"Address: {st.session_state['biz_address']}, {st.session_state['biz_city_state_zip']}\n"
            f"Phone: {st.session_state['biz_phone']}\n"
            f"Website: {st.session_state['biz_website']}\n"
            f"Email: {st.session_state['biz_email']}\n"
            f"Hours: {st.session_state['biz_hours']}\n"
            f"Description: {st.session_state['biz_desc']}"
        )
        with st.expander("📋 Quick-Copy Standardized NAP Block (Click copy icon in top-right of code box)", expanded=True):
            st.code(nap_block, language="text")
    else:
        st.info("👈 Fill in the **Client NAP Profile** in the left sidebar to generate a 1-click copyable NAP block here.")

    # AI Prioritization Button
    if st.button("🤖 Ask AI to Rank Top Directories for This Client"):
        if not st.session_state["openai_key"]:
            st.error("Please enter your OpenAI API Key in the left sidebar first.")
        elif not st.session_state["biz_name"]:
            st.warning("Please enter at least a Business Name and Industry in the sidebar.")
        else:
            with st.spinner("Analyzing industry and location to prioritize directories..."):
                try:
                    client = OpenAI(api_key=st.session_state["openai_key"])
                    dir_names = [f"{d['name']} ({d['cat']})" for d in DIRECTORIES]
                    prompt = (
                        f"You are a Local SEO strategist. Given this business:\n"
                        f"Name: {st.session_state['biz_name']}\n"
                        f"Industry: {st.session_state['biz_category']}\n"
                        f"Location: {st.session_state['biz_city_state_zip']}\n"
                        f"Keywords: {st.session_state['biz_keywords']}\n\n"
                        f"From this list of directories: {', '.join(dir_names)}\n\n"
                        f"Pick the TOP 15 highest-impact directories for this specific business to get found quickly on Google, Apple Maps, social media, and AI search tools. "
                        f"Explain briefly why each matters and give a 3-step submission checklist."
                    )
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.4
                    )
                    st.session_state["ai_dir_plan"] = response.choices[0].message.content
                except Exception as e:
                    st.error(f"OpenAI Error: {e}")

    if st.session_state["ai_dir_plan"]:
        with st.expander("✨ AI Custom Directory Priority Plan", expanded=True):
            st.markdown(st.session_state["ai_dir_plan"])

    st.divider()

    # Filters
    f_col1, f_col2, f_col3 = st.columns([2, 1.5, 1.5])
    with f_col1:
        st.text_input("🔎 Search Directory by Name", key="dir_search", placeholder="e.g., Apple, Yelp, BBB, Angi...")
    with f_col2:
        categories = ["All Categories"] + sorted(list(set(d["cat"] for d in DIRECTORIES)))
        st.selectbox("Filter by Category", categories, key="dir_cat_filter")
    with f_col3:
        priorities = ["All Priorities", "Tier 1 - Essential", "Tier 2 - High Impact", "Tier 3 - Supplemental"]
        st.selectbox("Filter by Priority Tier", priorities, key="dir_prio_filter")

    filtered_dirs = [
        d for d in DIRECTORIES
        if (st.session_state["dir_cat_filter"] == "All Categories" or d["cat"] == st.session_state["dir_cat_filter"])
        and (st.session_state["dir_prio_filter"] == "All Priorities" or d["prio"] == st.session_state["dir_prio_filter"])
        and (st.session_state["dir_search"].lower() in d["name"].lower())
    ]

    completed_count = sum(1 for i in range(len(DIRECTORIES)) if st.session_state.get(f"dir_done_{i}", False))
    st.progress(completed_count / len(DIRECTORIES), text=f"Session Progress: {completed_count} of {len(DIRECTORIES)} directories checked off | Showing {len(filtered_dirs)} matching links")

    # Render Directory Grid
    for idx, d in enumerate(DIRECTORIES):
        if d not in filtered_dirs:
            continue
        c1, c2, c3, c4 = st.columns([0.6, 3.2, 2.2, 2.0])
        with c1:
            st.checkbox("Done", key=f"dir_done_{idx}", label_visibility="collapsed")
        with c2:
            st.markdown(f"**{d['name']}**")
        with c3:
            st.caption(f"{d['cat']} • {d['prio']}")
        with c4:
            st.link_button("Open Listing Portal ↗", d["url"], use_container_width=True)

# ==============================================================================
# TAB 2: LIVE SEARCH & NAP ACCURACY AUDIT (SerpAPI + OpenAI)
# ==============================================================================
with tab2:
    a_col1, a_col2 = st.columns([4, 1])
    with a_col1:
        st.subheader("Live Google Search, Maps & Citation Audit")
        st.caption("Uses SerpAPI to inspect live Google Search & Local Map Pack data, then uses OpenAI to flag NAP mismatches.")
    with a_col2:
        st.button("🧹 Clear Audit Session", on_click=clear_audit_session, use_container_width=True)

    if st.button("🔍 Run Live Google & Maps Visibility Audit", type="primary"):
        if not st.session_state["serpapi_key"]:
            st.error("Please enter your SerpAPI Key in the left sidebar.")
        elif not st.session_state["biz_name"]:
            st.warning("Please enter the Business Name in the left sidebar.")
        else:
            with st.spinner("Scanning Google Search & Google Maps via SerpAPI..."):
                try:
                    query = f"{st.session_state['biz_name']} {st.session_state['biz_city_state_zip']}".strip()
                    params = {
                        "engine": "google",
                        "q": query,
                        "api_key": st.session_state["serpapi_key"],
                        "num": 10
                    }
                    res = requests.get("https://serpapi.com/search", params=params, timeout=20)
                    data = res.json()
                    if "error" in data:
                        st.error(f"SerpAPI Error: {data['error']}")
                    else:
                        st.session_state["audit_results"] = data

                        if st.session_state["openai_key"]:
                            client = OpenAI(api_key=st.session_state["openai_key"])
                            kg = data.get("knowledge_graph", {})
                            local_res = data.get("local_results", {})
                            organic = [
                                {"title": r.get("title"), "link": r.get("link"), "snippet": r.get("snippet")}
                                for r in data.get("organic_results", [])[:8]
                            ]
                            audit_prompt = (
                                f"Compare the official business info vs. what was found on Google Search/Maps and flag any mismatches or missing citations:\n\n"
                                f"OFFICIAL CLIENT NAP:\n"
                                f"Name: {st.session_state['biz_name']}\n"
                                f"Address: {st.session_state['biz_address']}, {st.session_state['biz_city_state_zip']}\n"
                                f"Phone: {st.session_state['biz_phone']}\n"
                                f"Website: {st.session_state['biz_website']}\n"
                                f"Hours: {st.session_state['biz_hours']}\n\n"
                                f"LIVE GOOGLE KNOWLEDGE GRAPH DATA:\n{json.dumps(kg, indent=2)[:2000]}\n\n"
                                f"LIVE LOCAL PACK DATA:\n{json.dumps(local_res, indent=2)[:2000]}\n\n"
                                f"TOP ORGANIC LISTINGS FOUND:\n{json.dumps(organic, indent=2)[:2000]}\n\n"
                                f"Provide: 1) NAP Accuracy Check (matches vs mismatches), 2) Which major directories already appear in top results, and 3) Immediate next steps to fix inconsistencies."
                            )
                            ai_res = client.chat.completions.create(
                                model="gpt-4o-mini",
                                messages=[{"role": "user", "content": audit_prompt}],
                                temperature=0.3
                            )
                            st.session_state["audit_ai_report"] = ai_res.choices[0].message.content
                except Exception as e:
                    st.error(f"Audit failed: {e}")

    if st.session_state["audit_ai_report"]:
        st.markdown("### 🤖 AI NAP Accuracy & Visibility Report")
        st.markdown(st.session_state["audit_ai_report"])
        st.divider()

    if st.session_state["audit_results"]:
        raw = st.session_state["audit_results"]
        col_kg, col_org = st.columns(2)
        with col_kg:
            st.markdown("#### 📍 Google Knowledge Graph / Map Profile Found")
            kg = raw.get("knowledge_graph")
            if kg:
                st.write(f"**Title:** {kg.get('title', 'N/A')}")
                st.write(f"**Type:** {kg.get('type', 'N/A')}")
                st.write(f"**Address:** {kg.get('address', 'N/A')}")
                st.write(f"**Phone:** {kg.get('phone', 'N/A')}")
                st.write(f"**Website:** {kg.get('website', 'N/A')}")
                st.write(f"**Rating:** {kg.get('rating', 'N/A')} ({kg.get('review_count', 0)} reviews)")
            else:
                st.warning("No direct Knowledge Graph card appeared for this exact search query.")

        with col_org:
            st.markdown("#### 🌐 Top Live Search & Directory Mentions")
            for item in raw.get("organic_results", [])[:7]:
                st.markdown(f"- **[{item.get('title')}]({item.get('link')})**  \n  _{item.get('snippet', '')}_")

# ==============================================================================
# TAB 3: AI REVIEW RESPONDER
# ==============================================================================
with tab3:
    r_col1, r_col2 = st.columns([4, 1])
    with r_col1:
        st.subheader("AI Customer Review Responder")
        st.caption("Generate fast, empathetic, on-brand review replies that naturally reinforce local SEO keywords.")
    with r_col2:
        st.button("🧹 Clear Review Session", on_click=clear_review_session, use_container_width=True)

    rc1, rc2, rc3 = st.columns(3)
    with rc1:
        st.text_input("Reviewer Name", key="review_author", placeholder="e.g., Sarah M.")
    with rc2:
        st.selectbox("Star Rating", ["5 Stars", "4 Stars", "3 Stars", "2 Stars", "1 Star"], key="review_rating")
    with rc3:
        st.selectbox(
            "Brand Voice / Tone",
            ["Warm & Grateful", "Professional & Concise", "Empathetic & Service-Recovery", "Friendly & Neighborly"],
            key="review_tone"
        )

    st.text_area("Paste Customer Review Here *", key="review_text", height=120, placeholder="Paste the review from Google, Yelp, Facebook, or Angi...")

    if st.button("✨ Generate On-Brand Review Replies", type="primary"):
        if not st.session_state["openai_key"]:
            st.error("Please enter your OpenAI API Key in the left sidebar.")
        elif not st.session_state["review_text"].strip():
            st.warning("Please paste a customer review first.")
        else:
            with st.spinner("Writing on-brand review responses..."):
                try:
                    client = OpenAI(api_key=st.session_state["openai_key"])
                    rev_prompt = (
                        f"Write 2 distinct, ready-to-post customer review responses for this local business:\n"
                        f"Business Name: {st.session_state['biz_name'] or 'Our Business'}\n"
                        f"City/Area: {st.session_state['biz_city_state_zip']}\n"
                        f"Industry: {st.session_state['biz_category']}\n"
                        f"Keywords (weave in naturally ONLY if appropriate): {st.session_state['biz_keywords']}\n\n"
                        f"Reviewer Name: {st.session_state['review_author'] or 'Valued Customer'}\n"
                        f"Rating: {st.session_state['review_rating']}\n"
                        f"Desired Tone: {st.session_state['review_tone']}\n"
                        f"Review Text: \"{st.session_state['review_text']}\"\n\n"
                        f"Rules: Sound genuinely human, thank them by name, avoid robotic fluff, and if it is a 1-3 star review, calmly invite them to contact {st.session_state['biz_phone'] or 'our team'} offline to make things right."
                    )
                    res = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": rev_prompt}],
                        temperature=0.6
                    )
                    st.session_state["review_replies"] = res.choices[0].message.content
                except Exception as e:
                    st.error(f"OpenAI Error: {e}")

    if st.session_state["review_replies"]:
        st.markdown("### 📝 Ready-to-Post Replies")
        st.markdown(st.session_state["review_replies"])

# ==============================================================================
# TAB 4: LOCALIZED SOCIAL & AI POST GENERATOR
# ==============================================================================
with tab4:
    s_col1, s_col2 = st.columns([4, 1])
    with s_col1:
        st.subheader("Localized Social & Google Business Post Generator")
        st.caption("Create hyper-local updates tailored to Google Business Profile, Facebook, X, Instagram, and Nextdoor.")
    with s_col2:
        st.button("🧹 Clear Social Session", on_click=clear_social_session, use_container_width=True)

    sc1, sc2, sc3 = st.columns(3)
    with sc1:
        st.selectbox(
            "Target Platform",
            [
                "Google Business Profile (Update / Offer)",
                "Facebook Business Page",
                "X (Twitter)",
                "Instagram (Caption + Local Hashtags)",
                "Nextdoor Neighborhood Post",
                "LinkedIn Company Update",
                "All Platforms Bundle (GBP + Facebook + X)"
            ],
            key="social_platform"
        )
    with sc2:
        st.selectbox(
            "Call to Action (CTA)",
            ["Call Now", "Book Online", "Learn More", "Visit Us Today", "Get a Free Quote", "Claim Offer"],
            key="social_cta"
        )
    with sc3:
        st.selectbox(
            "Post Style / Tone",
            ["Friendly & Local", "Helpful Tip / Educational", "Urgent / Seasonal Promo", "Trust & Customer Spotlight"],
            key="social_tone"
        )

    st.text_input(
        "What is this post about? (Offer, seasonal tip, completed local project, event, etc.) *",
        key="social_topic",
        placeholder="e.g., Spring AC tune-up special for homeowners in North Charleston & Summerville"
    )

    if st.button("🚀 Generate Localized Social Posts", type="primary"):
        if not st.session_state["openai_key"]:
            st.error("Please enter your OpenAI API Key in the left sidebar.")
        elif not st.session_state["social_topic"].strip():
            st.warning("Please enter a post topic or promotion first.")
        else:
            with st.spinner("Crafting localized social content..."):
                try:
                    client = OpenAI(api_key=st.session_state["openai_key"])
                    soc_prompt = (
                        f"Create 3 high-converting, localized social media post variations for this business:\n"
                        f"Business Name: {st.session_state['biz_name'] or 'Local Business'}\n"
                        f"Industry: {st.session_state['biz_category']}\n"
                        f"Location / Service Area: {st.session_state['biz_city_state_zip']}\n"
                        f"Phone: {st.session_state['biz_phone']}\n"
                        f"Website: {st.session_state['biz_website']}\n"
                        f"Local Keywords: {st.session_state['biz_keywords']}\n\n"
                        f"Target Platform: {st.session_state['social_platform']}\n"
                        f"Topic / Offer: {st.session_state['social_topic']}\n"
                        f"Call to Action: {st.session_state['social_cta']}\n"
                        f"Tone: {st.session_state['social_tone']}\n\n"
                        f"Rules: Reference the local city/community naturally, format strictly for the chosen platform (e.g., under 280 chars for X, scannable with local hashtags for Facebook/Instagram, clear CTA for Google Business Profile), and include the phone number or website cleanly."
                    )
                    res = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": soc_prompt}],
                        temperature=0.7
                    )
                    st.session_state["social_posts"] = res.choices[0].message.content
                except Exception as e:
                    st.error(f"OpenAI Error: {e}")

    if st.session_state["social_posts"]:
        st.markdown("### 📱 Ready-to-Publish Localized Posts")
        st.markdown(st.session_state["social_posts"])
