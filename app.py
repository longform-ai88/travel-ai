import os
import streamlit as st
from openai import OpenAI
from datetime import date, timedelta
from dotenv import load_dotenv

load_dotenv(override=True)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

FREE_LIMIT  = 1
STRIPE_URL  = os.getenv("STRIPE_URL", "https://buy.stripe.com/DITT_LINK_HER")
BOOKING_AFF = os.getenv("BOOKING_AFF", "")  # Booking.com affiliate ID
PROMO_CODE  = os.getenv("PROMO_CODE", "familie-4610")

st.set_page_config(page_title="AI Travel Planner", page_icon="✈️", layout="centered")

# --- Tilgangskontroll ---
if "uses" not in st.session_state:
    st.session_state.uses = 0
if "paid" not in st.session_state:
    st.session_state.paid = False

# Sjekk ?paid=1 i URL (Stripe redirect)
if st.query_params.get("paid") == "1":
    st.session_state.paid = True

with st.sidebar:
    st.title("✈️ AI Travel Planner")
    st.caption("Finn billigste fly med AI")
    st.divider()
    if st.session_state.paid:
        st.success("✅ Premium medlem")
        st.caption("Ubegrenset tilgang")
    else:
        promo_input = st.text_input("🎟️ Kampanjekode", placeholder="Skriv inn kode...")
        if promo_input and promo_input.strip().lower() == PROMO_CODE.lower():
            st.session_state.paid = True
            st.success("✅ Kode godkjent!")
            st.rerun()
        left = max(0, FREE_LIMIT - st.session_state.uses)
        if left > 0:
            st.info(f"🔍 {left} gratis søk igjen")
        else:
            st.error("❌ Gratis grense nådd")
        st.link_button("⭐ Oppgrader – kr 99/mnd", STRIPE_URL, use_container_width=True)
    st.divider()
    st.caption("Partnere: Kayak, Booking.com, Momondo")

st.title("✈️ AI Travel Planner")
st.caption("Få AI-reiseplan + finn billigste fly og hotell")

with st.form("f"):
    c1, c2 = st.columns(2)
    with c1:
        origin = st.text_input("Fra by", value="Oslo")
        oi     = st.text_input("IATA fra", value="OSL", help="OSL=Oslo BGO=Bergen TRD=Trondheim")
    with c2:
        dest = st.text_input("Til by", value="Dubai")
        di   = st.text_input("IATA til", value="DXB", help="DXB=Dubai LHR=London BCN=Barcelona")
    c3, c4 = st.columns(2)
    with c3:
        dep = st.date_input("Avreisedato", value=date.today() + timedelta(days=30), min_value=date.today())
        ret = st.date_input("Returdato",   value=date.today() + timedelta(days=37), min_value=date.today())
    with c4:
        budget = st.number_input("Budsjett NOK", 500, 200000, 5000, 500)
        adults = st.slider("Reisende", 1, 6, 1)
    ttype = st.selectbox("Type reise", ["Ferie","Romantisk","Backpacking","Familie","Business","Helgetur"])
    extra = st.text_input("Ekstra ønsker", placeholder="direktefly, strandhotell, barnevennlig...")
    go = st.form_submit_button("🔍 Få AI-reiseplan", use_container_width=True)

if go:
    if not st.session_state.paid and st.session_state.uses >= FREE_LIMIT:
        st.error("❌ Du har brukt ditt gratis søk!")
        st.markdown("### ⭐ Oppgrader for ubegrenset tilgang")
        st.link_button("kr 99/mnd – Ubegrenset tilgang", STRIPE_URL, use_container_width=True)
        st.stop()

    st.session_state.uses += 1
    nights = (ret - dep).days

    prompt = f"Du er verdens beste reisekonsulent.\nRute: {origin} ({oi}) til {dest} ({di})\nDato: {dep} til {ret} ({nights} netter)\nBudsjett: {budget} NOK for {adults} person (kun fly)\nType: {ttype}\nEkstra: {extra or 'ingen'}\n\nGi reiseplan pa NORSK med disse seksjonene:\n## Prisestimat\nEstimer flypris per person t/r i NOK. Beste flyselskaper. Er budsjettet realistisk?\n## Beste datoer og tips\nEr valgte datoer gode? Billigste ukedager? Nar bor man booke?\n## 3 konkrete sparetips\nSpesifikke tips for akkurat denne ruten.\n## Om destinasjonen\nKlima pa reisedatoen. 3 must-see steder. Lokale tips mat+transport.\n## Hotell-tips\n3 anbefalte omrader a bo i {dest} for {ttype.lower()}. Estimert hotellpris per natt i NOK.\n## Score 1-10\nGi turen en score med begrunnelse."

    with st.spinner("AI planlegger reisen din... ✈️"):
        try:
            r = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}])
            ai_text = r.choices[0].message.content
        except Exception as e:
            st.error(f"Feil ved AI-analyse: {e}")
            st.stop()

    st.success(f"✅ Reiseplan klar: {origin} til {dest} ({nights} netter)")
    st.divider()
    st.markdown(ai_text)
    st.divider()

    # Fly-lenker
    st.subheader("✈️ Billigste fly – søk nå")
    ds = dep.strftime("%y%m%d")
    rs = ret.strftime("%y%m%d")
    c1, c2 = st.columns(2)
    with c1:
        st.link_button("🔍 Google Flights", f"https://www.google.com/travel/flights?hl=no#flt={oi}.{di}.{dep}*{di}.{oi}.{ret};c:NOK", use_container_width=True)
        st.link_button("✈️ Skyscanner", f"https://www.skyscanner.net/transport/flights/{oi.lower()}/{di.lower()}/{ds}/{rs}/?adults={adults}&currency=NOK", use_container_width=True)
    with c2:
        st.link_button("🛫 Kayak", f"https://www.kayak.com/flights/{oi}-{di}/{dep}/{ret}/{adults}adults?sort=price_a", use_container_width=True)
        st.link_button("💰 Momondo", f"https://www.momondo.no/flight-search/{oi}-{di}/{dep}/{ret}/{adults}adults", use_container_width=True)
    st.caption("Tips: Åpne alle fire og sammenlign. Book 6–8 uker i forveien for beste pris.")

    st.divider()

    # Hotell-lenker
    st.subheader("🏨 Hotell – bestill nå")
    checkin  = str(dep)
    checkout = str(ret)
    book_base = f"https://www.booking.com/searchresults.html?ss={dest}&checkin={checkin}&checkout={checkout}&group_adults={adults}&no_rooms=1&lang=no"
    book_url  = f"{book_base}&aid={BOOKING_AFF}" if BOOKING_AFF else book_base
    c1, c2 = st.columns(2)
    with c1:
        st.link_button("Booking.com", book_url, use_container_width=True)
        st.link_button("Hotels.com", f"https://www.hotels.com/search.do?destination={dest}&startDate={checkin}&endDate={checkout}&adults={adults}", use_container_width=True)
    with c2:
        st.link_button("Hostelworld", f"https://www.hostelworld.com/search?search_keywords={dest}&dateFrom={checkin}&dateTo={checkout}&number_of_guests={adults}", use_container_width=True)
        st.link_button("Airbnb", f"https://www.airbnb.com/s/{dest}/homes?checkin={checkin}&checkout={checkout}&adults={adults}", use_container_width=True)
    st.caption("Affiliate-lenker: vi kan motta provisjon ved bestilling – ingen ekstra kostnad for deg.")

st.divider()
st.markdown("<center><small>✈️ AI Travel Planner – Drevet av OpenAI GPT-4o-mini</small></center>", unsafe_allow_html=True)

st.write(f"Port: {st.query_params.get('port', 8501)}")
st.write(f"Server: {st.query_params.get('server', '0.0.0.0')}")
