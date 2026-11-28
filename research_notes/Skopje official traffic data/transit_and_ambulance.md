# Skopje public transport and emergency medical service (ambulance) data, for a SUMO ambulance-routing model

Research date: 2026-11-28. All figures carry their source URL. "Verified" means I fetched the page or file myself; "search snippet only" means the claim comes from a search-result summary and has not been checked against the page.

## Q1. JSP Skopje public transport: GTFS / open route and timetable data, fleet, lines, BRT, real-time tracking

### Takeaway
There is an **official, active static GTFS feed for JSP Skopje**. Modeshift, Inc. produces it (Modeshift runs JSP's SkopjeBus ticketing app), and the Mobility Database lists it as mdb-3045 and refreshes it daily. It has 106 routes, 1,435 stops, 4,270 weekday trips and full shapes, so it can go straight into SUMO's GTFS import. No licence is stated and I found no GTFS-Realtime feed. The BRT is planned (EBRD financing, 35 buses in phase 1, completion deadline February 2029) but not built.

### Cited Findings
**Official GTFS feed (main source for adding buses to SUMO)**
- Name: "JSP Skopje" GTFS Schedule (bus). Publisher/provider: JSP Skopje, with Modeshift as the feed producer. Mobility Database ID: mdb-3045. It is labelled "Official Feed" (official verification updated 17 Feb 2026) and its status is "Active". It has 106 bus routes, and the validator (v8.0.1) reported "No errors". The latest dataset is dated 27 Nov 2026, and the database fetches it daily. The page states no licence. — [Mobility Database mdb-3045](https://mobilitydatabase.org/feeds/gtfs/mdb-3045) (verified)
- Producer URL: `https://www.modeshift.app/api/v1/9814b106-2afe-47c8-919b-bdec6a5e521e/transport/gtfs/gtfs.zip`. Archived snapshot: `https://files.mobilitydatabase.org/mdb-3045/mdb-3045-202611270025/mdb-3045-202611270025.zip`. — [Mobility Database mdb-3045](https://mobilitydatabase.org/feeds/gtfs/mdb-3045) (verified)
- The Mobility Database held 11 snapshots, 18–27 Nov 2026, each 0.65–1.31 MB zipped. Its Seal of Reliability was earned 4 Sep 2026 and lost 9 Sep 2026. — [Mobility Database mdb-3045](https://mobilitydatabase.org/feeds/gtfs/mdb-3045) (verified)
- **My inspection of the 27 Nov 2026 snapshot** (downloaded from the archive URL above):
  - Files: agency, calendar, calendar_dates, feed_info, routes, shapes, stops, stop_times and trips. There is no frequencies.txt, so service is defined trip by trip.
  - Agency: `JSP`, agency_url `https://skopjebus.mk`, timezone Europe/Skopje. feed_info names the publisher as "Modeshift, Inc." with feed_start_date 20261120 and feed_end_date 20270126.
  - Counts: 106 routes (route_type 3 = bus), 1,435 stops (851 of them inside a central-Skopje box of lat 41.93–42.06, lon 21.32–21.55), 4,270 trips, 108,648 stop_times and 71,732 shape points.
  - All 4,270 trips belong to service_id 7, the Mon–Fri calendar. The Saturday (9) and Sunday (8) service IDs have no trips in this snapshot, so **the feed effectively contains weekday service only**.
  - Stop-time events per hour peak at about 6,500–6,900 between 06:00 and 16:00, with a low between 00:00 and 04:00. This gives an empirical weekday bus-activity profile.
  - Route short names include urban lines (2, 2А, 3Б, 4, 5, 7, …), night lines with an "Н" suffix (2Н, 5Н, 7Н, 22Н, 41Н, 50Н, 65ВН) and lines prefixed "П" (likely suburban/private-operator lines, e.g. П 11, П 19). — Source: the GTFS file above.
- Modeshift built JSP's fare and transit modernization, described as "end-to-end transit modernization in 3 months". — [Stevie Awards entry (Modeshift)](https://blog.stevieawards.com/hubfs/sate25%20GOLD%20PDFs/Judge-6014-Fare%20Innovation%20at%20Full%20Speed%20How%20Modeshift%E2%80%99s%20Flexible%20Platform%20Delivered%20End%20to%20End%20Transit%20Modernization%20in%203%20Months.pdf) (search snippet only)
- Academic precedent: a UKIM Faculty of Computer Science paper on converting JSP data to GTFS as open data ("Open Public Transport Data in MKD", about 2014). — [UKIM repository](https://repository.ukim.mk/bitstream/20.500.12188/17653/1/OpenPublicTransportDatainMKDv2.0.pdf); [handle](https://repository.ukim.mk:443/handle/20.500.12188/17653) (search snippet only)

**Real-time tracking and apps**
- SkopjeBus (iOS) is the official app. It offers real-time estimated departure and arrival times, trip planning, ticket purchase and validation. — [App Store: SkopjeBus](https://apps.apple.com/app/skopjebus/id6478974997) (search snippet only)
- An older JSP app, "ЈСП во движење", exists. — [App Store](https://apps.apple.com/us/app/%D1%98%D1%81%D0%BF-%D0%B2%D0%BE-%D0%B4%D0%B2%D0%B8%D0%B6%D0%B5%D1%9A%D0%B5/id1282186321?uo=4) (search snippet only)
- CIVITAS pilot: GPS on 30 buses, real-time displays at 10 stops, and a monitoring centre. The City and JSP then "started procedures" to extend it network-wide. — [CIVITAS: AVL and real-time passenger information, Skopje](https://civitas.eu/mobility-solutions/introduction-of-an-avl-system-and-real-time-passenger-information-at-bus-stops) (search snippet only)
- No public GTFS-Realtime feed or open GPS API appears on the Mobility Database page, which lists GTFS Schedule only. — [Mobility Database mdb-3045](https://mobilitydatabase.org/feeds/gtfs/mdb-3045) (verified)

**Third-party feeds**
- Moovit covers Skopje transit lines. A search summary said 39 routes and 533 stops, which is much smaller than the official GTFS. — [Moovit Skopje lines](https://moovitapp.com/index/en/public_transit-lines-Skopje-5876-1497507) (search snippet only, unverified)

**Lines, fleet and ridership (official statements via news)**
- JSP serves about **92 urban and suburban lines** with about **287 buses** in morning service. The fleet is **417 buses** (LAZ, Yutong, SANOS) plus **24 minibuses**, carrying about **47 million passengers/year**. The article is undated. — [civilmedia.mk / MIA](https://civilmedia.mk/?p=56224) (search snippet only)
- On 1 Apr 2025 the Government adopted a report on procuring **120 eco-friendly buses**, 80 of them urgently needed for JSP. — [MIA, 2025](https://mia.mk/story/public-transport-fleet-to-be-renewed-with-120-ecofriendly-buses) (search snippet only)
- Private operators run some lines under contract with JSP, and payment disputes have caused service stoppages. — [MIA: private buses to resume service](https://mia.mk/en/story/private-buses-to-resume-bus-service-tuesday-after-jsp-makes-partial-payment); [MIA: no public transport on Friday](https://mia.mk/en/story/no-public-transport-in-skopje-on-friday-as-jsp-staff-demand-payment-of-january-wages) (search snippet only)
- Older EBRD financing of low-emission buses for Skopje. — [EBRD 2019](https://www.ebrd.com/news/2019/ebrd-to-finance-lowemission-buses-for-skopje.html) (search snippet only)

**BRT**
- MIA, 13 Nov 2025: implementation was expected from mid-2026. Phase 1 is **35 buses** and EUR 44 million, phase 2 is EUR 22 million, and the EBRD is the financier. The Drachevo–Radishani route was not included. — [MIA 13 Nov 2025](https://mia.mk/story/brt-project-to-be-implemented-as-of-mid2026-with-necessary-adjustments) (verified)
- The Government backed the BRT with up to EUR 70 million and set **February 2029** as the completion deadline (March 2026). — [MIA: Nikoloski](https://mia.mk/story/nikoloski-govt-to-back-skopjes-brt-project-with-eur-70-million-feb-2029-set-as-completion-deadline) (search snippet only)
- EBRD 2021 announcement: "first BRT in Western Balkans". — [EBRD 2021](https://www.ebrd.com/home/news-and-events/news/2021/skopje-to-introduce-first-bus-rapid-transit-system-in-western-balkans.html) (search snippet only)
- The BRT is projected to carry 65,000 passengers/day. — [MIA: Shukova](https://mia.mk/en/story/shukova-brt-system-to-transport-65000-passengers-daily) (search snippet only)

### Inferences
- In SUMO, the GTFS can be imported with `tools/import/gtfs/gtfs2pt.py` against the Skopje OSM-derived net, which generates bus stops, routes and vehicles. Because the feed has weekday trips only, a weekday scenario is the natural choice.
- The GTFS has 106 route IDs while the press figure is 92 lines. The difference is likely because night ("Н") variants and some suburban "П" lines are counted separately. I have not verified this.
- The feed window is short (about 1–2 weeks of calendar dates, rolling), so archive the snapshot used in the thesis for reproducibility.

### Gaps
- **Licence/terms of use** of the GTFS feed: not stated anywhere I checked. Contact JSP or Modeshift before redistributing.
- jsp.com.mk could not be fetched because of a TLS certificate mismatch. I therefore did not verify the official line list or timetable PDFs ("возен ред") on JSP's own site.
- Transitland: not checked. Whether it mirrors mdb-3045 is unknown.
- No official current fleet/line count with a date for 2025–2026. The 92 lines / 417 buses figures are undated.
- No GTFS-RT or open AVL/GPS API found. Real-time positions appear to be app-only.
- BRT construction status as of Nov 2026 has not been confirmed.

## Q2. Skopje emergency medical service (194): organisation, stations, teams and vehicles, call volumes, response times

### Takeaway
The Skopje EMS has been run as a service inside **ЈЗУ Здравствен дом Скопје**. In Nov 2026 the Government approved separating it into a standalone **Центар за итна медицинска помош Скопје**, starting December 2026. Field capacity is very small: **5–6 (at most 7–8) teams per shift** and about **15 ambulances plus 5 home-visit vehicles** (2025). Measured numbers are scarce. The best one is from a 2019 UKIM study of 2018 data: **mean response time 36 min**, 88 emergency calls/day, 28 teams, 11 vehicles. A 2026 ministerial statement says waits of "up to 40 minutes" nationally. No legal response-time target exists. The legal standard is a minimum number of teams per population.

### Cited Findings
**Organisation and reform**
- The Government adopted the information on forming a standalone Center for Emergency Medical Assistance in Skopje, with its own management, budget and planning, as a pilot model. It is not yet operational. A national dispatch centre is planned to send the nearest free team (also not yet operational), along with national triage standards. Skopje currently runs "по пет медицински екипи" (five teams) per shift. — [skopjeinfo.mk, 24 Nov 2026](https://www.skopjeinfo.mk/itnata-pomosh-kje-dobie-nov-centar-i-sistem-za-povici-kadarot-ostanuva-najgolem-problem) (verified)
- The separation from Здравствен дом Скопје begins in December 2026. The current Skopje dispatch centre works "на граница на своите можности" (at the limit of its capabilities). The minister says success will be measured by the wait from calling **194** to the team's arrival. — [360stepeni.mk, 25 Nov 2026](https://360stepeni.mk/itnata-meditsinska-pomosh-vo-skopje-ke-se-izdvoi-od-zdravstveniot-dom-promenata-pochnuva-vo-dekemvri/) (verified)
- There are 100 new ambulances nationally, which should bring functional vehicles nationally to 200, plus 50 more through EU IPA 3. — [skopjeinfo.mk, 24 Nov 2026](https://www.skopjeinfo.mk/itnata-pomosh-kje-dobie-nov-centar-i-sistem-za-povici-kadarot-ostanuva-najgolem-problem) (verified). **Conflict:** 360stepeni gives **26 of the 100 for Skopje** and says Skopje's functional vehicles rise "from 140 to 200" — [360stepeni.mk](https://360stepeni.mk/itnata-meditsinska-pomosh-vo-skopje-ke-se-izdvoi-od-zdravstveniot-dom-promenata-pochnuva-vo-dekemvri/). The 140→200 figure is almost certainly national, not Skopje.
- The planned software will track each vehicle in real time and compute the fastest route to the patient, with full implementation expected in 5–6 months. — [skopjeinfo.mk, 19 Jun 2026](https://www.skopjeinfo.mk/brza-pomosh-se-cheka-i-do-40-minuti-vo-makedonija-ministerot-za-zdravstvo-najavi-radikalna-promena) (verified)

**Stations and dispatch points**
- Skopje EMS has three units:
  - Field EMS: **7–8 teams per shift in 5 groups**, dispatched from points including **Јане Сандански, Чаир and Ченто**.
  - Home visits: 5–6 teams per shift.
  - Night/weekend clinics: one team at each of **seven points**.
  - Calls arrive via 194 and 112. — [PINA, 16 Aug 2024](https://pina.mk/8479-timovite-za-itna-meditsinska-pomosh-sekoja-godina-se-namaluvaat/) (verified)
- Health Center Skopje (HQ): Bul. Krste Petkov Misirkov 28, Skopje. — [Angels Initiative: Health Center Skopje](https://angels-initiative.com/content/health-center-skopje) (search snippet only)
- Service page of a Здравствен дом EMS unit (zds.mk). — [zds.mk Служба за итна медицинска помош](https://zds.mk/departments/itna_medicinska_pomos/) (not fetched. Check whether this is Skopje's health home before using it.)

**Teams, vehicles, staff (time series)**
- 2018: **6 vehicles/teams per 12-h shift**. The director said at least 15 per shift were needed. 13 vehicles had been bought about 6 years earlier and only 6 were in service. There were 35 doctors. The article cites the WHO recommendation of one ambulance per 50,000 residents. — [SDK.mk, 18 Sep 2018](https://sdk.mk/index.php/neraskazhani-prikazni/se-raspaga-sistemot-za-itna-pomosh-lekarite-go-odrzhuvaat-na-muskuli/) (verified)
- 2018 data (2019 study): 28 teams, 57 doctors and **11 vehicles** (2 type A transport, 9 type B emergency) for a population of 700,000. At least 100 teams were "required". — [Pangovski, Mehmedovikj, Hasani 2019, UKIM](https://repository.ukim.mk/entities/publication/b10904fe-ea16-468a-ab13-810a7f12d923) (verified, abstract)
- 2024: Skopje lacks **18 teams** versus the legal minimum (the largest shortfall nationally), with about 30,000 residents per team per day. 6 new ambulances went to Skopje and 7 more were EU-funded for Health Centre Skopje. — [PINA, 16 Aug 2024](https://pina.mk/8479-timovite-za-itna-meditsinska-pomosh-sekoja-godina-se-namaluvaat/) (verified)
- 2025: **6 teams per shift**. During fires 4 of the 6 can be redeployed, leaving 2. Each team is 3 people (doctor, nurse, technician/driver). The service has **15 vehicles + 5 for home visits**. — [RFE/RL (Слободна Европа), 18 Jul 2025](https://northmacedonia.rferl.org/a/itna-pomosh-vrabotuvanja-/33476751.html) (verified)
- Skopje has 45 teams in total across shifts, against 63 required by the Ministry's regulation, and 6 teams on day shift and 5 at night. — search summary of [kanal5.com.mk](https://kanal5.com.mk/na-zemjava-i-nedostigaat-52-timovi-za-itna-pomosh-za-da-se-ispolni-zakonskiot-minimum/a618113) / [360stepeni video](https://360stepeni.mk/video-reforma-na-itnata-pomosh-na-povik-bez-doktor-vo-timot/) (search snippet only. Kanal5 returned HTTP 403.)

**Call volumes and workload**
- 2018: **181,785 records** of integrated ambulance services (emergency, home visits, night shifts) logged by Health Center Skopje, **88 emergency calls/day**, of which 22 were level-1. — [UKIM 2019](https://repository.ukim.mk/entities/publication/b10904fe-ea16-468a-ab13-810a7f12d923) (verified)
- 2018: dispatch received up to **300 calls/day**, and the ambulance service made 90–120 interventions per shift/day, about half non-urgent. — [SDK.mk 2018](https://sdk.mk/index.php/neraskazhani-prikazni/se-raspaga-sistemot-za-itna-pomosh-lekarite-go-odrzhuvaat-na-muskuli/) (verified)
- 2025: up to **200 calls per 24 h** and about **65–70 field examinations/day**. — [RFE/RL, 18 Jul 2025](https://northmacedonia.rferl.org/a/itna-pomosh-vrabotuvanja-/33476751.html) (verified)
- About 150,000 calls/year with about 25,000 EMS interventions. — search summary attributed to an older report (search snippet only, source unclear, **unverified**)

**Measured response times**
- **Mean response time 36 min** (Skopje, 2018 records), attributed to lack of resources. — [UKIM 2019](https://repository.ukim.mk/entities/publication/b10904fe-ea16-468a-ab13-810a7f12d923) (verified)
- Waits of "до 40 минути" (national, not Skopje-specific). The comparison given is Slovenia's average of 7–8 min. — [skopjeinfo.mk, 19 Jun 2026](https://www.skopjeinfo.mk/brza-pomosh-se-cheka-i-do-40-minuti-vo-makedonija-ministerot-za-zdravstvo-najavi-radikalna-promena) (verified)
- 2018 anecdotes: waits up to 1 h for a vehicle, and up to 45 min to travel from the Skopje city entrance to the clinics. — [SDK.mk 2018](https://sdk.mk/index.php/neraskazhani-prikazni/se-raspaga-sistemot-za-itna-pomosh-lekarite-go-odrzhuvaat-na-muskuli/) (verified)
- 2024: patient handover at clinics takes 1 h to several hours, which blocks vehicles. — [PINA 2024](https://pina.mk/8479-timovite-za-itna-meditsinska-pomosh-sekoja-godina-se-namaluvaat/) (verified)
- The OSAC (US State Dept.) report says ambulance response times "may be below US standards". — [OSAC](https://www.osac.gov/Content/Report/839631e1-83bc-41ae-9279-1c3d350404dc) (search snippet only)

**Legal standard**
- The **Уредба за мрежата на итна медицинска помош (2016)** sets at least 5 EMS teams for a health centre covering up to 30,000 residents, plus 1 team per additional 10,000 residents. Nationally, 52 teams are missing (258 versus the 2015 baseline of 280), according to the Center for Civil Communications. — [PINA 2024](https://pina.mk/8479-timovite-za-itna-meditsinska-pomosh-sekoja-godina-se-namaluvaat/) (verified); [RFE/RL 2025](https://northmacedonia.rferl.org/a/itna-pomosh-vrabotuvanja-/33476751.html) (verified)
- The Закон за здравствената заштита imposes a general duty to provide emergency aid and 24-h continuity of care, but sets **no arrival-time target**. — [Закон за здравствена заштита (consolidated, irl.mk)](https://irl.mk/wp-content/uploads/2022/07/zakon-za-zdravstvena-zashtita.pdf); [FZO правилник](https://fzo.org.mk/WBStorage/Files/pravilnik02.pdf) (search snippet only)
- A planned national triage protocol will define the urgency level and the time within which patients should receive help. It is not yet adopted. — [360stepeni / search summary](https://360stepeni.mk/itnata-meditsinska-pomosh-vo-skopje-ke-se-izdvoi-od-zdravstveniot-dom-promenata-pochnuva-vo-dekemvri/) (verified that the protocol is planned)

**State Audit Office**
- The DZR annual reports for 2024 and 2025 exist, but I found no EMS performance audit in them. — [DZR GI 2024](https://dzr.mk/sites/default/files/2025-07/dzr-godisen-izvestaj-2024-opti2.pdf); [DZR GI 2025](https://dzr.mk/sites/default/files/2026-06/GI_2025_FINAL_mkd_0.pdf) (search snippet only. The PDFs were not read in full.)

### Inferences
- For SUMO calibration, a defensible baseline is: 5–8 ambulances active per shift, based at a few dispatch points (Health Center Skopje HQ area, Јане Сандански in Aerodrom, Чаир, Ченто), about 88 emergency calls/day (about 3.7/h), and a mean measured response time of about 36 min (2018). The 36 min includes dispatch and queueing delay from resource shortage, not only driving time. Pure travel time in SUMO should be compared against a smaller component.
- The planned "nearest free team + fastest route" dispatch software makes an ambulance routing simulation directly policy-relevant.

### Gaps
- **Exact addresses/coordinates of EMS stations (пунктови)**: not published in anything I found. Only the names Јане Сандански, Чаир and Ченто appear (PINA). Ask Здравствен дом Скопје or the new Centre, for example through a freedom-of-information request (Закон за слободен пристап до информации од јавен карактер).
- **Official annual call statistics and response-time distributions** (e.g. from ИЈЗ/Institute of Public Health or the Health Home's annual report): not found publicly.
- No legal maximum response time was found in law or rulebooks.
- I found no DZR performance audit of EMS.
- Ministry of Health (zdravstvo.gov.mk) primary documents were not fetched. Most figures come via news.

## Q3. Emergency hospitals in Skopje (ambulance destinations)

### Takeaway
The main public destinations are the University Clinical Centre "Mother Teresa" complex (Vodnjanska St.), the City General Hospital "8th September" (Pariska b.b.), "St. Naum Ohridski" surgical hospital and the Filip II cardiology hospital. The main private one is Acibadem Sistina (Skupi 5A). The only official-ish address list I found is from the UK Government (2021). Coordinates should be taken from OSM.

### Cited Findings
- City General Hospital "8th September": public, Pariska b.b., Skopje 1000, +389 2 3087400. — [GOV.UK medical facilities list (updated 18 Feb 2021)](https://www.gov.uk/government/publications/north-macedonia-list-of-medical-facilities/north-macedonia-medical-facilities) (verified)
- Acibadem Sistina: private, Skupi 5A, Skopje 1000, +389 2 3099500. — [GOV.UK](https://www.gov.uk/government/publications/north-macedonia-list-of-medical-facilities/north-macedonia-medical-facilities) (verified)
- University Clinic for Neurosurgery: Vodnjanska 17, Skopje. This is part of the Clinical Centre "Mother Teresa" campus. — [GOV.UK](https://www.gov.uk/government/publications/north-macedonia-list-of-medical-facilities/north-macedonia-medical-facilities) (verified)
- Re-Medika General Hospital: 16 Makedonska Brigada 18. It is listed as "Public" by GOV.UK, but it is a private hospital. Treat that label with caution. — [GOV.UK](https://www.gov.uk/government/publications/north-macedonia-list-of-medical-facilities/north-macedonia-medical-facilities) (verified)
- Zan Mitrev Clinic: private cardiology, Bledski Dogovor 8. — [GOV.UK](https://www.gov.uk/government/publications/north-macedonia-list-of-medical-facilities/north-macedonia-medical-facilities) (verified)
- Filip II Hospital (cardiovascular), Skopje. — [Wikipedia: Filip II Hospital](https://en.wikipedia.org/wiki/Filip_II_Hospital,_Skopje) (search snippet only)
- 2018 emergency centres: the "Emergency Centre of the Skopje clinics" made 90–120 interventions/day, about 30% from outside Skopje. The "8 Septemvri" emergency centre made up to 120/day and has 350 beds. The "St. Naum Ohridski" surgical hospital was also a receiving facility. — [SDK.mk 2018](https://sdk.mk/index.php/neraskazhani-prikazni/se-raspaga-sistemot-za-itna-pomosh-lekarite-go-odrzhuvaat-na-muskuli/) (verified)
- 2026: the Urgent Surgical Centre at the Clinical Centre is being reconstructed and an Urgent Internist Centre is being set up. — [skopjeinfo.mk, 24 Nov 2026](https://www.skopjeinfo.mk/itnata-pomosh-kje-dobie-nov-centar-i-sistem-za-povici-kadarot-ostanuva-najgolem-problem) (verified)

### Inferences
- For SUMO, model at least three destinations: the Clinical Centre (Vodnjanska, central-west, Karpoš/Centar border), 8th September (Pariska, Karpoš/Vlae direction) and Acibadem Sistina (Skupi, Karpoš/Zlokućani). Snap their OSM entrances to network edges.

### Gaps
- No official Ministry list of hospitals with 24-h emergency departments and coordinates was found.
- I did not find whether Acibadem Sistina receives 194 ambulances, or whether it serves only self-presenting and private patients.

## Q4. Studies of ambulance response time or emergency-vehicle priority (signal preemption) in Skopje / North Macedonia

### Takeaway
The only Skopje-specific empirical response-time study found is the 2019 UKIM abstract (36 min mean, 2018). A 2026 IJACSA paper compares shortest-path algorithms for ambulance routing on a "Skopje-inspired" network. I found no study of traffic-signal preemption in Skopje and no published Skopje SUMO scenario.

### Cited Findings
- Pangovski, Mehmedovikj, Hasani (2019), "Challenges in the organization of the emergency care units in Skopje": a retrospective review of 2018 records. Mean response time 36 min, 28 teams against a need of at least 100. — [UKIM repository](https://repository.ukim.mk/entities/publication/b10904fe-ea16-468a-ab13-810a7f12d923) (verified)
- "Shortest Path Algorithms for Smart City Emergency Routing" (IJACSA vol. 17 no. 7, 2026) compares Dijkstra, Bellman-Ford and A* on a network inspired by Skopje's roads, with ambulance dispatch and road closures. — [thesai.org PDF](https://thesai.org/Downloads/Volume17No7/Paper_49-Shortest_Path_Algorithms_for_Smart_City_Emergency_Routing.pdf) (search snippet only)
- Methodological references for SUMO signal preemption (not Skopje):
  - CVUT thesis on time-optimal preemption: [Pospíchal 2021](https://dspace.cvut.cz/bitstream/handle/10467/95321/F3-DP-2021-Pospichal-Lukas-thesis.pdf)
  - SUMO + OMNeT++/Veins emergency routing: [arXiv 2109.03210](https://arxiv.org/pdf/2109.03210)
  - SUMO conference 2024 paper: [sumo.dlr.de 2024](https://sumo.dlr.de/pdf/2024/5-2.pdf)
  - All three: search snippet only.

### Inferences
- A thesis testing preemption or priority in Skopje would be novel locally.

### Gaps
- I found no Macedonian publication on emergency-vehicle signal priority, green waves, or whether Skopje's traffic control centre supports preemption.

## Q5. Fire brigade (Territorial Fire Unit Skopje) stations

### Takeaway
The City of Skopje's Territorial Fire Brigade (ТППЕ / BPPA) sits inside the city's Protection and Rescue Department. No station list with addresses is published on the city's page. The fire number is 193 (194 is EMS).

### Cited Findings
- The Territorial Fire Brigade of the City of Skopje handles firefighting, rescue and technical assistance on city territory, and keeps records of interventions. The page gives no station addresses or statistics. — [skopje.gov.mk: Fire Brigade](https://skopje.gov.mk/en_us/skopje/protiv-pozarna-brigada/) (verified); [Protection and Rescue Unit](https://skopje.gov.mk/en_us/skopje/administracija/sektor-zastita-spasuvanje/) (not fetched)
- Legal basis: the Закон за пожарникарството (consolidated, May 2025) establishes territorial fire units of the City of Skopje and its municipalities. — [Gazi Baba-hosted consolidated text](https://gazibaba.gov.mk/wp-content/uploads/2025/05/zakon-za-pozarnikarstvoto-konsolidirana-verzija-maj-2025.pdf) (search snippet only)
- Skopje is short of more than 200 firefighters, according to Center for Civil Communications research (undated). — [civilmedia.mk](https://civilmedia.mk/?p=126120) (search snippet only)
- During fires, Skopje EMS diverts up to 4 of its 6 shift teams. — [RFE/RL 2025](https://northmacedonia.rferl.org/a/itna-pomosh-vrabotuvanja-/33476751.html) (verified)

### Inferences
- Fire station locations can likely be taken from OSM (`amenity=fire_station`) for the Skopje bounding box, as a proxy for emergency-vehicle origins.

### Gaps
- No official list of fire station addresses, fleet or response times was found. The likely route is a freedom-of-information request to the City's Protection and Rescue Department.
