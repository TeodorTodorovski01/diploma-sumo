# Official road traffic counts, AADT, speeds and traffic-signal data for the City of Skopje

Scope: measured traffic data (counts, AADT/ПГДС, hourly profiles, speeds, turning counts, signal programs) for the City of Skopje and its approach roads, for calibrating a SUMO microsimulation. Research date: 2026-11-28. About 20 tool calls; several PDFs were text-extracted locally with pdftotext.

## 1. Does the Public Enterprise for State Roads (ЈП за државни патишта, roads.org.mk) publish traffic-count results (ПГДС) for state roads, the Skopje ring road and the approaches?

### Takeaway
Yes, but not as open downloads. ЈПДП runs a web system called **TDPS (Traffic Data Processing System)** at https://tdps.roads.org.mk. It holds data from about 71 fixed automatic counters on state roads. It provides ПГДС by location and year, vehicle classes, hourly and daily patterns, speeds, lane occupancy and time gaps. You need a registered account that an administrator approves. Exports are Excel/CSV, and raw data comes as JSON through a REST API. The speed module needs a separate justified request to ЈПДП. I could not get a public list of the stations near Skopje without logging in.

### Cited Findings
- The roads.org.mk "Public information" page links to "Traffic Counting" (http://tdps.roads.org.mk/) under "Road network". The page itself has no ПГДС tables, volume reports or counting-station documents. — [roads.org.mk Public information](https://roads.org.mk/en/public-information/)
- The TDPS landing page says ЈПДП collects counts from **71 fixed vehicle counters** on state roads, and they upload data to the server every 24 hours. — [TDPS](http://tdps.roads.org.mk/)
- The TDPS landing page lists these data products — [TDPS](http://tdps.roads.org.mk/):
  - annual or monthly traffic volume (ПГДС, ПЛДС, ПЗДС and similar);
  - traffic indicators;
  - vehicle structure in 9 categories and in 2 categories;
  - an annual chart of daily traffic unevenness, and annual vehicles per hour;
  - annual or monthly speed reports, speed by vehicle category and speed distribution;
  - lane occupancy (per mille), average time gap in seconds, and counter diagnostics.
- TDPS offers two self-registration roles — [TDPS user guide (PDF, mk)](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf):
  - "report user": tabular, Excel or graphical reports;
  - "API user": raw counting data in JSON over a REST API.
- The administrators must approve each registration. Speed-module access needs a separate request to ЈПДП that explains the reason. — [TDPS user guide](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf)
- The "Annual report" module shows ПГДС per location. The table has these columns — [TDPS user guide](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf):
  - road no. and counting site;
  - count type (automatic fixed "АБ" or manual/mobile "РБ");
  - road section;
  - ПГДС split into categories 1–9 (fixed counts) or 1–5 (mobile counts), plus total ПГДС.
- The annual-report table downloads as Excel in the official ЈПДП template. Other modules are "Report by years" (one site compared across years), "Compare locations", "Corridors" (sums ПГДС over a corridor's fixed and mobile sites) and a Google-Maps "Map" of all fixed sites. — [TDPS user guide](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf)
- The "Locations" list gives, for each site: site number (fixed sites from 001, mobile sites from M 001), ЈПДП site number, road, road direction, type, **number of lanes**, and **maximum speed in direction 1 and 2**. — [TDPS user guide](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf)
- The "Counter report" module creates detailed Excel files from fixed counters for a time period you choose. The guide warns that large requests can take several hours. — [TDPS user guide](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf)
- The speed module gives — [TDPS user guide](http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf):
  - the speed limit per direction;
  - average speed per year, month and day;
  - the number and share of vehicles over the limit, charted by month, day and hour;
  - speed distribution in 10 km/h classes (0–10, 10–20 km/h, and so on), by direction.
- Background on the counters, from the ЈПДП tender under the World Bank National and Regional Roads Rehabilitation Project (Loan No. 8420-MK, ref. NRRRP-G-ICB-10). The tender covered permanent automatic traffic counters (PAC) on **70 road sections**, installed over 24 months, plus 3 years of data collection, 3 years of maintenance and **10 mobile automatic counters (MAC)**. — [ЈПДП Traffic Counters invitation for bids (PDF)](https://roads.org.mk/wp-content/uploads/2023/03/Traffic_Counters.pdf)
- From the 2019 news report on ЈПДП counting — [Meta.mk, 20 June 2019](https://meta.mk/en/?p=451942):
  - ЈПДП would start counting vehicles itself in 2019, earlier, Makedonija pat had done this work;
  - manual/mobile counts over 12 months were contracted to the Institute for Testing of Materials and Development of New Technologies, Skopje;
  - the budget was 1,770,000 denars for counting and 7 million denars for maintaining counting structures;
  - Makedonija pat's 2017 report said ageing sensors and counters damaged during construction meant that on some roads the vehicle categories were based on percentages from earlier years.
- The TDPS landing page names Elektra Group as the system's developer. — [TDPS](http://tdps.roads.org.mk/)

### Inferences
- TDPS is probably the only official source of measured volumes **and speeds** on the Skopje approaches and the ring road (state roads A1/A2/A4 and the bypass). For SUMO it can provide:
  - boundary inflows and the daily and hourly demand profile (scaling routeSampler / flowrouter inputs at network edges);
  - vehicle composition (the 9 classes map onto SUMO vType shares);
  - free-flow and observed speed distributions to check `speedFactor`/`speedDev` on motorway and bypass edges.
- Per-site lane counts and speed limits in TDPS can also be checked against the netconvert output.
- Data quality before about 2019–2020 may be patchy, given the 2017 report on damaged counters. The new PAC network from the World Bank tender is the likely source of reliable continuous data.
- Licence: TDPS states no open licence. Treat the data as "on request / registered access, terms set by ЈПДП". The thesis should state what access was granted and cite ЈПДП as the data owner.

### Gaps
- I could not see without logging in which of the about 71 fixed sites lie on the Skopje bypass (обиколница), the A1/A2/A4 approaches or the R-roads into Skopje.
- Which years TDPS actually holds is not stated on the public pages.
- The exact aggregation interval of the raw data (for example 15-minute or per-vehicle records) is not stated in what I read. The public pages mention only "vehicles per hour" reports and "raw data" through the API.
- I found no published ПГДС map or yearly ПГДС PDF on roads.org.mk itself. Older ПГДС tables from Makedonija pat or ЈПДП annual reports may exist but were not found.
- The licence and terms of use for TDPS data are not published.

## 2. Does the City of Skopje or its Traffic Management Center (ЦУКС / TMCC) publish counts, detector data or signal timing plans? What is known about the adaptive signal system?

### Takeaway
Skopje runs a Traffic Management and Control Centre (TMCC, Macedonian ЦУКС) with the **UTOPIA adaptive traffic control system** (vendor MIZAR, OMNIA/UTOPIA software). It was set up under CIVITAS RENAISSANCE (EU FP7) with EBRD co-financing, and the centre has inductive-loop detector data going back to at least 2011. I found **no public release** of TMCC detector counts, volumes or signal timing plans. Researchers got the data from the TMCC, usually with a city traffic-department co-author. For the thesis, plan to make a formal data request to the City of Skopje, Sector for Traffic / ЦУКС.

### Cited Findings
- Before UTOPIA, Skopje used isolated and coordinated fixed-time signal control, and the city then implemented UTOPIA adaptive control. — [Pavleski, Koltovska Nečoska and Ivanjko, TTS 2018 (FPZ Zagreb)](https://www.fpz.unizg.hr/eivanjko/files/ttsconference2018.pdf) (search snippet; the PDF returned 503 when fetched); bibliographic record: [CROSBI 953159](https://www.bib.irb.hr/953159)
- CIVITAS describes a two-phase approach: first an adaptive traffic signal system, then a TMCC, "for the first time in the country". The reason given was that the density of intersections in central Skopje made reprogramming the old signals inefficient. — [CIVITAS measure page](https://civitas.eu/mobility-solutions/intelligent-traffic-management-and-control-in-the-city-centre) (search snippet; the page returned 403 when fetched)
- Intersection counts from the same CIVITAS source (search snippet, not verified in full text) — [CIVITAS measure page](https://civitas.eu/mobility-solutions/intelligent-traffic-management-and-control-in-the-city-centre):
  - an EBRD loan raised the number of crossings covered by the centre **from 28 to 120**;
  - the city signed a contract with **MIZAR** for OMNIA/UTOPIA software covering **an additional 70 intersections**.
- The City of Skopje's Interreg Europe good-practice entry ("CIVITAS RENAISSANCE – Intelligent Traffic Management and Control System (Skopje)") says the system introduced adaptive signals, real-time monitoring and TMCC, with public-transport priority on key corridors. It was funded by the EU (FP7) with EBRD co-financing, at an estimated total budget of about €13–14 million. — [Interreg Europe good practice (PDF)](https://www.interregeurope.eu/sites/default/files/good_practices/Skopje_CIVITAS%20RENAISSANCE_accepted.pdf); [Interreg Europe page](https://www.interregeurope.eu/good-practices/civitas-renaissance)
- In September 2014 the EBRD lent €5.6 million, with Austrian grant co-funding, for Skopje's automated traffic management (ATM) system and the rebuilding of Prvomajska Street. It described the ATM system as "now fully functional". — [EBRD news, 24 Sep 2014](https://www.ebrd.com/home/news-and-events/news/2014/ebrd-gives-skopje-the-green-light-for-tackling-traffic-congestion.html)
- The Promet 2018 paper used **inductive loop detector data from Skopje's TMCC for 2011–2014, and partly for 2015**, together with manual counts. — [Koltovska Nečoska, Ivanjko, Pavleski, Promet 30(4), 2018](https://hrcak.srce.hr/file/302123) (DOI [10.7307/ptt.v30i4.2675](https://doi.org/10.7307/ptt.v30i4.2675))
- The same paper says TMCC operation and UTOPIA brought "significant improvement in some parts" of Skopje's network, but several main corridors are still severely congested at rush hour. — [Promet 2018](https://hrcak.srce.hr/file/302123)
- City of Skopje council documents (budget and programme decisions, hosted as Google Docs exports) refer to the City taking over management and maintenance of the ЦУКС facility and the automated traffic management equipment. A 2024 document mentions a subsidy of **20,000,000 denars** for the centre's maintenance and operation. — [Council document (Google Docs export)](https://docs.google.com/document/d/1QG6AQU3FqKJracSJ2u9xHtmVh2WB-gS0/export?format=pdf) (search snippet only; I did not verify that it is official or which document holds the figure)
- The city's CIVITAS RENAISSANCE project page — [skopje.gov.mk RENAISSANCE](https://skopje.gov.mk/en_us/footer/proekti/renaissance/) (cited by the Interreg good practice; not fetched)
- Separate from signal control, the Interior Ministry's "Safe City" (Безбеден град) camera system in Skopje records speeding and red-light violations, and the ministry publishes weekly violation totals (for example 4,991 violations in one week). These are enforcement statistics, not traffic counts. — [MVR news](https://mvr.gov.mk/en-GB/odnosi-so-javnost/novosti/za-edna-sedmica-konstatirani-4991-soobrakjajni-prekrsoci-preku-sistemot-bezbeden-grad-za-brzo-vozenje-4674); [OBC Transeuropa, Dec 2025](https://www.balcanicaucaso.org/en/?p=280833)

### Inferences
- The TMCC/UTOPIA loop detectors are the best possible source for SUMO calibration in central Skopje: per-lane counts at signal stop lines for routeSampler edge or turn counts, and UTOPIA signal logs for building or checking `tlLogic` programs. They are **not public**, so a formal request (citing the thesis and possibly the free-access-to-public-information law) to the City of Skopje / ЦУКС is the realistic route.
- Because UTOPIA is adaptive, there is no single "fixed timing plan" for the ~120 UTOPIA-controlled intersections. Expect either fallback fixed-time plans or logged phase timings. For SUMO, an `actuated` or `delay_based` tlLogic, or replayed logged phases, would be a reasonable stand-in. This is my inference, not from a source.
- For the ambulance preemption scenario, UTOPIA's documented public-transport priority function is a relevant real-world precedent ([Interreg good practice](https://www.interregeurope.eu/sites/default/files/good_practices/Skopje_CIVITAS%20RENAISSANCE_accepted.pdf)).

### Gaps
- I found no official current count of signalized intersections in Skopje, nor of how many run UTOPIA today. The 28 → 120 and +70 figures come from a CIVITAS snippet I could not open in full.
- I found no public detector data, open-data portal entry, API or signal timing plans from skopje.gov.mk. I did not check data.gov.mk (the national open-data portal) for Skopje traffic datasets.
- Whether the TMCC still archives detector data (given the 2024 maintenance subsidy, it is probably running) and what the request procedure is: not found.

## 3. Are there official traffic counts in municipal documents (ДУП, traffic studies, GUP Skopje) with measured volumes on Skopje streets?

### Takeaway
I could not find any publicly posted GUP or ДУП traffic study with measured street volumes (for example on bul. Ilinden, Partizanski odredi, Kuzman Josifovski Pitu or Jane Sandanski). The GUP 2012–2022 is being replaced by a new GUP. Its traffic-study annexes did not appear in searches, and ДУП documents seen in searches refer to GUP road categories, not counts.

### Cited Findings
- A 2023 City of Skopje document says a new General Urban Plan (ГУП) was being prepared to replace the 2012–2022 GUP. — [City council document (Google Docs export)](https://docs.google.com/document/d/1FvGrye7AEt58DzdJqUDbyCHhYpIn5BZZ/export?format=pdf) (search snippet only)
- City road development programmes for 2024–2026 (draft) cover safety and construction works on main and collector streets as defined by the GUP. The snippets showed no counts. — [City document (Google Docs export)](https://docs.google.com/document/d/1D2WC7hdgAXoexyZIRXYW-yMVBQ51RjJC/export?format=pdf) (search snippet only)
- A Gazi Baba municipality ДУП document cites GUP 2012–2022 parameters for secondary traffic infrastructure, but no measured volumes. — [Gazi Baba ДУП document](https://www.gazibaba.gov.mk/wp-content/uploads/2020/09/2-ce2.formular.pdf) (search snippet only)
- The City of Skopje's "Plan for the development of a sustainable urban transport system" was adopted by the local government. It aims to reduce congestion and car dependence. — [CIVITAS measure page](https://civitas.eu/mobility-solutions/plan-for-the-development-of-a-sustainable-urban-transport-system-in-skopje); [CIVITAS case study](https://civitas.eu/resources/civitas-case-study-planning-a-sustainable-urban-transport-system-in-skopje) (not opened; contents re. counts unknown)

### Inferences
- GUP and ДУП traffic studies in North Macedonia usually go to the city or municipality as annexes and are seldom posted online. Requesting them from the City of Skopje's urban planning sector is the realistic route. This is my inference.

### Gaps
- No measured volumes were found for bul. Ilinden, Partizanski odredi, Kuzman Josifovski Pitu or Jane Sandanski in any official document.
- The CIVITAS sustainable transport plan / case study was not opened, so it might contain counts.
- I did not check whether a SUMP (ПОУМ) for Skopje with a calibrated transport model exists, for example from donor-funded projects.

## 4. Peer-reviewed or university papers that report measured Skopje traffic volumes or speeds, and their data sources

### Takeaway
A small set of papers by the University "St. Kliment Ohridski" Bitola Faculty of Technical Sciences, the City of Skopje and FPZ Zagreb, plus UKIM Faculty of Civil Engineering papers, report measured Skopje data. The most detailed is the **Promet 2018** study of **Bul. Goce Delčev**: 4 signalized intersections, 2014 counts plus TMCC loop data 2011–2015, floating-car travel times, VISSIM calibration. It reports approach and total peak-hour volumes. These are old (2014–2016) but citable for validation and as a methodological precedent.

### Cited Findings
- **Koltovska Nečoska, Ivanjko, Pavleski – "Creating Infrastructure for Urban Mobility: Case Study of Skopje", Promet – Traffic & Transportation 30(4), 2018** — [full text PDF](https://hrcak.srce.hr/file/302123); [DOI](https://doi.org/10.7307/ptt.v30i4.2675); [UKLO eprint](https://eprints.uklo.edu.mk/id/eprint/5716)
  - The corridor is Boulevard Goce Delčev ("most congested boulevard in Skopje"), with **4 signalized intersections**. VISSIM was used with a 2014 base year.
  - O/D matrices were calibrated with VISUM TFlowFuzzy from **2014 counts in the morning and afternoon peak hours**.
  - The data combined manual classified counts (cars, buses, HGVs) with **TMCC inductive-loop data 2011–2014 (partly 2015)**, and the two sources were balanced against each other.
  - Travel times were measured by the floating-car method, and queue lengths were recorded by video.
  - Afternoon peak total demand per intersection: **6,769, 8,820, 5,200 and 5,940 veh/h**. The largest approach volumes are about 2,883, 2,822, 2,820 and 2,578 veh/h, and cars make up about 98% at intersection 3.
  - The desired speed distribution was set to **35–55 km/h** to match Skopje conditions.
- **Pavleski, Koltovska Nečoska, Ivanjko – "Evaluation of Adaptive and Fixed Time Traffic Signal Strategies: Case Study of Skopje", TTS 2018** (DOI 10.20544/TTS2018.P21) — [PDF (FPZ)](https://www.fpz.unizg.hr/eivanjko/files/ttsconference2018.pdf); [CROSBI](https://www.bib.irb.hr/953159)
  - Compares fixed-time with UTOPIA control on a central Skopje corridor in VISSIM, with volumes from the Skopje TMCC (search snippet; the PDF was unavailable, 503).
- **"Evaluation of Adaptive Traffic Control System UTOPIA using Microscopic Simulation"** (Ivanjko, Koltovska Nečoska et al., ELMAR 2017) — [UKLO eprint](https://eprints.uklo.edu.mk/id/eprint/5737/); [ELMAR 2017 proceedings (FPZ)](https://fpz.unizg.hr/eivanjko/files/2017ELMARUTOPIA-Zbornik.pdf)
  - Tested with "real-world traffic data from a congested corridor of **7 signalized intersections** in the wider centre of Skopje" (search snippet; full text not opened).
- **Nedevska et al. – "Methodology for analyzing capacity and level of service using HCM 2000", Scientific Journal of Civil Engineering (UKIM GF) 10(1), July 2021** — [PDF](https://sjce.gf.ukim.edu.mk/wp-content/uploads/2022/04/volume-10-issue-1-methodology-for-analyzing-capacity-and-level-of-service-using-hcm-2000.pdf); [UKIM repository](https://repository.ukim.mk/handle/20.500.12188/29645)
  - The site is the signalized intersection of Bul. Krste Petkov Misirkov and Goce Delčev.
  - The authors made their own manual classified turning counts per approach and lane over **one week, 15–21 Feb 2016**: weekdays 07:30–09:30, weekends 08:30–10:30.
  - The paper gives a 15-minute O/D (turning) matrix and converts the counts to AADT with an n-hour factor of 9 and a seasonal factor Ks of 1.09.
  - The authors warn that the data cannot be used for future analysis, because there is no traffic-growth data.
- Other related Skopje papers found but not opened — [UKIM repository: Nedevska TTS paper](https://repository.ukim.mk/handle/20.500.12188/2425); [MATEC 2016 (UKIM)](https://repository.ukim.mk/bitstream/20.500.12188/2422/1/matecconf_ipicse2016_05026.pdf); [Benchmarking New Concepts of Urban Mobility: Skopje (UKLO)](https://eprints.uklo.edu.mk/id/eprint/5738/); [Creating a Data-Set for Sustainable Urban Mobility Analysis (UKLO)](https://eprints.uklo.edu.mk/id/eprint/5780/); [Shishkovski – ITS for road safety in Macedonia (UKIM)](https://repository.ukim.mk/bitstream/20.500.12188/34728/2/1.Intelligent%20Transport%20Systems%20for%20Enhanced%20Road%20Safety%20in%20the%20Republic%20of%20Macedonia%20_Dejan_Shishkovski_EN.pdf); [noise and traffic volume at a Skopje centre intersection (Anachkova et al.)](https://conforg.fr/erbnam2022/output_directory/data/articles/000004.pdf); [TTS 2025 proceedings (UKLO)](https://eprints.uklo.edu.mk/id/eprint/11257/1/TTS-2025-PROCEEDINGS.pdf)
- A cordon count methodology paper exists for Bitola, not Skopje. It is useful only as a Macedonian methodological precedent. — [UKLO, Cordon counting in Bitola (2023)](https://eprints.uklo.edu.mk/8854/1/tm-2023-1-18%20Cordon%20counting%20in%20the%20territory%20of%20the%20city%20of%20Bitola.pdf)

### Inferences
- For SUMO calibration, the Promet 2018 Bul. Goce Delčev volumes (afternoon peak 2014, 4 intersections, with turning shares in its Tables 1–4) and the 2016 Misirkov/Goce Delčev turning counts are the only published measured movement-level data I found. They are old, so use them as a plausibility check on routeSampler output rather than as calibration targets for a 2025 or 2026 model.
- The 35–55 km/h desired-speed range from Promet 2018 is a citable starting point for urban `speedFactor` calibration in SUMO.
- The authors' affiliations include a City of Skopje traffic department staff member (Pavleski) ([Promet 2018](https://hrcak.srce.hr/file/302123)). Contacting these authors is the most likely route to TMCC data access. This is an inference.

### Gaps
- I did not open the full texts of the TTS 2018 paper (503 error) or the ELMAR 2017 UTOPIA paper. The exact intersections, volumes and signal-plan details in them are not verified.
- I found no peer-reviewed paper with measured Skopje speeds from GPS or probe data, or post-2020 measured Skopje counts.
- I found no source for signal cycle lengths or phase plans of specific Skopje intersections.

## Source inventory (summary for the report writer)

| # | Source | Publisher | URL | Content | Years | Format | Access / licence | SUMO use |
|---|---|---|---|---|---|---|---|---|
| 1 | TDPS – Traffic Data Processing System | ЈП за државни патишта (PESR) | https://tdps.roads.org.mk | ПГДС and monthly volumes, 9/2-class composition, hourly/daily profiles, speeds and speed distributions, occupancy, gaps; ~71 fixed and mobile sites on state roads | Not stated publicly; network installed after the World Bank NRRRP tender, counting by ЈПДП since 2019 ([Meta.mk](https://meta.mk/en/?p=451942)) | Web tables/charts, Excel/CSV export, REST API (JSON), Google Maps site map | Registration approved by admin; speeds by separate request; no open licence stated | Boundary/approach flows, hourly demand profile, vType mix, speed validation on ring road and motorways |
| 2 | TDPS user guide | ЈПДП | http://tdps.roads.org.mk/files/TDPS-Upatstvo.pdf | Describes modules and fields | n/a | PDF (mk) | Public | Methodology reference |
| 3 | Traffic Counters invitation for bids | ЈПДП / World Bank NRRRP | https://roads.org.mk/wp-content/uploads/2023/03/Traffic_Counters.pdf | 70 PAC sites, 10 MAC, 3-year data collection | Tender (file uploaded 2023) | PDF | Public | Background on data provenance |
| 4 | Skopje TMCC / ЦУКС UTOPIA detector and signal data | City of Skopje | No public portal found | Loop-detector counts (≥2011), adaptive signal logs | 2011– (per Promet 2018) | Unknown | Not public; on request | Stop-line counts for routeSampler; tlLogic programs; preemption precedent |
| 5 | CIVITAS RENAISSANCE ITS good practice | City of Skopje / Interreg Europe | https://www.interregeurope.eu/sites/default/files/good_practices/Skopje_CIVITAS%20RENAISSANCE_accepted.pdf | System description, budget €13–14 M | FP7 era | PDF | Public | Context on the signal system |
| 6 | EBRD ATM loan news | EBRD | https://www.ebrd.com/home/news-and-events/news/2014/ebrd-gives-skopje-the-green-light-for-tackling-traffic-congestion.html | €5.6 M for ATM and Prvomajska | 2014 | Web | Public | Context |
| 7 | Promet 2018, Bul. Goce Delčev | UKLO FTS / City of Skopje / FPZ | https://hrcak.srce.hr/file/302123 | 4-intersection peak volumes, TMCC loop data, floating-car travel times | 2011–2015 data | PDF (open access) | Open access journal | Validation, speed range, method precedent |
| 8 | SJCE 2021, Misirkov × Goce Delčev HCM | UKIM Faculty of Civil Engineering | https://sjce.gf.ukim.edu.mk/wp-content/uploads/2022/04/volume-10-issue-1-methodology-for-analyzing-capacity-and-level-of-service-using-hcm-2000.pdf | 1-week manual turning counts, 15-min O/D matrix | Feb 2016 | PDF | Open access | Turning-ratio plausibility check |
| 9 | TTS 2018 adaptive vs fixed-time | UKLO / FPZ | https://www.fpz.unizg.hr/eivanjko/files/ttsconference2018.pdf | Corridor volumes from TMCC, UTOPIA vs fixed-time | ~2014–2017 | PDF | Open (server down when tested) | Signal-control comparison precedent |
| 10 | ELMAR 2017 UTOPIA microsimulation | UKLO / FPZ | https://eprints.uklo.edu.mk/id/eprint/5737/ | 7-intersection corridor, real data | ~2014–2016 | PDF | Open | As above |
| 11 | MVR "Safe City" weekly violation reports | Ministry of Interior | https://mvr.gov.mk/en-GB/odnosi-so-javnost/novosti/za-edna-sedmica-konstatirani-4991-soobrakjajni-prekrsoci-preku-sistemot-bezbeden-grad-za-brzo-vozenje-4674 | Speeding and red-light violation counts | 2025– | Web news | Public | Indirect only (not flows) |
| 12 | GUP / ДУП traffic studies | City of Skopje / municipalities | None found online | Unknown | GUP 2012–2022; new GUP in preparation | — | Not found publicly | Potentially counts on main boulevards if obtained |
