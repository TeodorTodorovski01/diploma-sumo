# Sensor, real-time and third-party traffic data sources for Skopje (North Macedonia)

Research date: 2026-11-28. Scope: City of Skopje. Purpose: calibration and validation sources for a SUMO microsimulation (ambulance routing with live replanning).

Method note: about 25 tool calls (web search in English and Macedonian, page fetches, one live OpenStreetMap Overpass query). Several primary sites could not be fetched: civitas.eu returned 403, fpz.unizg.hr returned 503, TomTom's Skopje URL returned 404, and the pulse.eco REST documentation page did not render. Everything marked "not verified" is listed under Gaps.

## Q1. City of Skopje real-time / ITS platform and data partnerships (Waze for Cities, Google, HERE, TomTom)

### Takeaway
Skopje's main official real-time traffic source is the Traffic Management and Control Centre (TMCC, Центар за управување и контрола на сообраќај). It runs the UTOPIA adaptive signal system on about 90 to 100 intersections, with detectors, around 50 CCTV cameras and variable message signs, and it is still funded in the 2024 city budget. No public API or open-data feed from it was found, but researchers have obtained TMCC flow statistics. No Waze for Cities, Google, HERE or TomTom partnership with the City of Skopje was found.

### Cited Findings
- **TMCC build and funding:** the TMCC uses the UTOPIA (Urban Traffic Optimization by Integrated Automation) adaptive system. It was built in Skopje in 2014 under FP7 CIVITAS RENAISSANCE with extra EBRD grant funding. — [Koltovska Nečoska & Krmac, "Comparison of road traffic ITS application levels in Republics of Macedonia and Slovenia" (UKLO eprints)](https://eprints.uklo.edu.mk/id/eprint/5735/1/ttsconference_DK-EK_%20%28kor%29.pdf)
- **TMCC scale and functions (same paper, c. 2018):** it "monitors and manages 90 intersections in real time", with new network parts "constantly added". It has detectors and sensors at intersections, 50 cameras for traffic-flow monitoring and 47 new signal controllers. Its functions include "obtaining traffic data in real time", signal regulation, public transport priority and driver information. — [UKLO eprints PDF](https://eprints.uklo.edu.mk/id/eprint/5735/1/ttsconference_DK-EK_%20%28kor%29.pdf)
- **Variable message signs and bus arrivals:** five VMS show real-time road-network and traffic information. Some bus stops show real-time bus arrivals. AVL and e-ticketing on public transport have run since 1 January 2016, but the paper notes "problems regarding BUS locations". — [UKLO eprints PDF](https://eprints.uklo.edu.mk/id/eprint/5735/1/ttsconference_DK-EK_%20%28kor%29.pdf)
- **Conflicting intersection count:** a search-result summary of a 2018 TTS conference paper gives 100 intersections, against 90 in the paper above. The 100 figure could not be checked against the full text (fpz.unizg.hr returned 503). — [TTS 2018 paper (fpz.unizg.hr)](https://www.fpz.unizg.hr/eivanjko/files/ttsconference2018.pdf); [Scribd mirror](https://www.scribd.com/document/556222617/ttsconference2018)
- **EBRD finance:** EBRD funded the Skopje traffic management project ("EBRD gives Skopje the green light for tackling traffic congestion", 2014). The search summary mentions a €5.6m loan for an automated traffic management system and reconstruction of Prvomajska street; this was not verified on the page. — [EBRD 2014](https://www.ebrd.com/news/2014/ebrd-gives-skopje-the-green-light-for-tackling-traffic-congestion.html)
- **CIVITAS description (search snippet; page returned 403):** "By establishing the TMCC for the first time in the country, the traffic managers will be able to monitor and control the traffic … by continuously getting traffic information in real time." — [CIVITAS measure page](https://civitas.eu/mobility-solutions/intelligent-traffic-management-and-control-in-the-city-centre); [Interreg Europe good practice: CIVITAS RENAISSANCE](https://www.interregeurope.eu/good-practices/civitas-renaissance)
- **National ITS strategy:** the Ministry of Transport and Communications' National ITS Strategy includes TMCC specifications and gives priority to ITS deployment in the City of Skopje. — [МТВ, Национална стратегија за ИТС (2023)](https://arhiva.mtc.gov.mk/media/files/2023/Национална%20стратегија%20за%20ИТС.pdf)
- **TMCC still operating:** the City of Skopje 2024 budget includes operating costs for the TMCC (per search snippet of a city document). — [city document (Google Docs export)](https://docs.google.com/document/d/1jSsGdCPwHBdeEzcls1wU9xfNvzGcAOT8/export?format=pdf)
- **Precedent for academic access to TMCC data:**
  - A 2020 Skopje noise-mapping study took traffic flow statistics for four boulevards from the TMCC. — [UKIM repository, Anachkova et al.](https://repository.ukim.mk/handle/20.500.12188/25415)
  - Earlier VISSIM work by Koltovska Nečoska, Ivanjko and Pavleski used inductive-loop data and field measurements. — [UKLO eprints 5738](https://eprints.uklo.edu.mk/id/eprint/5738/); [Hrčak 205391](https://hrcak.srce.hr/en/205391)
- **Skopje calibration studies:**
  - "Creating Infrastructure for Urban Mobility: Case Study of Skopje" (Promet 30(4), 2018, pp. 429–443) calibrated and validated a microscopic model of "the most congested boulevard in Skopje" with real-world flow data. — [Hrčak](https://hrcak.srce.hr/en/205391)
  - Pavleski, Koltovska Nečoska and Ivanjko, "Evaluation of Adaptive Traffic Control System UTOPIA using Microscopic Simulation", ELMAR-2017, studied a 7-intersection corridor. — cited in [UKLO eprints PDF](https://eprints.uklo.edu.mk/id/eprint/5735/1/ttsconference_DK-EK_%20%28kor%29.pdf)
  - The "Evaluation of Adaptive and Fixed Time Traffic Signal Strategies: Case Study of Skopje" paper used delay, queue length, travel time and LOS. — [catalogue record](https://katalog.lib.cas.cz/KNAV/EdsRecord/edsair,edsair.57a035e5b1ae..0033e8976f5f475d7850c42f807fc063)
- **Waze for Cities:** the programme is free, open to traffic and road authorities and emergency services, and shares data through XML/JSON feeds or the Traffic View Tool. — [Google support: What is the Waze for Cities partnership program?](https://support.google.com/waze/partners/answer/10618477); [Waze for Cities](https://www.waze.com/en/ccp)
  - English and Macedonian searches found no evidence of a Skopje or North Macedonia partner. The only Macedonian hit was a user forum thread. — [Waze forum "Macedonian Wazers"](https://www.waze.com/discuss/t/macedonian-wazers/43669.md)
- **Smart Skopje app:** an iOS app described as part of the City's "Smart City platform". It claims to show city parking lots and free spaces. No developer API is documented. — [App Store: Smart Skopje](https://apps.apple.com/bg/app/smart-skopje/id1508300636)

### Inferences
- The TMCC (UTOPIA detector counts and occupancies, signal timings, CCTV) is the best calibration source for SUMO: per-intersection, per-cycle flows and the real signal plans. It is only available by request or partnership; nothing public was found. A formal request to Град Скопје / ЦУКС, backed by a supervisor letter, is the realistic route. The noise and VISSIM studies above show access has been granted before.
- Real UTOPIA signal timings would also let the SUMO model represent actuated or adaptive control rather than fixed-time plans.
- Because no Waze for Cities partnership was found, the City cannot simply forward Waze jam or alert feeds. An emergency-services body (e.g. ambulance service, ЦУК) could apply directly, since WFC accepts emergency services. This is an inference from the eligibility text, not a confirmed option for Skopje.

### Gaps
- No public TMCC API, open-data portal entry or dashboard was found. Current intersection count, detector types (loops vs video), data retention and temporal resolution are not public.
- Not verified whether the City of Skopje has a Google, HERE or TomTom data-sharing agreement. No evidence was found either way.
- The Waze for Cities partner map could not be queried programmatically, so "no partnership" is "not found", not "confirmed absent".

## Q2. Commercial congestion indices and probe data: TomTom, INRIX, HERE, Google, Uber Movement

### Takeaway
No source shows Skopje in the TomTom Traffic Index. The expected city URL returns 404, and searches found no Skopje entry in the 2024 or 2025 editions, which cover about 500 cities in 62 countries. No INRIX, HERE, Google or Uber Movement coverage of Skopje, and no Skopje study using floating-car or probe data, was found. The only "index" found is Numbeo's crowdsourced survey index, which is not sensor data.

### Cited Findings
- The TomTom Traffic Index 2025 edition (15th, January 2026, based on 2025 driving data) covers 500+ cities in 62 countries. Its main metric is congestion level, the extra travel time compared with free flow. — [TomTom newsroom: headline numbers](https://www.tomtom.com/newsroom/explainers-and-insights/tomtom-traffic-index-2026-headline-numbers/); [TomTom Traffic Index about](https://www.tomtom.com/traffic-index/about/); [TomTom ranking](https://tomtom.com/traffic-index/ranking)
- TomTom city pages follow the pattern /traffic-index/{city}-traffic, e.g. Košice. — [TomTom Košice page](https://www.tomtom.com/en_gb/traffic-index/kosice-traffic). The equivalent Skopje page returned HTTP 404 on 2026-11-28. — [https://www.tomtom.com/traffic-index/skopje-traffic/](https://www.tomtom.com/traffic-index/skopje-traffic/)
- Numbeo lists Skopje with a "Traffic Index" of 94.7 in its 2026 mid-year table. This is a composite from user-submitted commute surveys, not measured speeds. — [Numbeo traffic rankings](https://www.numbeo.com/traffic/rankings.jsp)
- **Uber Movement:** the product (launched 2017) gave zone-to-zone travel times as CSV under CC BY-NC. Launch cities included Bogotá, Boston, Manila, Sydney and Washington DC. — [TechCrunch 2017](https://techcrunch.com/2017/08/30/uber-movement-traffic-data-finally-makes-it-out-of-beta/?ncid=rss); [Fortune 2017](https://fortune.com/2017/01/08/uber-movement-launch-2/)
- A literature search for Skopje plus GPS, floating-car, Google Maps or HERE travel-time studies returned only signal-control and simulation papers based on loop detectors and field measurements. — [Hrčak 205391](https://hrcak.srce.hr/en/205391); [UKLO eprints 5738](https://eprints.uklo.edu.mk/id/eprint/5738/)

### Inferences
- **TomTom:** the 404 and the lack of any Skopje mention mean Skopje is very probably not a TomTom Traffic Index city, so there is no official TomTom congestion level to cite. TomTom's paid products (Traffic Stats / O/D Analysis, Move portal) may still have probe coverage of Skopje roads. Access would be commercial or academic-programme only (not verified).
- **Google:** Google Maps "typical traffic" and Routes API traffic-aware durations (`duration_in_traffic`) are the most practical probe-based way to validate corridor travel times in Skopje. Query selected OD pairs at set departure times and compare with SUMO. Google's ToS restricts storing or caching results, so check the terms before publishing derived datasets. This is general knowledge, not verified for Skopje in this session.
- **HERE:** the HERE Traffic API (flow: speed and jam factor per TMC or road segment) likely covers Skopje's main roads, with free developer-tier quotas. Not verified in this session.
- **Uber Movement:** Uber has no ride-hailing service in North Macedonia to my knowledge, and Movement was discontinued (widely reported around 2023). Uber Movement can be ruled out, but neither point was confirmed with a citable source here.

### Gaps
- No primary source confirms or denies Skopje coverage in INRIX Global Traffic Scorecard, HERE Traffic or Google typical traffic.
- No citable source was found for Uber Movement's shutdown date or for Uber's (non-)presence in Skopje.

## Q3. Air-quality, noise and other environmental sensors related to traffic

### Takeaway
The Ministry of Environment (МЖСПП) runs automatic air-quality stations in Skopje: Centar, Karpoš, Rektorat, Lisiče and Gazi Baba (plus others not verified). Centar is the downtown, traffic-exposed site. pulse.eco (Netcetera) is a crowdsourced open-data sensor network for Skopje with an API and a published historical dataset. Noise studies built from TMCC traffic flows exist, but no official City of Skopje strategic noise map was found. All of these are indirect: useful for emissions or noise validation in SUMO, not for speed or travel-time calibration.

### Cited Findings
- **MoEPP stations:** a ministry document lists automatic stations at Lisiče, Rektorat, Karpoš and Centar. Karpoš and Centar were commissioned in November 2012. Lisiče sits next to a chemical high school, with a cement plant nearby. — [airquality.moepp.gov.mk document](https://airquality.moepp.gov.mk/uploads/admin/documents/cd80c8e7-6e38-4772-afc9-732f53e46657.pdf)
- A 2009 ministry brochure lists three Skopje stations: Lisiče, Gazi Baba and Rektorat. — [MoEPP monitoring brochure](https://airquality.moepp.gov.mk/Uploads/Brochures/2.brosura-monitoring.pdf)
- The government announced the downtown (Centar) station and a similar one in Karpoš, bringing the national total to 17. The minister named cars and construction sites as the biggest polluters. — [vlada.mk](https://vlada.mk/node/622?ln=en-gb)
- MoEPP and other Skopje stations are also aggregated by WAQI (aqicn.org), whose real-time API needs a free token. — [aqicn.org data platform API](https://aqicn.org/data-platform/api/H8103/)
- **pulse.eco:**
  - Netcetera's SkopjePulse/pulse.eco network says all collected data "are treated as open data and can be consumed via an API". Sensors use Wi-Fi or LoRaWAN, via The Things Network Skopje. — [Netcetera 2017](https://www.netcetera.com/stories/expertise/20170203-SkopjePulse-IoT.html)
  - The site disclaims accuracy: "The data presented is crowdsourced. We do not guarantee of its correctness." It links REST API documentation (/restapi) and a Licenses page. — [pulse.eco](https://pulse.eco/restapi); [skopje.pulse.eco](https://skopje.pulse.eco/restapi)
  - A UKIM repository dataset (237 MB zip: readings CSV plus sensor metadata) covers PM2.5, PM10, NO2, humidity and temperature at multiple Skopje locations. It notes that more data is available through the pulse.eco API. — [UKIM repository 20.500.12188/32263](https://repository.ukim.mk/handle/20.500.12188/32263?mode=full)
- **sensor.community:** Sensoto lists 487 sensors in Skopje, mostly sensor.community (Luftdaten) PM sensors. — [sensoto.io Skopje](https://sensoto.io/en/overview/Skopje-907d31/)
- **Noise from traffic flows:**
  - A 2020 noise map (Anachkova, Domazetovska, Petreski, Gavriloski) used vehicle flows on four boulevards around a central residential area, with flow statistics from the TMCC. It was modelled in IMMI and checked with short-term measurements. — [UKIM repository 25415](https://repository.ukim.mk/handle/20.500.12188/25415)
  - Domazetovska et al. built 12 predictive noise maps (IMMI, NMPB-Routes-96) and found traffic flow to be a key parameter. — [UKIM repository 25418](https://repository.ukim.mk/handle/20.500.12188/25418?locale=en)
  - Other work: a statistical analysis of urban noise measurements in Skopje — [UKIM](https://repository.ukim.mk/items/version/10); and noise studies via FINKI — [FINKI repository 22891](https://repository.finki.ukim.mk/handle/20.500.12188/22891)
- **Legal basis:** the Law on Protection Against Environmental Noise requires strategic noise maps and names the City of Skopje among implementing bodies. — [MoEPP law PDF](https://arhiva.moepp.gov.mk/wp-content/uploads/2014/10/LAW-ON-PROTECTION-AGAINST-ENVIRONMENTAL-NOISE.pdf)

### Inferences
- For SUMO, NO2 at the MoEPP Centar station and pulse.eco sensors could support a qualitative check of SUMO emission outputs (HBEFA, via the emissions device) by hour of day. They cannot calibrate speeds.
- pulse.eco also hosts noise sensors in Skopje (my understanding of the platform; not confirmed here). Hourly noise profiles near arterials could serve as a weak proxy for traffic intensity over time of day.
- The noise papers show the TMCC has released boulevard flow statistics to UKIM researchers. Their authors (UKIM Faculty of Mechanical Engineering) are a contact route to TMCC data.

### Gaps
- The current full MoEPP station list and official EU-style classification (traffic / urban background / industrial) for each Skopje station were not retrieved.
- pulse.eco API endpoint details (auth, averaging, query limits) and licence text were not retrievable; the pages did not render the docs.
- No official City of Skopje strategic noise map, or its traffic-flow input dataset, was found online.

## Q4. OpenStreetMap quality and official road-network datasets

### Takeaway
A live Overpass query on 2026-11-28 shows major roads in Skopje are well tagged in OSM: about 94% have lanes and about 74% have maxspeed. The full drivable network is much less complete (about 29% maxspeed, 45% lanes), and 436 traffic-signal nodes are mapped. No official open road-network dataset (AKN geoportal / INSPIRE transport networks) for North Macedonia was found.

### Cited Findings
- **Overpass query:** run 2026-11-28 against overpass-api.de. Area filter: `area["name:en"="Skopje"]["boundary"="administrative"]`, which may union more than one Skopje boundary. Endpoint: [Overpass API](https://overpass-api.de/api/interpreter).

  | Road set | Ways | With maxspeed | With lanes |
  |---|---|---|---|
  | Drivable classes (motorway…residential/unclassified/living_street, incl. links) | 7,082 | 2,079 (29%) | 3,174 (45%) |
  | motorway/trunk/primary/secondary/tertiary | 2,237 | 1,648 (74%) | 2,102 (94%) |

  Nodes tagged `highway=traffic_signals`: 436.
- The OSM wiki page for North Macedonia says tagging follows local law and good practice, and lists missing geometry on Skopje's outskirts as an open task. — [OSM wiki: North Macedonia](https://wiki.openstreetmap.org/wiki/Macedonia)
- Some national-road ways use `source:maxspeed=MK:trunk`, i.e. implied by road class rather than surveyed. — [OSM way history A2](https://www.openstreetmap.org/way/229674377/history)
- A changeset discussion shows a dispute over how Skopje boulevards should be classified (General Urban Plan class vs motorway), which affects speed tagging. — [OSM changeset 150215761](https://www.openstreetmap.org/changeset/150215761)
- No maxspeed import proposal or log for North Macedonia was found. — [OSM wiki: North Macedonia/old1](https://wiki.openstreetmap.org/wiki/North_Macedonia/old1)
- Searches for an Agency for Real Estate Cadastre (АКН) INSPIRE transport-network WMS/WFS returned only Slovenian and Croatian services. No Macedonian endpoint was found. — [Slovenia GURS INSPIRE road WMS (example)](https://eprostor.gov.si/imps/srv/api/records/2e852d16-272e-48dd-9ff7-e4f9a5a6961d)

### Inferences
- **Speeds:** with about 71% of minor ways missing maxspeed, netconvert will fall back to type-based defaults. For Skopje (urban default 50 km/h under Macedonian law, boulevards often signed 40 to 60), set the typemap or `--default.speed` explicitly and spot-check main boulevards against the Promet and ELMAR corridor papers.
- **Signals:** 436 signal nodes against the TMCC's 90 to 100 controlled intersections fits OSM signals being split per approach. Use netconvert `--tls.join` / `--junctions.join` to merge clusters into single TLS.
- **Official vector data:** the AKN geoportal (katastar.gov.mk / ossp.katastar.gov.mk) likely offers cadastral and orthophoto viewing, but a downloadable road network with attributes was not found. OSM stays the practical base network; orthophotos could verify lane counts if a WMS exists.

### Gaps
- The AKN geoportal and its INSPIRE (ИНСПИРЕ) transport-network services could not be confirmed or described; nothing citable was found.
- `turn:lanes` and `oneway` completeness was not measured (the second query timed out).

## Q5. Parking and taxi / ride-hailing GPS data

### Takeaway
ЈП Градски паркинг (City Parking Skopje) has plans and apps for real-time free-space information. No public parking API, or taxi or ride-hailing GPS dataset for research, was found. Relevance to ambulance-routing calibration is low.

### Cited Findings
- **City programme document (January 2023):** proposed by the Mayor, it covers modernisation of parking managed by ЈП Градски паркинг – Скопје, including real-time free-space information for citizens. It does not say whether this has been delivered. — [city document (Google Docs export)](https://docs.google.com/document/d/1AP3CXF5YsDSjFWfP68vV2AiM2Q95lq7B/export?format=pdf)
- The Smart Skopje app claims to show city parking lots and let users look for free spaces. — [App Store: Smart Skopje](https://apps.apple.com/bg/app/smart-skopje/id1508300636)
- Makedonski Telekom markets a sensor-based smart parking solution (per-space sensors, cloud app). It is a product sheet, and Skopje deployment is not confirmed. — [Telekom "Pameten parking" PDF](https://dcmpx.remotevs.com/mk/telekom/ict/SL/content/pdf/Pameten%20parking.pdf)
- The Koltovska Nečoska & Krmac paper names Smart Parking / Smart Free Parking for the Skopje centre as next solutions building on the TMCC. — [UKLO eprints PDF](https://eprints.uklo.edu.mk/id/eprint/5735/1/ttsconference_DK-EK_%20%28kor%29.pdf)
- Public transport AVL (JSP Skopje buses) has been active since 2016, with reported location-data problems. — [UKLO eprints PDF](https://eprints.uklo.edu.mk/id/eprint/5735/1/ttsconference_DK-EK_%20%28kor%29.pdf)

### Inferences
- JSP bus AVL traces, if obtainable by request from ЈСП Скопје, are the most promising probe-vehicle source. Buses on boulevards give segment travel times, though biased by dwell time and bus lanes.
- Taxi fleet GPS (large Skopje radio-taxi operators) would need a private bilateral agreement. Nothing public was found.

### Gaps
- No ЈП Градски паркинг open data or API documentation was found. Its website was not fetched.
- No taxi or ride-hailing GPS research dataset for Skopje was found.
- Whether JSP AVL data has been released to researchers is unknown.
