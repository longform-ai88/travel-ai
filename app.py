import os
import streamlit as st
from openai import OpenAI
from datetime import date, timedelta
from dotenv import load_dotenv

load_dotenv(override=True)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

FREE_LIMIT  = 1
STRIPE_URL  = os.getenv("STRIPE_URL", "https://buy.stripe.com/DITT_LINK_HER")
BOOKING_AFF = os.getenv("BOOKING_AFF", "")
PROMO_CODE  = os.getenv("PROMO_CODE", "familie-4610")

LANG = {
    "🇳🇴 Norsk":   dict(ai="NORSK", from_city="Fra by", to_city="Til by", iata_from="IATA fra", iata_to="IATA til", dep_date="Avreisedato", ret_date="Returdato", budget="Budsjett NOK", travelers="Reisende", trip="Type reise", extra="Ekstra ønsker", extra_ph="direktefly, strandhotell...", btn="🔍 Få AI-reiseplan", trips=["Ferie","Romantisk","Backpacking","Familie","Business","Helgetur"], spinner="AI planlegger reisen din... ✈️", flights="✈️ Billigste fly – søk nå", hotels="🏨 Hotell – bestill nå", upgrade="⭐ Oppgrader – kr 99/mnd", promo="🎟️ Kampanjekode", promo_ph="Skriv inn kode...", promo_ok="✅ Kode godkjent!", free_left="{n} gratis søk igjen", free_none="❌ Gratis grense nådd", premium="✅ Premium medlem", unlimited="Ubegrenset tilgang", err_limit="❌ Du har brukt ditt gratis søk!", upgrade_cta="⭐ Oppgrader for ubegrenset tilgang", btn_upgrade="kr 99/mnd – Ubegrenset tilgang", result="✅ Reiseplan klar: {o} til {d} ({n} netter)", tip_fly="Tips: Åpne alle fire og sammenlign. Book 6–8 uker i forveien for beste pris.", aff="Affiliate-lenker: vi kan motta provisjon ved bestilling – ingen ekstra kostnad for deg."),
    "🇬🇧 English":  dict(ai="ENGLISH", from_city="From city", to_city="To city", iata_from="IATA from", iata_to="IATA to", dep_date="Departure date", ret_date="Return date", budget="Budget NOK", travelers="Travelers", trip="Trip type", extra="Extra wishes", extra_ph="direct flight, beach hotel...", btn="🔍 Get AI travel plan", trips=["Holiday","Romantic","Backpacking","Family","Business","Weekend"], spinner="AI is planning your trip... ✈️", flights="✈️ Cheapest flights – search now", hotels="🏨 Hotels – book now", upgrade="⭐ Upgrade – kr 99/mo", promo="🎟️ Promo code", promo_ph="Enter code...", promo_ok="✅ Code accepted!", free_left="{n} free search(es) left", free_none="❌ Free limit reached", premium="✅ Premium member", unlimited="Unlimited access", err_limit="❌ You have used your free search!", upgrade_cta="⭐ Upgrade for unlimited access", btn_upgrade="kr 99/mo – Unlimited access", result="✅ Travel plan ready: {o} to {d} ({n} nights)", tip_fly="Tip: Open all four and compare. Book 6–8 weeks in advance for best price.", aff="Affiliate links: we may receive a commission – no extra cost to you."),
    "🇩🇪 Deutsch":  dict(ai="DEUTSCH", from_city="Von Stadt", to_city="Nach Stadt", iata_from="IATA von", iata_to="IATA nach", dep_date="Abflugdatum", ret_date="Rückflugdatum", budget="Budget NOK", travelers="Reisende", trip="Reiseart", extra="Weitere Wünsche", extra_ph="Direktflug, Strandhotel...", btn="🔍 KI-Reiseplan erstellen", trips=["Urlaub","Romantisch","Backpacking","Familie","Geschäft","Wochenende"], spinner="KI plant Ihre Reise... ✈️", flights="✈️ Günstigste Flüge – jetzt suchen", hotels="🏨 Hotels – jetzt buchen", upgrade="⭐ Upgrade – 99 kr/Monat", promo="🎟️ Aktionscode", promo_ph="Code eingeben...", promo_ok="✅ Code akzeptiert!", free_left="{n} kostenlose Suche(n) übrig", free_none="❌ Kostenloses Limit erreicht", premium="✅ Premium-Mitglied", unlimited="Unbegrenzter Zugang", err_limit="❌ Sie haben Ihre kostenlose Suche genutzt!", upgrade_cta="⭐ Upgrade für unbegrenzten Zugang", btn_upgrade="99 kr/Monat – Unbegrenzter Zugang", result="✅ Reiseplan fertig: {o} nach {d} ({n} Nächte)", tip_fly="Tipp: Alle vier öffnen und vergleichen. 6–8 Wochen im Voraus buchen.", aff="Affiliate-Links: Wir erhalten ggf. eine Provision – kein Aufpreis für Sie."),
    "🇸🇪 Svenska":  dict(ai="SVENSKA", from_city="Från stad", to_city="Till stad", iata_from="IATA från", iata_to="IATA till", dep_date="Avresedatum", ret_date="Returdatum", budget="Budget NOK", travelers="Resenärer", trip="Typ av resa", extra="Önskemål", extra_ph="direktflyg, strandhotell...", btn="🔍 Få AI-reseplan", trips=["Semester","Romantisk","Backpacking","Familj","Affärsresa","Helgresa"], spinner="AI planerar din resa... ✈️", flights="✈️ Billigaste flyg – sök nu", hotels="🏨 Hotell – boka nu", upgrade="⭐ Uppgradera – 99 kr/mån", promo="🎟️ Kampanjkod", promo_ph="Ange kod...", promo_ok="✅ Kod godkänd!", free_left="{n} gratis sökning(ar) kvar", free_none="❌ Gränsen nådd", premium="✅ Premiummedlem", unlimited="Obegränsad åtkomst", err_limit="❌ Du har använt din gratis sökning!", upgrade_cta="⭐ Uppgradera för obegränsad åtkomst", btn_upgrade="99 kr/mån – Obegränsad åtkomst", result="✅ Reseplan klar: {o} till {d} ({n} nätter)", tip_fly="Tips: Öppna alla fyra och jämför. Boka 6–8 veckor i förväg.", aff="Affiliatelänkar: vi kan få provision – ingen extra kostnad för dig."),
    "🇩🇰 Dansk":    dict(ai="DANSK", from_city="Fra by", to_city="Til by", iata_from="IATA fra", iata_to="IATA til", dep_date="Afrejsedato", ret_date="Returdato", budget="Budget NOK", travelers="Rejsende", trip="Rejsetype", extra="Ekstra ønsker", extra_ph="direkte fly, strandhotel...", btn="🔍 Få AI-rejseplan", trips=["Ferie","Romantisk","Backpacking","Familie","Forretning","Weekendtur"], spinner="AI planlægger din rejse... ✈️", flights="✈️ Billigste fly – søg nu", hotels="🏨 Hotel – bestil nu", upgrade="⭐ Opgrader – 99 kr/md", promo="🎟️ Kampagnekode", promo_ph="Skriv kode...", promo_ok="✅ Kode godkendt!", free_left="{n} gratis søgning(er) tilbage", free_none="❌ Gratis grænse nået", premium="✅ Premiummedlem", unlimited="Ubegrænset adgang", err_limit="❌ Du har brugt din gratis søgning!", upgrade_cta="⭐ Opgrader for ubegrænset adgang", btn_upgrade="99 kr/md – Ubegrænset adgang", result="✅ Rejseplan klar: {o} til {d} ({n} nætter)", tip_fly="Tips: Åbn alle fire og sammenlign. Book 6–8 uger i forvejen.", aff="Affiliatelinks: vi kan modtage provision – ingen ekstra omkostning for dig."),
    "🇮🇷 فارسی":    dict(ai="PERSIAN (Farsi)", from_city="شهر مبدأ", to_city="شهر مقصد", iata_from="کد IATA مبدأ", iata_to="کد IATA مقصد", dep_date="تاریخ رفت", ret_date="تاریخ برگشت", budget="بودجه (NOK)", travelers="تعداد مسافر", trip="نوع سفر", extra="خواسته‌های اضافی", extra_ph="پرواز مستقیم، هتل ساحلی...", btn="🔍 دریافت برنامه سفر", trips=["تعطیلات","رمانتیک","بک‌پکینگ","خانوادگی","تجاری","آخر هفته"], spinner="هوش مصنوعی در حال برنامه‌ریزی سفر شماست... ✈️", flights="✈️ ارزان‌ترین پروازها", hotels="🏨 هتل‌ها – رزرو کنید", upgrade="⭐ ارتقا – ۹۹ کرون/ماه", promo="🎟️ کد تخفیف", promo_ph="کد را وارد کنید...", promo_ok="✅ کد تأیید شد!", free_left="{n} جستجوی رایگان باقی است", free_none="❌ محدودیت رایگان به پایان رسید", premium="✅ عضو ویژه", unlimited="دسترسی نامحدود", err_limit="❌ جستجوی رایگان شما استفاده شد!", upgrade_cta="⭐ ارتقا برای دسترسی نامحدود", btn_upgrade="۹۹ کرون/ماه – دسترسی نامحدود", result="✅ برنامه سفر آماده: {o} به {d} ({n} شب)", tip_fly="نکته: همه چهار را باز کنید و مقایسه کنید. ۶ تا ۸ هفته زودتر رزرو کنید.", aff="لینک‌های همکاری: ممکن است کمیسیون دریافت کنیم – بدون هزینه اضافی برای شما."),
    "🇸🇦 العربية":  dict(ai="ARABIC", from_city="مدينة المغادرة", to_city="مدينة الوصول", iata_from="رمز IATA (من)", iata_to="رمز IATA (إلى)", dep_date="تاريخ المغادرة", ret_date="تاريخ العودة", budget="الميزانية (NOK)", travelers="المسافرون", trip="نوع الرحلة", extra="طلبات إضافية", extra_ph="رحلة مباشرة، فندق شاطئي...", btn="🔍 احصل على خطة السفر", trips=["عطلة","رومانسي","باكباكينغ","عائلي","أعمال","نهاية أسبوع"], spinner="الذكاء الاصطناعي يخطط لرحلتك... ✈️", flights="✈️ أرخص الرحلات – ابحث الآن", hotels="🏨 الفنادق – احجز الآن", upgrade="⭐ ترقية – ٩٩ كرون/شهر", promo="🎟️ رمز الترويج", promo_ph="أدخل الرمز...", promo_ok="✅ تم قبول الرمز!", free_left="متبقي {n} بحث مجاني", free_none="❌ تم الوصول للحد المجاني", premium="✅ عضو مميز", unlimited="وصول غير محدود", err_limit="❌ لقد استخدمت بحثك المجاني!", upgrade_cta="⭐ قم بالترقية للوصول غير المحدود", btn_upgrade="٩٩ كرون/شهر – وصول غير محدود", result="✅ خطة السفر جاهزة: {o} إلى {d} ({n} ليلة)", tip_fly="نصيحة: افتح الأربعة وقارن. احجز قبل 6-8 أسابيع.", aff="روابط تابعة: قد نتلقى عمولة – لا تكلفة إضافية عليك."),
    "🇵🇰 اردو":     dict(ai="URDU", from_city="روانگی کا شہر", to_city="منزل کا شہر", iata_from="IATA کوڈ (روانگی)", iata_to="IATA کوڈ (منزل)", dep_date="روانگی کی تاریخ", ret_date="واپسی کی تاریخ", budget="بجٹ (NOK)", travelers="مسافران", trip="سفر کی قسم", extra="اضافی خواہشات", extra_ph="براہ راست پرواز، بیچ ہوٹل...", btn="🔍 AI سفری پلان حاصل کریں", trips=["چھٹی","رومانوی","بیک پیکنگ","خاندانی","کاروباری","ویک اینڈ"], spinner="AI آپ کا سفر پلان کر رہا ہے... ✈️", flights="✈️ سستی پروازیں – ابھی تلاش کریں", hotels="🏨 ہوٹل – ابھی بک کریں", upgrade="⭐ اپگریڈ – ۹۹ کرون/ماہ", promo="🎟️ پرومو کوڈ", promo_ph="کوڈ درج کریں...", promo_ok="✅ کوڈ قبول ہو گیا!", free_left="{n} مفت تلاش باقی ہے", free_none="❌ مفت حد ختم ہو گئی", premium="✅ پریمیم ممبر", unlimited="لامحدود رسائی", err_limit="❌ آپ نے اپنی مفت تلاش استعمال کر لی!", upgrade_cta="⭐ لامحدود رسائی کے لیے اپگریڈ کریں", btn_upgrade="۹۹ کرون/ماہ – لامحدود رسائی", result="✅ سفری پلان تیار: {o} سے {d} ({n} راتیں)", tip_fly="مشورہ: چاروں کھولیں اور موازنہ کریں۔ 6-8 ہفتے پہلے بک کریں۔", aff="ایفیلیٹ لنکس: ہمیں کمیشن مل سکتا ہے – آپ کے لیے کوئی اضافی خرچ نہیں۔"),
}

st.set_page_config(page_title="AI Travel Planner", page_icon="✈️", layout="centered")

st.markdown("""
<script>
(function() {
  // Manifest
  var link = document.createElement('link');
  link.rel = 'manifest';
  link.href = '/app/static/manifest.json';
  document.head.appendChild(link);

  // Theme color
  var tc = document.createElement('meta');
  tc.name = 'theme-color';
  tc.content = '#1f77b4';
  document.head.appendChild(tc);

  // Apple PWA
  var aw = document.createElement('meta');
  aw.name = 'apple-mobile-web-app-capable';
  aw.content = 'yes';
  document.head.appendChild(aw);

  var at = document.createElement('meta');
  at.name = 'apple-mobile-web-app-title';
  at.content = 'Travel AI';
  document.head.appendChild(at);

  var ai = document.createElement('link');
  ai.rel = 'apple-touch-icon';
  ai.href = '/app/static/icon-192.svg';
  document.head.appendChild(ai);

  // Service Worker
  if ('serviceWorker' in navigator) {
    navigator.serviceWorker.register('/app/static/sw.js');
  }

  // Android install prompt
  window.addEventListener('beforeinstallprompt', function(e) {
    e.preventDefault();
    var btn = document.getElementById('pwa-install-btn');
    if (btn) {
      btn.style.display = 'block';
      btn.addEventListener('click', function() { e.prompt(); });
    }
  });
})();
</script>
""", unsafe_allow_html=True)

if "uses" not in st.session_state:
    st.session_state.uses = 0
if "paid" not in st.session_state:
    st.session_state.paid = False

if st.query_params.get("paid") == "1":
    st.session_state.paid = True

with st.sidebar:
    st.title("✈️ AI Travel Planner")
    lang = st.selectbox("🌍 Language / Språk", list(LANG.keys()), index=0)
    L = LANG[lang]
    st.divider()
    if st.session_state.paid:
        st.success(L["premium"])
        st.caption(L["unlimited"])
    else:
        promo_input = st.text_input(L["promo"], placeholder=L["promo_ph"])
        if promo_input and promo_input.strip().lower() == PROMO_CODE.lower():
            st.session_state.paid = True
            st.success(L["promo_ok"])
            st.rerun()
        left = max(0, FREE_LIMIT - st.session_state.uses)
        if left > 0:
            st.info(f"🔍 {L['free_left'].format(n=left)}")
        else:
            st.error(L["free_none"])
        st.link_button(L["upgrade"], STRIPE_URL, use_container_width=True)
    st.divider()
    st.caption("Partnere: Kayak, Booking.com, Momondo")

st.title("✈️ AI Travel Planner")

with st.form("f"):
    c1, c2 = st.columns(2)
    with c1:
        origin = st.text_input(L["from_city"], value="Oslo")
        oi     = st.text_input(L["iata_from"], value="OSL", help="OSL=Oslo BGO=Bergen TRD=Trondheim")
    with c2:
        dest = st.text_input(L["to_city"], value="Dubai")
        di   = st.text_input(L["iata_to"], value="DXB", help="DXB=Dubai LHR=London BCN=Barcelona")
    c3, c4 = st.columns(2)
    with c3:
        dep = st.date_input(L["dep_date"], value=date.today() + timedelta(days=30), min_value=date.today())
        ret = st.date_input(L["ret_date"], value=date.today() + timedelta(days=37), min_value=date.today())
    with c4:
        budget = st.number_input(L["budget"], 500, 200000, 5000, 500)
        adults = st.slider(L["travelers"], 1, 6, 1)
    ttype = st.selectbox(L["trip"], L["trips"])
    extra = st.text_input(L["extra"], placeholder=L["extra_ph"])
    go = st.form_submit_button(L["btn"], use_container_width=True)

if go:
    if not st.session_state.paid and st.session_state.uses >= FREE_LIMIT:
        st.error(L["err_limit"])
        st.markdown(f"### {L['upgrade_cta']}")
        st.link_button(L["btn_upgrade"], STRIPE_URL, use_container_width=True)
        st.stop()

    st.session_state.uses += 1
    nights = (ret - dep).days

    prompt = f"""You are the world's best travel consultant. Answer in {L['ai']}.
Route: {origin} ({oi}) to {dest} ({di})
Dates: {dep} to {ret} ({nights} nights)
Budget: {budget} NOK for {adults} person(s) (flights only)
Trip type: {ttype}
Extra wishes: {extra or 'none'}

Provide a travel plan with these sections:
## Price estimate
Estimate round-trip flight price per person in NOK. Best airlines. Is the budget realistic?
## Best dates & tips
Are the chosen dates good? Cheapest weekdays? When to book?
## 3 concrete saving tips
Specific tips for this exact route.
## About the destination
Climate on travel dates. 3 must-see places. Local tips on food & transport.
## Hotel tips
3 recommended areas to stay in {dest} for {ttype}. Estimated hotel price per night in NOK.
## Score 1-10
Give the trip a score with reasoning."""

    with st.spinner(L["spinner"]):
        try:
            r = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}])
            ai_text = r.choices[0].message.content
        except Exception as e:
            st.error(f"Error: {e}")
            st.stop()

    st.success(L["result"].format(o=origin, d=dest, n=nights))
    st.divider()
    st.markdown(ai_text)
    st.divider()

    st.subheader(L["flights"])
    ds = dep.strftime("%y%m%d")
    rs = ret.strftime("%y%m%d")
    c1, c2 = st.columns(2)
    with c1:
        st.link_button("🔍 Google Flights", f"https://www.google.com/travel/flights?hl=no#flt={oi}.{di}.{dep}*{di}.{oi}.{ret};c:NOK", use_container_width=True)
        st.link_button("✈️ Skyscanner", f"https://www.skyscanner.net/transport/flights/{oi.lower()}/{di.lower()}/{ds}/{rs}/?adults={adults}&currency=NOK", use_container_width=True)
    with c2:
        st.link_button("🛫 Kayak", f"https://www.kayak.com/flights/{oi}-{di}/{dep}/{ret}/{adults}adults?sort=price_a", use_container_width=True)
        st.link_button("💰 Momondo", f"https://www.momondo.no/flight-search/{oi}-{di}/{dep}/{ret}/{adults}adults", use_container_width=True)
    st.caption(L["tip_fly"])

    st.divider()

    st.subheader(L["hotels"])
    checkin  = str(dep)
    checkout = str(ret)
    book_base = f"https://www.booking.com/searchresults.html?ss={dest}&checkin={checkin}&checkout={checkout}&group_adults={adults}&no_rooms=1"
    book_url  = f"{book_base}&aid={BOOKING_AFF}" if BOOKING_AFF else book_base
    c1, c2 = st.columns(2)
    with c1:
        st.link_button("Booking.com", book_url, use_container_width=True)
        st.link_button("Hotels.com", f"https://www.hotels.com/search.do?destination={dest}&startDate={checkin}&endDate={checkout}&adults={adults}", use_container_width=True)
    with c2:
        st.link_button("Hostelworld", f"https://www.hostelworld.com/search?search_keywords={dest}&dateFrom={checkin}&dateTo={checkout}&number_of_guests={adults}", use_container_width=True)
        st.link_button("Airbnb", f"https://www.airbnb.com/s/{dest}/homes?checkin={checkin}&checkout={checkout}&adults={adults}", use_container_width=True)
    st.caption(L["aff"])

st.divider()
st.markdown("<center><small>✈️ AI Travel Planner – Powered by OpenAI GPT-4o-mini</small></center>", unsafe_allow_html=True)
