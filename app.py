import streamlit as st
import requests
from openai import OpenAI
import pandas as pd

st.set_page_config(page_title="LocalSync AI - Local SEO Command Center", page_icon="📍", layout="wide")

st.title("📍 LocalSync AI: Local SEO & 100+ Directory Hub")
st.markdown("Manage business listings, audit Google data via SerpAPI, reply to reviews with AI, create localized social posts, and launch 100+ directory submissions from one dashboard.")

# Sidebar for API Keys and Core Business Details
with st.sidebar:
    st.header("🔑 API Configuration")
    openai_key = st.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key (sk-...)")
    serpapi_key = st.text_input("SerpAPI Key", type="password", help="Enter your SerpAPI key")
    
    st.divider()
    st.header("🏢 Business Profile (NAP)")
    biz_name = st.text_input("Business Name", placeholder="e.g., Joe's Coffee House")
    biz_address = st.text_input("Street Address", placeholder="e.g., 123 Main St")
    biz_city = st.text_input("City", placeholder="e.g., Charleston")
    biz_state = st.text_input("State / Province", placeholder="e.g., SC")
    biz_zip = st.text_input("ZIP / Postal Code", placeholder="e.g., 29401")
    biz_phone = st.text_input("Phone Number", placeholder="e.g., (843) 555-0199")
    biz_website = st.text_input("Website URL", placeholder="e.g., https://joescoffee.com")
    biz_category = st.selectbox(
        "Primary Industry / Category",
        [
            "Restaurant / Cafe / Bar",
            "Home Services (Plumbing, HVAC, Roofing, Landscaping)",
            "Medical / Dental / Healthcare",
            "Legal / Accounting / Financial",
            "Real Estate / Property Management",
            "Auto Repair / Dealership",
            "Beauty / Salon / Spa",
            "Retail / Local Shop",
            "Fitness / Gym / Wellness",
            "Other Local Business"
        ]
    )
    biz_description = st.text_area("Short Business Description", placeholder="Briefly describe what makes this business unique...")

# Curated Database of 105+ Directories & Platforms
DIRECTORIES = [
    # Major Search Engines & Maps
    ("Google Business Profile", "Search & Maps", "https://business.google.com/create"),
    ("Apple Business Connect (Apple Maps)", "Search & Maps", "https://businessconnect.apple.com/"),
    ("Bing Places for Business", "Search & Maps", "https://www.bingplaces.com/"),
    ("Yahoo Local", "Search & Maps", "https://www.yahoo.com/local"),
    ("DuckDuckGo (via Apple Maps & Yelp)", "Search & Maps", "https://businessconnect.apple.com/"),
    ("Waze Local", "Search & Maps", "https://www.waze.com/business/"),
    ("TomTom Places", "Search & Maps", "https://www.tomtom.com/mapshare/tools/"),
    ("HERE WeGo Map Creator", "Search & Maps", "https://mapcreator.here.com/"),
    ("OpenStreetMap", "Search & Maps", "https://www.openstreetmap.org/"),
    ("MapQuest", "Search & Maps", "https://www.mapquest.com/"),
    # Major Social Platforms
    ("Facebook Business Page", "Social Media", "https://www.facebook.com/pages/create"),
    ("Instagram Professional Account", "Social Media", "https://business.instagram.com/"),
    ("X (Twitter) Business", "Social Media", "https://business.x.com/"),
    ("LinkedIn Company Page", "Social Media", "https://www.linkedin.com/company/setup/new/"),
    ("Nextdoor Business", "Social Media", "https://business.nextdoor.com/"),
    ("Pinterest Business", "Social Media", "https://business.pinterest.com/"),
    ("TikTok Business", "Social Media", "https://www.tiktok.com/business/"),
    ("YouTube Brand Channel", "Social Media", "https://www.youtube.com/channel_switcher"),
    ("Snapchat Business", "Social Media", "https://forbusiness.snapchat.com/"),
    ("Threads", "Social Media", "https://www.threads.net/"),
    # Top Review & Core Directories
    ("Yelp for Business", "Core Directories", "https://biz.yelp.com/claim"),
    ("Better Business Bureau (BBB)", "Core Directories", "https://www.bbb.org/get-listed"),
    ("Foursquare for Business", "Core Directories", "https://business.foursquare.com/"),
    ("YellowPages (YP.com)", "Core Directories", "https://adsolutions.yp.com/free-listing"),
    ("Whitepages", "Core Directories", "https://www.whitepages.com/business"),
    ("Superpages", "Core Directories", "https://www.superpages.com/"),
    ("DexKnows", "Core Directories", "https://www.dexknows.com/"),
    ("Manta", "Core Directories", "https://www.manta.com/claim"),
    ("MerchantCircle", "Core Directories", "https://www.merchantcircle.com/signup"),
    ("Citysearch", "Core Directories", "https://www.citysearch.com/"),
    ("Insider Pages", "Core Directories", "https://www.insiderpages.com/"),
    ("Local.com", "Core Directories", "https://www.local.com/"),
    ("Kudzu", "Core Directories", "https://www.kudzu.com/"),
    ("Hotfrog", "Core Directories", "https://www.hotfrog.com/add-your-business"),
    ("Brownbook", "Core Directories", "https://www.brownbook.net/business/add/"),
    ("Cylex US", "Core Directories", "https://www.cylex.us.com/"),
    ("eLocal", "Core Directories", "https://www.elocal.com/"),
    ("EZlocal", "Core Directories", "https://ezlocal.com/newbusiness.aspx"),
    ("iBegin", "Core Directories", "https://www.ibegin.com/business-center/"),
    ("Judy's Book", "Core Directories", "https://www.judysbook.com/"),
    ("ShowMeLocal", "Core Directories", "https://www.showmelocal.com/"),
    ("ChamberofCommerce.com", "Core Directories", "https://www.chamberofcommerce.com/add-business"),
    ("USCity.net", "Core Directories", "https://uscity.net/"),
    ("Tupalo", "Core Directories", "https://tupalo.com/en/business"),
    ("Yalwa", "Core Directories", "https://www.yalwa.com/"),
    ("n49", "Core Directories", "https://www.n49.com/"),
    ("2FindLocal", "Core Directories", "https://www.2findlocal.com/"),
    ("Spoke", "Core Directories", "https://www.spoke.com/"),
    ("iGlobal", "Core Directories", "https://www.iglobal.co/"),
    ("CallUpContact", "Core Directories", "https://www.callupcontact.com/"),
    # Data Aggregators & AI Feeders
    ("Data Axle (Infogroup)", "Data Aggregators", "https://www.data-axle.com/"),
    ("Neustar Localeze", "Data Aggregators", "https://www.neustarlocaleze.biz/"),
    ("Factual / Foursquare Places", "Data Aggregators", "https://location.foursquare.com/places/"),
    ("Dun & Bradstreet (D&B)", "Data Aggregators", "https://www.dnb.com/duns-number/get-a-duns.html"),
    ("Alignable", "Data Aggregators", "https://www.alignable.com/"),
    ("Crunchbase", "Data Aggregators", "https://www.crunchbase.com/"),
    ("Trustpilot", "Data Aggregators", "https://business.trustpilot.com/"),
    ("Sitejabber", "Data Aggregators", "https://www.sitejabber.com/business"),
    ("Birdeye", "Data Aggregators", "https://birdeye.com/"),
    ("G2 (for B2B/Tech)", "Data Aggregators", "https://sell.g2.com/"),
    # Home Services & Trades
    ("Angi (Angie's List)", "Home Services", "https://office.angi.com/"),
    ("HomeAdvisor", "Home Services", "https://pro.homeadvisor.com/"),
    ("Thumbtack", "Home Services", "https://www.thumbtack.com/pro/"),
    ("Houzz", "Home Services", "https://www.houzz.com/pro"),
    ("Porch", "Home Services", "https://pro.porch.com/"),
    ("BuildZoom", "Home Services", "https://www.buildzoom.com/"),
    ("Bark", "Home Services", "https://www.bark.com/en/us/sellers/create/"),
    ("Networx", "Home Services", "https://www.networx.com/"),
    ("CraftJack", "Home Services", "https://www.craftjack.com/"),
    ("TaskRabbit", "Home Services", "https://www.taskrabbit.com/become-a-tasker"),
    # Hospitality, Dining & Travel
    ("TripAdvisor", "Hospitality & Dining", "https://www.tripadvisor.com/Owners"),
    ("OpenTable", "Hospitality & Dining", "https://restaurant.opentable.com/"),
    ("Zomato", "Hospitality & Dining", "https://www.zomato.com/business"),
    ("DoorDash Merchant", "Hospitality & Dining", "https://get.doordash.com/"),
    ("Uber Eats Merchant", "Hospitality & Dining", "https://merchants.ubereats.com/"),
    ("Grubhub for Restaurants", "Hospitality & Dining", "https://get.grubhub.com/"),
    ("MenuPix", "Hospitality & Dining", "https://www.menupix.com/"),
    ("Allmenus", "Hospitality & Dining", "https://www.allmenus.com/"),
    ("Seamless", "Hospitality & Dining", "https://www.seamless.com/"),
    ("Untappd (Bars/Breweries)", "Hospitality & Dining", "https://untappd.com/business"),
    # Healthcare & Wellness
    ("Healthgrades", "Healthcare", "https://update.healthgrades.com/"),
    ("Zocdoc", "Healthcare", "https://www.zocdoc.com/join"),
    ("Vitals", "Healthcare", "https://www.vitals.com/"),
    ("WebMD Care", "Healthcare", "https://doctor.webmd.com/"),
    ("RateMDs", "Healthcare", "https://www.ratemds.com/"),
    ("Psychology Today", "Healthcare", "https://member.psychologytoday.com/us/signup"),
    ("Wellness.com", "Healthcare", "https://www.wellness.com/"),
    ("Sharecare", "Healthcare", "https://www.sharecare.com/"),
    ("Solventum / 3M Health", "Healthcare", "https://www.solventum.com/"),
    ("CareDash", "Healthcare", "https://www.caredash.com/"),
    # Legal, Real Estate & Auto
    ("Avvo (Legal)", "Legal, Real Estate & Auto", "https://www.avvo.com/for-lawyers"),
    ("FindLaw", "Legal, Real Estate & Auto", "https://www.lawyermarketing.com/"),
    ("Justia", "Legal, Real Estate & Auto", "https://www.justia.com/marketing/"),
    ("Martindale-Hubbell", "Legal, Real Estate & Auto", "https://www.martindale.com/"),
    ("Lawyers.com", "Legal, Real Estate & Auto", "https://www.lawyers.com/"),
    ("Zillow Premier Agent", "Legal, Real Estate & Auto", "https://www.zillow.com/agent-resources/"),
    ("Realtor.com", "Legal, Real Estate & Auto", "https://www.realtor.com/marketing/"),
    ("Trulia", "Legal, Real Estate & Auto", "https://www.trulia.com/"),
    ("Apartments.com", "Legal, Real Estate & Auto", "https://www.apartments.com/add-property/"),
    ("Carfax Service Shops", "Legal, Real Estate & Auto", "https://www.carfaxforlife.com/"),
    ("RepairPal", "Legal, Real Estate & Auto", "https://repairpal.com/shops"),
    ("Cars.com", "Legal, Real Estate & Auto", "https://www.cars.com/"),
    ("AutoTrader", "Legal, Real Estate & Auto", "https://www.autotrader.com/"),
    ("Edmunds", "Legal, Real Estate & Auto", "https://www.edmunds.com/"),
    ("US News Best Lawyers", "Legal, Real Estate & Auto", "https://bestlawfirms.usnews.com/"),
]
# Main Dashboard Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🚀 100+ Directory Launcher",
    "🔍 Live Search & Accuracy Audit (SerpAPI)",
    "💬 AI Review Responder",
    "📱 Localized Social Post Generator"
])

# ---------------------------------------------------------
# TAB 1: 100+ DIRECTORY LAUNCHER
# ---------------------------------------------------------
with tab1:
    st.subheader("🚀 100+ Direct Submission & Listing Links")
    st.markdown("Filter directories by category, copy your standardized NAP (Name, Address, Phone) block, and click any direct link to claim or create your listing.")

    # Quick Copy Box for NAP consistency
    if biz_name:
        nap_text = f"""Business Name: {biz_name}
Address: {biz_address}, {biz_city}, {biz_state} {biz_zip}
Phone: {biz_phone}
Website: {biz_website}
Category: {biz_category}
Description: {biz_description}"""
        with st.expander("📋 Click to View & Copy Standardized Business Info (NAP)", expanded=True):
            st.code(nap_text, language="text")
    else:
        st.info("👈 Enter your client's Business Profile in the left sidebar to generate a quick-copy NAP block here.")

    # Filter & Search Controls
    col_filter1, col_filter2 = st.columns([1, 2])
    with col_filter1:
        categories = ["All Categories"] + sorted(list(set(d[1] for d in DIRECTORIES)))
        selected_cat = st.selectbox("Filter by Directory Category", categories)
    with col_filter2:
        search_dir = st.text_input("Search Directory Name", placeholder="e.g., Apple, Yelp, Angi, TripAdvisor...")

    # Optional AI Directory Recommender
    if openai_key and biz_name:
        if st.button("✨ Ask AI Which Directories Matter Most for This Business"):
            with st.spinner("Analyzing best directories for your industry and location..."):
                try:
                    client = OpenAI(api_key=openai_key)
                    prompt = (
                        f"You are a Local SEO expert. Recommend the top 15 most impactful online directories, "
                        f"maps, and AI data sources for a '{biz_category}' named '{biz_name}' located in "
                        f"{biz_city}, {biz_state}. Explain briefly why each one helps customers and AI find them."
                    )
                    resp = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}]
                    )
                    st.success("Top Recommended Directories:")
                    st.markdown(resp.choices[0].message.content)
                except Exception as e:
                    st.error(f"OpenAI Error: {e}")

    # Filter the directory list
    filtered_dirs = [
        d for d in DIRECTORIES
        if (selected_cat == "All Categories" or d[1] == selected_cat)
        and (search_dir.lower() in d[0].lower())
    ]

    st.markdown(f"**Showing {len(filtered_dirs)} of {len(DIRECTORIES)} Direct Listing Portals:**")

    # Display directories in a clean 3-column grid with clickable buttons
    cols = st.columns(3)
    for idx, (name, cat, url) in enumerate(filtered_dirs):
        with cols[idx % 3]:
            with st.container(border=True):
                st.markdown(f"**{name}**")
                st.caption(f"Category: {cat}")
                st.link_button("Open Listing Portal ↗", url, use_container_width=True)

# ---------------------------------------------------------
# TAB 2: LIVE SEARCH & ACCURACY AUDIT (SERPAPI)
# ---------------------------------------------------------
with tab2:
    st.subheader("🔍 Live Google Maps & Directory Presence Audit")
    st.markdown("Use SerpAPI to check how this business currently appears on Google Maps, inspect live reviews, and spot inaccurate info.")

    audit_query = st.text_input(
        "Search Query for Google Maps",
        value=f"{biz_name} {biz_city} {biz_state}".strip(),
        placeholder="e.g., Joe's Coffee House Charleston SC"
    )

    if st.button("🔎 Run Live Google Maps Audit", type="primary"):
        if not serpapi_key:
            st.warning("Please enter your SerpAPI Key in the left sidebar first.")
        elif not audit_query:
            st.warning("Please enter a business name and city to search.")
        else:
            with st.spinner("Searching Google Maps via SerpAPI..."):
                try:
                    params = {
                        "engine": "google_maps",
                        "q": audit_query,
                        "api_key": serpapi_key
                    }
                    r = requests.get("https://serpapi.com/search", params=params, timeout=15)
                    data = r.json()

                    if "error" in data:
                        st.error(f"SerpAPI Error: {data['error']}")
                    else:
                        results = data.get("local_results", [])
                        place_results = data.get("place_results", {})

                        if place_results:
                            results = [place_results]

                        if not results:
                            st.warning("No exact Google Maps listing found! Use Tab 1 to claim or create their Google Business Profile.")
                        else:
                            st.success(f"Found {len(results)} matching listing(s) on Google Maps:")
                            for item in results[:5]:
                                with st.container(border=True):
                                    st.markdown(f"### {item.get('title', 'Unknown Name')}")
                                    c1, c2 = st.columns(2)
                                    with c1:
                                        st.write(f"**Listed Address:** {item.get('address', 'N/A')}")
                                        st.write(f"**Listed Phone:** {item.get('phone', 'N/A')}")
                                        st.write(f"**Listed Website:** {item.get('website', 'N/A')}")
                                    with c2:
                                        st.write(f"**Rating:** ⭐ {item.get('rating', 'N/A')} ({item.get('reviews', 0)} reviews)")
                                        st.write(f"**Category:** {item.get('type', 'N/A')}")
                                        st.write(f"**Place ID:** `{item.get('place_id', 'N/A')}`")

                                    # AI Consistency Check if OpenAI Key is provided
                                    if openai_key and biz_name:
                                        if st.button(f"🤖 Compare '{item.get('title')}' Against Sidebar NAP", key=item.get('place_id', item.get('title'))):
                                            client = OpenAI(api_key=openai_key)
                                            check_prompt = (
                                                f"Compare the official business info vs. what was found on Google Maps and flag any mismatches:
"
                                                f"OFFICIAL: Name={biz_name}, Address={biz_address} {biz_city} {biz_state} {biz_zip}, Phone={biz_phone}, Website={biz_website}
"
                                                f"GOOGLE MAPS: Name={item.get('title')}, Address={item.get('address')}, Phone={item.get('phone')}, Website={item.get('website')}"
                                            )
                                            ai_check = client.chat.completions.create(
                                                model="gpt-4o-mini",
                                                messages=[{"role": "user", "content": check_prompt}]
                                            )
                                            st.info(ai_check.choices[0].message.content)
                except Exception as e:
                    st.error(f"Request failed: {e}")

# ---------------------------------------------------------
# TAB 3: AI REVIEW RESPONDER
# ---------------------------------------------------------
with tab3:
    st.subheader("💬 AI Customer Review Responder")
    st.markdown("Paste any customer review from Google, Yelp, or Facebook to generate an on-brand, SEO-friendly response in seconds.")

    col_r1, col_r2 = st.columns(2)
    with col_r1:
        reviewer_name = st.text_input("Customer Name (Optional)", placeholder="e.g., Sarah M.")
        star_rating = st.selectbox("Star Rating", ["5 Stars", "4 Stars", "3 Stars", "2 Stars", "1 Star"])
    with col_r2:
        reply_tone = st.selectbox(
            "Brand Voice / Tone",
            ["Warm & Grateful", "Professional & Polite", "Empathetic & Apologetic (Service Recovery)", "Friendly & Casual", "Short & Sweet"]
        )
        include_seo = st.checkbox("Naturally include business name & city for Local SEO", value=True)

    review_text = st.text_area("Paste Customer Review Here", height=130, placeholder="Paste the customer's review text here...")

    if st.button("✍️ Generate On-Brand Reply", type="primary"):
        if not openai_key:
            st.warning("Please enter your OpenAI API Key in the left sidebar first.")
        elif not review_text:
            st.warning("Please paste a customer review first.")
        else:
            with st.spinner("Writing response..."):
                try:
                    client = OpenAI(api_key=openai_key)
                    seo_instruction = (
                        f"Naturally mention '{biz_name}' and '{biz_city}' once if appropriate."
                        if include_seo and biz_name else ""
                    )
                    prompt = (
                        f"Write a {reply_tone} response to a {star_rating} customer review on behalf of {biz_name or 'our business'} "
                        f"({biz_category}). Reviewer name: {reviewer_name or 'Customer'}. {seo_instruction}

"
                        f"Customer Review:
"{review_text}""
                    )
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}]
                    )
                    st.success("Generated Reply (Ready to Copy & Paste):")
                    st.text_area("Copy Your Reply", value=response.choices[0].message.content, height=150)
                except Exception as e:
                    st.error(f"OpenAI Error: {e}")

# ---------------------------------------------------------
# TAB 4: LOCALIZED SOCIAL POST GENERATOR
# ---------------------------------------------------------
with tab4:
    st.subheader("📱 Localized Social Media Content Generator")
    st.markdown("Create geo-targeted posts for Google Business Profile, Facebook, X (Twitter), Instagram, and Nextdoor without the time sink.")

    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        social_platform = st.selectbox(
            "Target Platform",
            ["Facebook", "X (Twitter)", "Google Business Profile Update", "Instagram", "Nextdoor", "LinkedIn"]
        )
    with col_s2:
        post_goal = st.selectbox(
            "Post Goal",
            ["Promote a Service / Product", "Special Offer / Discount", "Local Community Shoutout", "Customer Spotlight / Testimonial", "Seasonal / Holiday Tip", "Behind the Scenes"]
        )
    with col_s3:
        num_posts = st.selectbox("Number of Variations", [1, 3, 5], index=1)

    promo_details = st.text_input(
        "Specific Offer, Topic, or Neighborhood Landmark (Optional)",
        placeholder="e.g., 15% off iced lattes this weekend near Riverfront Park"
    )

    if st.button("🚀 Generate Localized Posts", type="primary"):
        if not openai_key:
            st.warning("Please enter your OpenAI API Key in the left sidebar first.")
        else:
            with st.spinner("Creating localized social content..."):
                try:
                    client = OpenAI(api_key=openai_key)
                    prompt = (
                        f"Create {num_posts} engaging, localized social media post(s) for {social_platform}.
"
                        f"Business Name: {biz_name or 'Local Business'}
"
                        f"Industry: {biz_category}
"
                        f"Location: {biz_city}, {biz_state}
"
                        f"Phone/Website: {biz_phone} | {biz_website}
"
                        f"Post Goal: {post_goal}
"
                        f"Extra Details: {promo_details}

"
                        f"Requirements: Tailor character count and hashtags to {social_platform}. "
                        f"Reference the local area ({biz_city}) naturally so local customers feel connected, and include a clear call to action."
                    )
                    response = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}]
                    )
                    st.success(f"Your {social_platform} Posts:")
                    st.markdown(response.choices[0].message.content)
                except Exception as e:
                    st.error(f"OpenAI Error: {e}")
