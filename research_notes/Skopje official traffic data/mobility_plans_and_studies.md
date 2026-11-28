# Official transport master plans, mobility studies and O-D surveys for the City of Skopje

Scope: official planning studies (city, ministry, IFIs) that could supply demand data (O-D matrices, trip rates, modal split, zones, VISUM/VISSIM models, link counts) for calibrating a SUMO model of Skopje. Research date: 2026-11-28.

**Overall bottom line:** No official O-D matrix, household travel survey dataset, zone system or transport model for Skopje is publicly downloadable. The only city-wide demand study is **IDOM S.A., "Traffic and Transport System of the City of Skopje" (2011)**. It reportedly includes a microsimulation model and supplied the 2010 modal split, but it was never published. A 2021 EBRD report still calls it the most recent traffic study. The newer studies (2020 Bus Restructuring Study, 2023 SUMP tender, GUP 2022-2032 traffic study) were cancelled, are unfinished, or their outputs have not been published. Any usable model or matrix would have to be **requested** from the City of Skopje Traffic Department (Сектор за сообраќај), the Ministry of Transport (MTC/МТВ), or JSP Skopje.

---

## Q1. Skopje Sustainable Urban Mobility Plan (SUMP / ПОУТ / ПОУМ): does it exist, when, who prepared it, what data?

### Takeaway
Yes. Skopje's first plan, the "Sustainable Urban Transport Plan" (SUTP/SUMP, ПОУТ), was prepared in 2011 under the EU FP7 CIVITAS RENAISSANCE project by a team from "St. Kliment Ohridski" University, Bitola, led by Prof. Nikola Krstanoski, and adopted by the City Council in 2011. A 2013 version was published by the city. It is a qualitative policy document: 8 groups of measures, with no O-D matrices, zone systems or model outputs. An EU IPA II-funded tender for a new SUMP (2020 to 2023) was **cancelled in May 2025**. I found no evidence that a new SUMP has been adopted since.

### Cited Findings
- **2011 SUTP, preparation:** Skopje created a "Sustainable Urban Transport Plan (SUTP)" under CIVITAS RENAISSANCE (CIVITAS budget for Skopje EUR 324,780). The steps were: review best practice, collect existing traffic data and data on historic sites, write a draft SUTP, consult stakeholders, and submit the final plan to the City of Skopje in September 2011. 86% of stakeholders supported the plan. The measure leader was Nikola Krstanoski (University "St. Kliment Ohridski", Bitola). — [CIVITAS case study (ICLEI/CIVITAS VANGUARD)](https://civitas.eu/sites/default/files/civitas-case-study-planning-sustainable-transport-skopje.pdf)
- **Adoption:** The City's 2019 cycling plan says the ПОУТ was prepared within RENAISSANCE (EU FP7) and "усвоен од Советот на Град Скопје во 2011 година" (adopted by the City Council in 2011). It contains 8 groups of measures; the cycling measure has 24 activities. The plan is linked at http://www.skopje.gov.mk/Uploads/SUMP%20Skopje%2014%2004%202013.pdf. — [City of Skopje, План за унапредување на велосипедскиот сообраќај 2019–2021](https://skopje.gov.mk/media/4370/predlog-plan-za-unapreduvanje-na-velosipedski-soobrakaj-2019-2021.pdf)
- **2013 SUMP PDF, content:** The 2013 document "City of Skopje Sustainable Urban Mobility Plan" is no longer on skopje.gov.mk but is archived at the Wayback Machine. It is a 56-page scanned PDF (image only, created 14 Apr 2013) under FP7 grant agreement no. 219120. The team: Prof. Dr. Nikola Krstanoski (team leader), Prof. Dr. Kristi Bombol, Prof. Dr. Ivo Dukoski, Assoc. Prof. Vaska Atanasova, Assoc. Prof. Verica Dančevska, Daniela Koltovska Nečoska and others, from the Faculty of Technical Sciences (Bitola) and the City of Skopje Traffic Department. Its 8 measures are: coordinated land use and transport planning, promotion of public transport, traffic calming, cycling and walking, parking management, transport in cultural-historical heritage areas, freight management, and behaviour change. Pages 1–27, which I inspected visually, contain only policy text, photos and one map of suggested transport terminal locations. They contain **no modal split tables, O-D matrices, trip rates or traffic counts**. One qualitative figure: buses lose "on average 10–20% of the total movement from terminus to terminus" waiting at red lights. — [Wayback archive of SUMP Skopje 14 04 2013.pdf](http://web.archive.org/web/20160620124734/http://www.skopje.gov.mk/Uploads/SUMP%20Skopje%2014%2004%202013.pdf)
- A 2021 EBRD-commissioned study also says "The City of Skopje adopted its first Sustainable Urban Mobility Plan (SUMP) in 2011". Measures implemented since include bus fleet renewal, AVL/real-time information, smart ticketing, cycling infrastructure and a real-time traffic control centre. — [ENOVA for EBRD, Impact on the Use of Public Transport due to COVID-19 in the Western Balkans (28 Aug 2021)](https://enova.ba/wp-content/uploads/2025/02/Study_Impact-of-the-Pandemic-on-Public-Transport.pdf)
- A GEF article describes the SUMP as "launched in 2011" and says the cycling targets were pursued within it. — [Green European Foundation / Oikos, "Cities as Places of Hope: Skopje"](https://gef.eu/wp-content/uploads/2022/04/GEF_Oikos_Article_Skopje-2.pdf)
- **New SUMP tender, 2020–2023:**
  - The EBRD GCAP (2020) refers to "the planned Bus Restructuring and SUMP commissions currently under tender". — [EBRD Green City Action Plan Skopje 2020 (copy hosted by toest.bg)](https://www.toest.bg/content/files/assets/Uploads/PDF/eed13bf42e/Skopje-GCAP-final-eng.pdf)
  - The Transport Community (2021) wrote that consultants were being engaged to prepare the Skopje SUMP, "financed under IPA 2 (national envelope). The tender was launched in 2020 and the consultant is expected to start work in the 4th quarter of 2021." — [Transport Community, GAP analysis: Strategy for Sustainable and Smart Mobility in the Western Balkans (2021)](https://www.transport-community.org/wp-content/uploads/2021/07/GAP-Analysis-STRATEGY-FOR-SUSTAINABLE-AND-SMART-MOBILITY-IN-THE-WESTERN-BALKANS.pdf)
  - The CFCD (Ministry of Finance) portal lists "Preparation of Sustainable URBAN MOBILITY PLAN (SUMP) for Skopje, including Action plan and guidelines": ref. NEAR/SKP/2022/EA-RP/0169, IPA II (2014–2020) Transport, published 22.02.2023, status **Cancelled**, last updated 15.05.2025. This comes from a search-engine snippet; the page itself failed the TLS check when fetched. — [CFCD tender 302](https://cfcd.finance.gov.mk/tenders/publicTender/detailedTender/302?tab=latestPublications); also listed at [BiddingSource](https://www.biddingsource.com/tenders/5382684), closing date 28 Apr 2023, OJ ref. 2023/S 038-111024 (per snippet; the page itself would not load).
- **Institutional status:** The City's Traffic Sector has a unit responsible for developing, monitoring and evaluating the SUMP. — [City of Skopje, Сектор за сообраќај](https://skopje.gov.mk/mk/skopje/administracija/sektor-soobrakjaj/) (search snippet)
- An NGO (Eden) stated that the city is "во процес на изработка на План за одржлива мобилност на Скопје (SUMP)" and has "немаме сеопфатна сообраќајна студија ниту податоци за оптимизација на јавниот транспорт" (no comprehensive traffic study, nor data for optimising public transport). The statement is undated in the snippet. — [Eden.org.mk](https://eden.org.mk/%D0%BF%D1%80%D0%BE%D1%82%D0%B5%D1%81%D1%82-%D0%BD%D0%B0-%D0%B7%D0%B5%D0%BB%D0%B5%D0%BD-%D1%85%D1%83%D0%BC%D0%B0%D0%BD-%D0%B3%D1%80%D0%B0%D0%B4/)

### Inferences
- The 2011/2013 SUMP is useful only as policy context: it names the main corridors and the proposed terminal and P+R locations. It gives nothing for demand calibration. Its quantitative inputs probably came from the parallel IDOM 2011 study (see Q3).
- The cancelled 2023 tender explains why no recent household survey exists. Standard SUMP terms of reference include a household survey and corridor counts ([MobiliseYourCity model ToR](https://www.mobiliseyourcity.net/sites/default/files/2020-04/MYC_SUMP_Model_ToR_EN_Final_April2020_0.pdf)), so a future SUMP would be the natural source of such data.

### Gaps
- I could not confirm whether a "SUMP update 2019" exists (the GEF article implies an upgrade in 2019); no document was found.
- I could not obtain the full terms of reference of the cancelled IPA SUMP tender, or the reason for cancellation.
- The second half (pp. 28–56) of the 2013 scanned PDF was not inspected. It appears to be the Macedonian-language version of the same summary. No OCR tool was available.

---

## Q2. JICA "Study on Urban Transport Master Plan for Skopje" (~2009): does it exist, what data, availability?

### Takeaway
**I found no evidence that JICA ever produced an urban transport master plan for Skopje.** Searches of openjicareport.jica.go.jp returned only a JICA preparatory study and EIA for a Skopje **wastewater** treatment plant. The study the brief assumed probably does not exist, or it may be a confusion with JICA's Tirana or Bishkek studies.

### Cited Findings
- The only Skopje-related JICA report found on the JICA open report library is an EIA-related document for a wastewater treatment project, prepared with the local firm TEHNOLAB Ltd Skopje. — [openjicareport 11945235_05.pdf](https://openjicareport.jica.go.jp/pdf/11945235_05.pdf)
- JICA urban transport reports in the Balkans/Central Asia surfaced instead for Tirana (2012 urban planning) and Bishkek (2013 transport study). — [JICA Bishkek final report summary](https://openjicareport.jica.go.jp/pdf/12127577.pdf); [JICA open report 1000040831](https://openjicareport.jica.go.jp/pdf/1000040831.pdf)
- A 2009 City of Skopje bulletin says the City and the Ministry of Transport and Communications had tendered and selected a design firm to prepare a traffic study for the city. This is consistent with the IDOM 2011 study, not JICA. — [City of Skopje bulletin "Сто дена за Скопје" no. 6, 23.07.2009](https://skopje.gov.mk/media/4128/grad-skopje-br6-juli-2009.pdf) (search snippet)

### Inferences
- The "2009 traffic study" the brief has in mind is most likely the IDOM study tendered in 2009 and delivered in 2011 (Q3).

### Gaps
- I did not search JICA's Japanese-language catalogue. A JICA Skopje transport study cannot be ruled out with complete certainty, but none appears in English searches of its open report library.

---

## Q3. The city-wide traffic study (IDOM 2011) and the GUP traffic study: data contents and availability

### Takeaway
The key official demand study is **IDOM S.A. (Spain), "Traffic and Transport System of the City of Skopje" / "Студија за сообраќајниот систем во градот Скопје" (2011)**. It was commissioned by the City of Skopje, reportedly with the Ministry of Transport (tender 2009). It produced the 2010 modal split and a microscopic simulation model of current and forecast demand. It is **not published**; only secondary citations exist. Earlier studies were INPUMA (2000) and the Yugoslav Institute of Urbanism (1981). The traffic study for the new **ГУП Скопје 2022–2032** was still not delivered as of October 2023.

### Cited Findings
- **IDOM 2011, citation and modal-split source:** The City's cycling plan cites "Студија за сообраќајниот систем во градот Скопје; IDOM, 2011", "Студија за сообраќајот во Скопје, INPUMA, 2000" and "Студија за развој на системот за јавен градски превоз до 2000 година, Југословенски институт за урбанизам, 1981" as sources for its modal-split evolution chart. It states that bicycle share was 1.4% of all trips in 2010, 1.9% in 2000 and 4.2% in 1981. — [City of Skopje cycling plan 2019–2021](https://skopje.gov.mk/media/4370/predlog-plan-za-unapreduvanje-na-velosipedski-soobrakaj-2019-2021.pdf)
- **IDOM 2011, model:** Academic papers cite "IDOM, SA.: Traffic and Transport System of the City of Skopje. Study. Spain: IDOM, SA, 2011". The authors include City of Skopje Traffic Department staff (Koltovska Nečoska, Pavleski) together with Ivanjko (Zagreb). They describe the study as "based on microscopic traffic simulation of current and forecasted traffic demand and in-depth analysis of traffic flow". — [Koltovska, Ivanjko, Pavleski, "Creating Infrastructure for Urban Mobility: Case Study of Skopje", PROMET 30(4), 2018](https://www.researchgate.net/publication/327578299_Creating_Infrastructure_for_Urban_Mobility_Case_Study_of_Skopje); [UKLO eprint](https://eprints.uklo.edu.mk/5716/1/2675)
- **IDOM 2011 is still the latest:** A 2025 regional public transport study states that "the last traffic study developed for Skopje dates back to 2011". This comes from a search snippet; I did not fetch the source to confirm its wording.
- **Other Skopje traffic studies:** A 2014 traffic study for the central urban area (Bul. Goce Delčev) is cited in the same literature. — search-result summary of the [PROMET 2018 paper](https://hrcak.srce.hr/205391)
- **1965 legacy:** The primary street network of the current GUP is largely based on the traffic matrix set by the 1965 plan. — [Porta3, Водич низ ГУП на град Скопје](https://www.porta3.mk/aiae%C3%B7-iec-aoi-ia-adaa-neii%C2%BCa-iaiaiao-a-ca-ada%C2%83aieoa-a-iniaaii-ca-nodo%C3%B7ieoa-eeoa-ai-iiooeieoa-e-ieaiadeoa/) (search snippet)
- **New GUP 2022–2032 traffic study:**
  - Makfax (12 Oct 2023) reports 20 background studies for the new GUP. The **traffic study (сообраќајна студија) was one of three still outstanding**, and the Agency for Spatial Planning was waiting for the City (the client) to deliver it.
  - The GUP is prepared by the Agency for Spatial Planning; the planning programme was by Miroslav Grchev's team at the Faculty of Architecture.
  - Total cost is over EUR 3 million; the City's share is 164,835,200 MKD. The procedure started in early 2021 and is "more than a year late". — [Makfax, "Новиот ГУП за Скопје од над три милиони евра е заглавен…", 12.10.2023](https://makfax.com.mk/makedonija/skopje/%D0%B2%D0%B8%D0%B4%D0%B5%D0%BE-%D0%BD%D0%BE%D0%B2%D0%B8%D0%BE%D1%82-%D0%B3%D1%83%D0%BF-%D0%B7%D0%B0-%D1%81%D0%BA%D0%BE%D0%BF%D1%98%D0%B5-%D0%BE%D0%B4-%D0%BD%D0%B0%D0%B4-%D1%82%D1%80%D0%B8-%D0%BC/)
  - The GUP 2022–2032 procedure is described by the Association of Architects. — [marh.mk, "Започната постапката за нов ГУП / Скопје 2022-2032"](https://marh.mk/gup-skopje-2022-32/)
- **National VISUM model:** The EU IPA 2024–2027 transport programme annex states that the Public Enterprise for State Roads (PESR) uses a "Traffic model operated using VISSUM software (owned by MOTC)". PESR also carries out traffic volume measurements on the state road network. — [EU Financing Agreement Annex I, multiannual operational programme on transport for North Macedonia 2024–2027](https://portal.mdt.gov.mk/post-body-files/ipa-2021-2027-file-LK6A.pdf)

### Inferences
- The IDOM 2011 study is the most likely source of an official Skopje zone system, O-D matrix and calibrated network, plus a microsimulation model, probably Aimsun or VISSIM given IDOM's practice; the software was not confirmed. Its demand base year is around 2010, so it is old. It is not public and would need a formal request to the City of Skopje Traffic Department. The PROMET 2018 authors work there and may be the practical contact.
- The national MTC VISUM model covers the state road network. It probably includes the Skopje ring road and approaches, which could provide external/through-traffic boundary demand for a SUMO model. It is not public.
- The GUP 2022–2032 traffic study, once completed, would be the most recent official model. Its status after Oct 2023 is unknown.

### Gaps
- I found no public copy, table of contents or data summary of IDOM 2011: no number of zones, survey sample, daily trips or peak-hour share.
- The modelling software of IDOM 2011 is not confirmed.
- The completion status of the GUP 2022–2032 traffic study after Oct 2023 is unknown.
- I did not establish whether the MTC VISUM model includes an urban Skopje sub-model.

---

## Q4. World Bank, EBRD, UNDP, EIB, GIZ studies (GCAP, BRT, bus restructuring)

### Takeaway
EBRD is the main IFI active in Skopje transport:
- **Green City Action Plan (2020).** It has no quantitative transport baseline: no modal split or trip data.
- **Bus Restructuring Study (2020 tender).** It included a demand study, but no outputs have been published.
- **GrCF2 BRT project.** EUR 70 m, Line 1 east–west and Line 2 north–south. The feasibility and demand work is not public.

UNDP funded climate/emissions work ("Отпорно Скопје" 2017, STUTRA 2017). It notes that **vehicle-km are not collected by any Macedonian institution**. I found no World Bank, EIB or GIZ Skopje urban-mobility study in the searches run.

### Cited Findings
- **EBRD GCAP Skopje (2020):** It covers six sectors including urban transport (section 5.1). Transport content is qualitative ("dominance of fossil fuelled private vehicles"). The only figure is that diesel vehicles make up 46% of the fleet (last data 2016).
  - Actions with costs: TR-1 transport planning, decision making, data collection and monitoring (EUR 100k + 200k + 100k). TR-2 traffic management/LEZ. TR-3 BRT (EUR 90 m) plus a "database for monitoring and mobility improvements" (EUR 1.05 m). TR-4 walking/cycling. TR-5 cleaner fleet.
  - It mentions the city's urban master plan 2022–2032. It has no modal split table, trip numbers or O-D data. — [EBRD Skopje GCAP 2020 (PDF copy)](https://www.toest.bg/content/files/assets/Uploads/PDF/eed13bf42e/Skopje-GCAP-final-eng.pdf)
- **EBRD Bus Restructuring Study (BRS):**
  - Tendered 12 March 2020 (closing 20 May 2020) by PTE (JSP) Skopje, with the City of Skopje as contact. EBRD Project 50185 "GrCF Skopje Bus", funded from the EBRD Shareholder Special Fund.
  - Scope: public transport sector review, **a demand study and a new bus network plan** including bus priority lanes, an operational strategy, an investment plan, and a tariff/ticketing review. Three network variants: bus only; bus + BRT Line 1; bus + BRT Lines 1 and 2.
  - The notice does not mention household or O-D surveys, counts or model software. — [EBRD ECEPP notice 8066791](https://ecepp.ebrd.com/delta/viewNotice.html?locale=fr&displayNoticeId=8066791)
- **EBRD GrCF2 Skopje BRT (Project 51752):** Disclosed 16 Apr 2020, approved 18 Nov 2020, status "Disbursing". Two dedicated-lane lines, Line 1 east–west and Line 2 north–south; a feasibility study for Line 2 is listed as planned technical cooperation. The PSD gives no corridor length, ridership or traffic data. — [EBRD PSD 51752](https://www.ebrd.com/home/work-with-us/projects/psd/51752.html)
  - The EUR 70 m EBRD loan is to be transferred by the Government to the City. A 2026 report gives February 2029 as the completion deadline. — [MIA, "Nikoloski: Gov't to back Skopje's BRT project with EUR 70 million, Feb 2029…"](https://mia.mk/story/nikoloski-govt-to-back-skopjes-brt-project-with-eur-70-million-feb-2029-set-as-completion-deadline)
  - The BRT ESAP (13 pages) on skopje.gov.mk is an environmental/social action plan only. It contains no demand data. — [City of Skopje, ESAP BRT (EN)](https://skopje.gov.mk/media/6815/esap-brt-eng.pdf)
  - BRT ridership figures quoted in the media are campaign statements, not study outputs. For example, an SDSM mayoral candidate said 65,000 passengers/day and a 13 km first line from Gjorče Petrov to Aerodrom. — [MIA, "Shukova: BRT system to transport 65,000 passengers daily"](https://mia.mk/en/story/shukova-brt-system-to-transport-65000-passengers-daily)
  - A University paper summarises the BRT Line 1 study, which tested alignment alternatives. — [ResearchGate, "Introducing BRT as Mass Public Transportation System for City of Skopje"](https://www.researchgate.net/publication/416330051_Introducing_BRT_Bus_Rapid_Transit_as_Mass_Public_Transportation_System_for_City_of_Skopje)
- **EBRD/CIVITAS traffic control:** Using RENAISSANCE as a springboard and EBRD funding, Skopje expanded its traffic management control centre from 28 to 100 signalised crossings, and bus real-time information from 10 to 80 displays and from 40 to 400 buses. — [CIVITAS case study](https://civitas.eu/sites/default/files/civitas-case-study-planning-sustainable-transport-skopje.pdf)
- **EBRD/ENOVA COVID public transport study (2021):** Prepared for EBRD with support from the CEI Fund (Italy). Skopje figures:
  - Population 546,824 (2016); area 571.5 km².
  - "More than 100,000 people from surrounding rural municipalities… enter and exit the city daily, mostly using their private cars (90%). Almost 190,000 cars commute through Skopje on a daily basis."
  - Daily commuters into Skopje estimated at over 90,000.
  - PTE Skopje provides about 75% of public transport services; there are at least 4,000 taxis, about 2,400 of them licensed.
  - These figures are given without a primary survey source. The study also cites a Nov 2020 online survey: public transport users −55.43% during COVID, car users +21.56%. — [ENOVA/EBRD 2021](https://enova.ba/wp-content/uploads/2025/02/Study_Impact-of-the-Pandemic-on-Public-Transport.pdf)
- **UNDP / City climate studies:**
  - A MANU/UNDP paper on Skopje transport emissions says the average km driven by vehicles "не се собира од страна на институциите во Р. Македонија" (is not collected by institutions in North Macedonia). The authors derived it from the 2012 energy balance in the City's climate strategy **"Отпорно Скопје" (Resilient Skopje, 2017)** using the MARKAL-Skopje model.
  - It also cites **STUTRA** ("Студија за секторот транспорт, анализа на политики и мерки", 2017).
  - Fleet facts: Skopje has about 36% of North Macedonia's registered vehicles. Registered vehicles grew 15.3% from 2012 to 2016; passenger cars are about 88% of the fleet; the diesel share of cars rose from 25% (2012) to 38% (2016); bus numbers fell 10%. — [Dedinec et al. (MANU, FINKI, UNDP Skopje), "Транспортот во Скопје – реалност и предизвици"](https://repository.ukim.mk/bitstream/20.500.12188/26415/1/%5b3%5d.pdf)
  - STUTRA itself (national transport sector study, 2017). — [klimatskipromeni.mk STUTRA PDF](https://api.klimatskipromeni.mk/data/rest/file/download/ef46f9e40267304f78fea6fe58d5bf578116947a96ccbf2575333648209b4ade.pdf)
- **GIZ:** GIZ's regional "Sustainable Urban Mobility in SEE Countries II" project supported SUMPs for **Sarajevo and Tirana (2020)**, not Skopje. Skopje's SUMP was instead to be funded under IPA 2. — [Transport Community GAP analysis 2021](https://www.transport-community.org/wp-content/uploads/2021/07/GAP-Analysis-STRATEGY-FOR-SUSTAINABLE-AND-SMART-MOBILITY-IN-THE-WESTERN-BALKANS.pdf)

### Inferences
- The EBRD Bus Restructuring Study and BRT feasibility study almost certainly contain recent (2020–2022) public transport demand data: boardings, line loads, and possibly a PT O-D matrix or a transport model. They are not disclosed and would have to be requested from the City of Skopje / JSP, or from the EBRD PIU.
- The "190,000 cars commute daily" figure (ENOVA 2021) can serve as a rough order-of-magnitude check on cordon inflows, but it has no primary-source provenance.

### Gaps
- Outputs of the BRS (2020) and the BRT feasibility studies: whether they were completed, and their demand figures.
- No World Bank, EIB or UNDP *urban mobility* study for Skopje was found. I did not run dedicated searches of documents.worldbank.org or eib.org, so their absence is not confirmed.
- The EBRD BRT Board Report and NTS PDFs (linked from PSD 51752) were not downloaded. They may contain corridor length and demand figures.
- Skopje Smart City strategy: not researched within the tool budget.
- Tram/LRT studies (the GCAP refers to "the alignment of the planned LRT") were not found.

---

## Q5. Published modal split, trip length and vehicle-km figures for Skopje

### Takeaway
The only official-study modal split is for **2010**, from IDOM 2011. Three secondary sources give slightly different numbers: walking ≈ 33.5–35%, public transport ≈ 30–34%, private car ≈ 28.4–33%, cycling ≈ 1–1.5%. Historical cycling shares are 4.2% (1981) and 1.9% (2000). I found no official figures for average trip length, trip rate per capita, peak-hour factor or vehicle-km. MANU/UNDP explicitly state that vehicle-km are not collected.

### Cited Findings
- **2010 modal split (GEF):** walking 35%, private cars 33%, public transport 30%, cycling 1.4%. A chart also shows 1980 and 2000. — [GEF/Oikos Skopje article](https://gef.eu/wp-content/uploads/2022/04/GEF_Oikos_Article_Skopje-2.pdf)
- **Modal split (CIVITAS, undated):** public transport 34%, walking 33.5%, private vehicles 28.4% (population "about 480,000"). No year or source given; probably the same IDOM 2010 data or the SUTP baseline. — [CIVITAS Skopje city page](https://civitas.eu/node/7897)
- **Modal split (ECF):** about 35% walking, 30% public transport, 33% car, about 1.5% cycling, with a 5% cycling target for 2020. — [European Cyclists' Federation, "Skopje joins the Cities for Cycling network"](https://ecf.com/node/1853) (search snippet)
- **Bicycle share over time:** 1.4% (2010), 1.9% (2000), 4.2% (1981), sourced from IDOM 2011, INPUMA 2000 and the Yugoslav Institute of Urbanism 1981. — [City of Skopje cycling plan 2019–2021](https://skopje.gov.mk/media/4370/predlog-plan-za-unapreduvanje-na-velosipedski-soobrakaj-2019-2021.pdf)
- **SUTP background:** only 1% of urban trips are by bicycle. Public transport passengers fell from 150 million (1989) to 45 million (2006). — [CIVITAS case study](https://civitas.eu/sites/default/files/civitas-case-study-planning-sustainable-transport-skopje.pdf)
- **Vehicle-km:** "просечниот број на километри кои ги поминуваат возилата, податок кој не се собира од страна на институциите" (average vehicle-km is not collected by institutions). It was estimated via MARKAL-Skopje from the 2012 energy balance. — [Dedinec et al., MANU/UNDP](https://repository.ukim.mk/bitstream/20.500.12188/26415/1/%5b3%5d.pdf)
- **COVID-era shifts (online survey, Nov 2020):** PT −55.43%, car +21.56%, walking +22.47%, cycling +20.88%. — [ENOVA/EBRD 2021](https://enova.ba/wp-content/uploads/2025/02/Study_Impact-of-the-Pandemic-on-Public-Transport.pdf)
- **Bus right-of-way:** buses lose 10–20% of terminus-to-terminus travel time at signals. — [SUMP Skopje 2013 (archived)](http://web.archive.org/web/20160620124734/http://www.skopje.gov.mk/Uploads/SUMP%20Skopje%2014%2004%202013.pdf)

### Inferences
- For SUMO calibration, the 2010 modal split (car share about 28–33% of all trips, roughly 45–50% of motorised trips) is the only defensible official figure. It is 15+ years old. Car ownership has grown since: registered vehicles rose 15.3% from 2012 to 2016, so the current car share is likely higher.
- The three versions (30/33/35 vs 34/33.5/28.4) probably differ because of rounding, or because some sources include "other" modes (taxi, motorcycle) in the private-vehicle share. The exact IDOM table should be cited if it can be obtained.

### Gaps
- I found no published official numbers for total daily trips, trips per person, average trip length or duration, peak-hour share/factor, zone system, or link counts for Skopje urban streets.
- No municipal AADT/ПГДС publication for Skopje city streets was found. Searches returned only Serbian, Croatian and Montenegrin national count reports. State-road counts by PESR exist per the EU IPA annex, but no Skopje publication was located.
- The 2018 PROMET paper (Koltovska Nečoska et al.) used real measured flow data on Skopje's most congested boulevard to calibrate a microsimulation. It may contain usable counts, but it is an academic source and was not opened here.

---

## Summary table of studies (for the report writer)

| Study | Author / funder | Year | Data relevant to SUMO | Public? | Usefulness |
|---|---|---|---|---|---|
| Traffic and Transport System of the City of Skopje | IDOM S.A. (Spain) for City of Skopje (tendered with MTC 2009) | 2011 | 2010 modal split; microsimulation of current and forecast demand; probably zones, O-D, counts (unconfirmed) | **No**: cited only | **High if obtainable** (request from City Traffic Dept.) |
| City of Skopje SUTP/SUMP | Univ. St. Kliment Ohridski Bitola (Krstanoski) & City; EU FP7 CIVITAS RENAISSANCE | 2011 (adopted), 2013 PDF | Policy measures only; terminal/P+R locations | Yes (archived scanned PDF) | Low (context only) |
| New SUMP for Skopje (IPA II) | EU IPA II / CFCD | Tender 2020–2023 | Would include survey/model | **Cancelled** May 2025 | None (does not exist) |
| EBRD Green City Action Plan Skopje | EBRD / City of Skopje | 2020 | Qualitative; diesel 46% of fleet; action costs | Yes (PDF) | Low |
| Bus Restructuring Study | EBRD SSF; client JSP Skopje | Tender 2020 | Demand study, new bus network, 3 BRT variants | Outputs not public | Medium–High for PT demand, if obtainable |
| GrCF2 BRT (Lines 1 & 2) feasibility/design | EBRD (EUR 70 m loan) | 2020– | Corridor demand (not disclosed) | No (only ESAP/PSD) | Medium, if obtainable |
| ГУП Скопје 2022–2032 traffic study | Agency for Spatial Planning / City / MTC | Not done as of Oct 2023 | Would be the newest official model | No | Potentially high (future) |
| MTC national VISUM model | Ministry of Transport (MOTC), used by PESR | Current | State roads, incl. Skopje approaches | No | Medium (external/through demand) |
| ENOVA COVID PT study | ENOVA for EBRD (CEI Fund) | 2021 | ~190,000 cars commute daily; >90,000 commuters; PT operator shares | Yes (PDF) | Low–medium (sanity checks) |
| Resilient Skopje climate strategy; STUTRA; MANU/UNDP paper | City of Skopje / UNDP / MANU | 2017–2018 | Fleet composition; vehicle-km estimated (not measured) | Yes | Low (emissions/fleet mix for SUMO vTypes) |
| Cycling plan 2019–2021 | City of Skopje | 2019 | Cycling modal share 1981/2000/2010; cites IDOM, INPUMA, 1981 studies | Yes | Low (but best citation trail) |
