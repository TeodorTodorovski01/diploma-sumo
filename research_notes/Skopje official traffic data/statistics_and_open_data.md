# Official statistics and open data on road traffic for Skopje (for SUMO calibration)

Research date: 2026-11-28. Most MAKStat figures below were pulled live through the MAKStat PxWeb API (JSON metadata + CSV POST queries), so the API URLs are the citations. The PxWeb API base is `https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/` (Macedonian: replace `/en/` with `/mk/`). For the web UI, the usual PxWeb pattern is `https://makstat.stat.gov.mk/PXWeb/pxweb/en/MakStat/MakStat__Transport__<Folder>/<table>.px/` (pattern assumed, not individually verified).

Geography note: MAKStat has three different "Skopje" units: (a) **"Skopje"** in municipal tables = City of Skopje = the 10 municipalities Aerodrom, Butel, Gazi Baba, Gjorche Petrov, Karposh, Kisela Voda, Saraj, Centar, Chair, Shuto Orizari; (b) **"Skopje Region"** (statistical region = NUTS3) = City of Skopje + Arachinovo, Zelenikovo, Ilinden, Petrovec, Sopishte, Studenichani, Chucher-Sandevo (that membership is general knowledge, not checked here); (c) **СВР Скопје** (MVR police sector), which uses a different boundary.

---

## Q1. State Statistical Office (stat.gov.mk) / MAKStat: tables on vehicles, road transport, accidents, population of the 10 Skopje municipalities

### Takeaway
MAKStat (PxWeb, free API, CSV/JSON/PX/XLSX export) is the main source. It has **registered vehicles by type for every municipality, including the 10 City-of-Skopje municipalities (2012–2025)**, regional vehicle stock (2007–2025), local road length by municipality (2006–2025), population estimates by municipality and single year of age (2021–2025), and Census 2021 commuting mode and place-of-work tables by municipality. **Road traffic accident tables are national only.** They include an hour-of-day/day-of-week/month profile but no Skopje breakdown. Traffic volumes exist only as an old E-road census (AADT 2005/2010/2015). No vehicle-km table was found. In 2025 the City of Skopje had **244,180 registered vehicles, of which 205,231 were passenger cars**. The Skopje Region had 276,082 vehicles and 230,795 passenger cars.

### Cited Findings

**Folder structure.** MAKStat → Transport has these sub-folders: Rail, Road transport, Air, Pipeline, E-rail census, E-road census, Infrastructure, Registered vehicles, Transport indicators, Traffic accidents, Regional statistics, Lake transport — [MAKStat API Transport](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/)

**A. Registered vehicles**
- `Transport/RegistriraniVozila/150_Trans_regi_veh_by_type_mun_ml.px`: "Registered road motor vehicles and trailers by years, by municipalities, number". It covers 82 units (national, "Skopje" plus all 10 Skopje municipalities and every other municipality) for 2012–2025, with types Total / motor-cycles / passenger cars / buses / goods vehicles / road tractors / tractors / work vehicles / trailers. Updated 2026-06-24 — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/150_Trans_regi_veh_by_type_mun_ml.px)
  - 2025 City of Skopje ("Skopje"): total 244,180; motorcycles 9,999; **passenger cars 205,231**; buses 1,095; goods vehicles 21,528; road tractors 2,044; tractors 558; work vehicles 191; trailers 3,534. National total 741,894, of which 615,382 are passenger cars — [same API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/150_Trans_regi_veh_by_type_mun_ml.px)
  - Passenger cars in City of Skopje: 172,921 (2022) → 184,646 (2023) → 193,356 (2024) → 205,231 (2025) — [same API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/150_Trans_regi_veh_by_type_mun_ml.px)
  - 2025 passenger cars by municipality: Aerodrom 31,321; Butel 17,546; Gazi Baba 25,560; Gjorche Petrov 16,373; Karposh 27,863; Kisela Voda 23,445; Saraj 10,787; Centar 31,226; Chair 16,602; Shuto Orizari 4,508. 2025 goods vehicles: Centar 5,021; Gazi Baba 3,238; Butel 2,780; Kisela Voda 2,449; Karposh 2,182; Saraj 1,828; Aerodrom 1,754; Gjorche Petrov 1,058; Chair 906; Shuto Orizari 312. 2025 buses: Gazi Baba 436 (by far the most); Centar 262 — [same API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/150_Trans_regi_veh_by_type_mun_ml.px)
- `Transport/RegistriraniVozila/200_Trans_prv_regi_voz_po_vid_OPST_ml.px`: first registrations by type, by municipalities — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/)
- `Transport/RegistriraniVozila/275_Trans_Reg_voz_Gorivo_ml.px`: vehicles by fuel type (gasoline, diesel, mixture, gasoline-gas, electricity, alcohol, hybrid), by municipality, 2012–2025 — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/275_Trans_Reg_voz_Gorivo_ml.px)
- `225_Trans_averageage_vehicle_ml.px` (average vehicle age 2003–2025) and `250_Trans_godina_proizv_ml.px` (vehicles by year of production, as of 31.12.2025), both national — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegistriraniVozila/)
- `Transport/RegionalniStatistiki/125_Trans_RegVozila_ml.px`: registered vehicles by region, 2007–2025. **Skopje Region 2025: total 276,082; passenger cars 230,795; goods vehicles 25,225; buses 1,154; motorcycles 10,700.** Skopje Region passenger cars: 171,388 (2020), 183,352 (2021), 192,454 (2022), 206,805 (2023), 217,031 (2024), 230,795 (2025) — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegionalniStatistiki/125_Trans_RegVozila_ml.px)
- `Transport/RegionalniStatistiki/175_Trans_vozila_ziteli_ml.px`: "Number of passenger cars per 1000 inhabitants, by regions". It gives national 338.1 (2025) but **Skopje Region 126.8 (2025), 119.1 (2024), 82.8 (2020)**. That is inconsistent with the region's own vehicle counts (see Inferences) — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegionalniStatistiki/175_Trans_vozila_ziteli_ml.px)

**B. Road network**
- `Transport/Infrastruktura/125_Trans_Op_06_11_LokPatMr_ml.px`: "Local road network, by municipalities, km", 2006–2025. City of Skopje 2025: 828 km local roads (654 asphalt/cobbled, 103 macadam, 51 earth, 20 designed). By municipality: Butel 241, Gazi Baba 231, Kisela Voda 177, Saraj 104, Gjorche Petrov 53, Shuto Orizari 37, Karposh 18, Aerodrom 4; Centar and Chair are ".." (no data) — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/Infrastruktura/125_Trans_Op_06_11_LokPatMr_ml.px)
- `Transport/Infrastruktura/555_Trans_MK_T29_ml.px`: "Roads and road categories, number and length in km", 1995–2025, national. 2025: total 14,969 km; trunk 946; regional 3,794; local 10,229; motorways 347 km; E-roads 553 km — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/Infrastruktura/555_Trans_MK_T29_ml.px)
- `Transport/RegionalniStatistiki/175_Trans_reg_06_11_LokPatMr_ml.px`: local road network by region — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegionalniStatistiki/)
- `Transport/Infrastruktura/150_Trans_most_opst_ml.px`: bridges on the local network, by municipality — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/Infrastruktura/)

**C. Traffic volumes (E-road census)**
- Folder `Transport/PopisEpatenSoobrakaj` (E-road census, updated 2017; one table re-touched 2026-11-02). It contains: `275_Trans_Mk_T21DolDelPGDS_ml.px` "Length of E-road sections by AADT"; `325_Trans_Mk_T31PunkSled_ml.px` "Counting posts on E Roads, 2005, 2010, 2015"; `550_Trans_T2_MK_Motsoobr_ml.px` "Motor traffic by vehicle category and type of traffic in 2005, 2010, 2015"; `600_Trans_MK_T71_Gustina_ml.px` "Motor traffic density data at counting posts on E Roads in 2005, 2010, 2015". The last one covers 27 counting posts (E-65, E-75, E-852, E-871 …) with variables: section length, **AADT**, % change, **% heavy vehicles** — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/PopisEpatenSoobrakaj/); [T71 API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/PopisEpatenSoobrakaj/600_Trans_MK_T71_Gustina_ml.px)

**D. Road / urban transport**
- `Transport/PatenTransport/225_Trans_MK_T54_ml.px`: "Urban transport network and equipment, by years", 2000–2025 (national). 2025: 436 lines; 8,704 km line length; 1,154 vehicles; 59,033 places; 34.919 million passengers; 217 million passenger-km. 2024: 461 lines; 1,151 vehicles; 37.888 million passengers — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/PatenTransport/225_Trans_MK_T54_ml.px)
- `RegionalniStatistiki/275_Trans_reg_06_11_PrevPatPr_ml.px` (passengers carried in road passenger transport, by region) and `325_Trans_reg_06_11_PrevPatTax_ml.px` (**taxi passengers by region**) — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/RegionalniStatistiki/)
- `IndikatoriZaTransport/125_Trans_pass_ucestvo_ml.px` "Passenger transport demand 1990–2025" and `225_Trans_pkm_BDP_ml.px` "Passenger transport indicators 2001–2024", both national — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/IndikatoriZaTransport/)

**E. Road traffic accidents (all national; no regional or municipal table in the Traffic accidents or Regional statistics folders)**
- Tables in `Transport/SoobrakajniNesreki`: 225 (injured by gender and age), 250 T_44 (accidents with casualties 1983–2025), 275 T_47a (casualties by accident type), **300 T_47b (by month, day of week, 2-hour band, 2007–2025)**, 325 T_48, **350 T_49 (by location: motorway / inside built-up / outside built-up; by light; by road surface, 2011–2025)**, 375 T_50 (alcohol), 400 T_45 (participant errors), 425 T_46 (participant category). All updated July 2026 — [API folder listing](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/SoobrakajniNesreki/)
- T_44: accidents with casualties 3,696 (2020), 4,069 (2021), 3,951 (2022), 4,274 (2023), 4,526 (2024), 4,374 (2025). Killed 125/116/124/127/142/132 — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/SoobrakajniNesreki/250_Trans_MK_T_44_ml.px)
- T_47b, injury accidents by 2-hour band in 2025 (national): 0–4 h 234; 4–6 59; 6–8 201; 8–10 335; 10–12 459; 12–14 585; **14–16 668 (peak)**; 16–18 575; 18–20 507; 20–22 395; 22–24 242. By weekday in 2025: Mon 631, Tue 604, Wed 604, Thu 640, Fri 657, Sat 593, Sun 531. July and August are the peak months (490 / 501) — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/SoobrakajniNesreki/300_Trans_MK_T_47b_ml.px)
- T_49, 2025: 2,814 of 4,374 accidents (64%) inside built-up areas; 204 on motorways; 1,356 outside built-up areas; 1,631 in darkness — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Transport/SoobrakajniNesreki/350_Trans_MK_T_49_ml.px)

**F. Population of the 10 municipalities (demand generation)**
- `Naselenie/ProcenkiNaselenie/ProcenkiPopis2021/Proceni31Dekemvri/31122021_Ops_Za_PX.px`: estimated resident population by municipality, single year of age (0–100+), sex, at 31 December 2021–2025 (updated 2026-07-07). Also available at 30 June (`Proceni30Juni/30062021_Ops_Za_PX.px`) and by region — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Naselenie/ProcenkiNaselenie/ProcenkiPopis2021/Proceni31Dekemvri/31122021_Ops_Za_PX.px); [folder](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Naselenie/ProcenkiNaselenie/ProcenkiPopis2021/)
  - Estimates for 31.12.2025: Aerodrom 77,264; Gazi Baba 69,013; Chair 64,219; Karposh 63,143; Kisela Voda 60,824; Centar 44,185; Gjorche Petrov 44,164; Saraj 39,853; Butel 38,130; Shuto Orizari 26,466 — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Naselenie/ProcenkiNaselenie/ProcenkiPopis2021/Proceni31Dekemvri/31122021_Ops_Za_PX.px)
- Census 2021 tables by municipality: `Popisi/Popis2021/NaselenieSet/T1001P21.px` (population, households, dwellings) and `.../VozrastiPol/T1019P21.px`, `T1020P21.px` (age and sex) — [API Popis2021](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Popisi/Popis2021/NaselenieSet/). Skopje Statistical Region had 607,007 inhabitants at Census 2021 — [Wikipedia, Skopje Statistical Region](https://en.wikipedia.org/wiki/Skopje_Statistical_Region) (secondary source)
- Settlement-level census data folder: `Popisi/Popis2021/NaselenieVkupno/PodatociNaselenie` — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Popisi/Popis2021/NaselenieVkupno/)

**G. Commuting (Census 2021)**
- `Popisi/Popis2021/NaselenieVkupno/NaseleniePopis2021/EkonomskiKarakteristiki/T1039P21.px`: "Total working age population aged 15+ by gender, according to the type of means of transport most often used to work or school, by municipalities, Census 2021" — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Popisi/Popis2021/NaselenieVkupno/NaseleniePopis2021/EkonomskiKarakteristiki/T1039P21.px)
  - City of Skopje, total 196,520: walk 25,987; bicycle 7,759; motorcycle 1,020; **city bus 26,763**; intercity bus 2,234; **car as driver 75,547**; car as passenger 8,138; train 19; other 1,256; does not travel 4,062; organised transport 3,989; more than one mode 21,176; unknown 18,570. The table also has a per-municipality split (e.g. Aerodrom 35,269 total, 14,250 car drivers; Centar 19,452 total, 5,947 walk) — [same API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Popisi/Popis2021/NaselenieVkupno/NaseleniePopis2021/EkonomskiKarakteristiki/T1039P21.px)
- `.../EkonomskiKarakteristiki/T1038P21.px`: "Active population engaged in occupation aged 15+, by gender, according to the municipality in which it works". Place-of-work categories: in settlement of residence / in another settlement / foreign country / unknown, for 83 units including City of Skopje and its 10 municipalities — [API](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Popisi/Popis2021/NaselenieVkupno/NaseleniePopis2021/EkonomskiKarakteristiki/T1038P21.px)
- Internal migration folder (`Naselenie/VnatresniMigracii`) exists, but it covers residence changes, not commuting — [API Naselenie](https://makstat.stat.gov.mk/PXWeb/api/v1/en/MakStat/Naselenie/)

### Inferences
- The passenger-car rate for the City of Skopje is about **389 cars per 1,000 inhabitants (2025)**: 205,231 cars divided by 527,261 people (the sum of the ten 31.12.2025 estimates). That is above the national figure of 338.1. MAKStat's regional table gives **126.8 for Skopje Region, which looks like a data error** (230,795 cars / ~0.6 M people ≈ 380). Use counts ÷ population rather than that table.
- Registrations are by owner's municipality. Centar (31k cars, 5k goods vehicles) and Gazi Baba (436 buses) are probably inflated by company and fleet registrations, including the public bus operator's depot. Per-municipality counts are therefore a proxy for trip-generation weights, not for where vehicles are actually garaged.
- For SUMO scaling: about 205k cars in the City (2025, +6% a year since 2022) combined with the Census mode shares (car driver ≈ 38% of the 196,520 commuters, ≈ 43% excluding "unknown") gives a check on the size of the morning-peak private-car demand. T1039P21 by municipality can weight the origin side of a `randomTrips`/`activitygen` or OD-based demand.
- The national accident hour profile (peak 12–18 h, low at 4–6 h) can serve as a rough check on daytime demand shape. Accident exposure is not traffic flow, so it should not be used as a direct time-of-day demand profile.
- E-road census AADT (2005–2015) is too old to validate 2025 congestion directly. It can still give % heavy vehicles and relative loads on the Skopje bypass and approach sections (E-65 / E-75).
- The urban transport table T54 is national, not Skopje-only. That it is dominated by Skopje (JSP plus private operators) is plausible but not stated in the source.

### Gaps
- **No vehicle-km (VKT) table** was found on MAKStat for road traffic, nationally or for Skopje. Only passenger-km and transport-demand indicators are available.
- **No Skopje or regional road-accident table** exists on MAKStat. All accident tables are national.
- **No urban traffic counts** (intersection or link volumes) for Skopje on MAKStat. The E-road census stops at 2015, and the AADT per counting post was not pulled in detail.
- T1038P21 gives "same settlement vs. another settlement", not a municipality-to-municipality OD matrix. No published Census 2021 commuting OD matrix was found.
- MAKStat's licence and terms of use were not checked. The data is public and free, but the exact reuse licence should be confirmed on stat.gov.mk.
- stat.gov.mk news releases ("Регистрирани патни моторни возила", "Сообраќајни незгоди") were not fetched. Web search did not surface them.

---

## Q2. Ministry of Interior (МВР, mvr.gov.mk): accident statistics and reports for Skopje (СВР Скопје), geolocated data

### Takeaway
The MVR website's "Анализи и статистики" section now holds only a crime "Збирна анализа 2010–2025" XLS and border statistics. No dedicated traffic statistics page or geolocated accident data was found. Accident counts broken down by police sector (СВР Скопје) are public only up to **2019**, in an MVR open dataset on data.gov.mk (XLS, CC0). Daily bulletins report individual accidents as free text.

### Cited Findings
- The MVR "Анализи и статистики" page links to "Гранични работи" and "Збирна анализа". The latter offers "ЗБИРНА АНАЛИЗА ЗА ВКУПЕН КРИМИНАЛИТЕТ 2010 – 2025" as XLS (`https://portal.mdt.gov.mk/post-body-files/analizi-i-statistiki-file-TL1Q.xls`) — [MVR Анализи и статистики](https://mvr.gov.mk/mk-MK/analizi-i-statistiki); [Збирна анализа](https://mvr.gov.mk/mk-MK/analizi-i-statistiki/zbirna-analiza)
- MVR publishes daily bulletins ("Дневни билтени", "Извадок на дел од дневните настани") that include traffic accidents as narrative text — [MVR дневни билтени](https://mvr.gov.mk/mk-MK/odnosi-so-javnost/dnevni-bilteni)
- MVR open dataset "Статистика сообраќај 2010-2019" (XLS, CC0, created 2020-03-06) — [data.gov.mk dataset](https://data.gov.mk/dataset/ctatnctnka-coo6pakaj-2010-2019); [direct XLS](https://data.gov.mk/dataset/0ea2d970-bee6-46e3-87ea-e7fd5b4740a8/resource/bd0af107-6623-4572-b899-a73b0ab16c67/download/portal-2010-2019-finalna-verzija-1.xls). Its traffic-related sheets are: "Вкупно сообраќајни незгоди по СВР", "Сообраќајни незгоди по видови", "Најчести фактори за сообраќајни незгоди" (also by СВР). The other sheets cover crime.
  - **СВР Скопје accidents with killed / with injured persons:** 2015: 43 / 1,633; 2016: 30 / 1,650; 2017: 35 / 1,617; 2018: 32 / 1,420; 2019: 29 / 1,011 — [direct XLS](https://data.gov.mk/dataset/0ea2d970-bee6-46e3-87ea-e7fd5b4740a8/resource/bd0af107-6623-4572-b899-a73b0ab16c67/download/portal-2010-2019-finalna-verzija-1.xls)
  - **СВР Скопје killed / injured persons:** 2017: 37 / 2,463; 2018: 36 / 2,146; 2019: 49 / 1,572. The 2019 deaths include the Laskarci bus crash on the Skopje–Tetovo motorway (15 killed) — [direct XLS](https://data.gov.mk/dataset/0ea2d970-bee6-46e3-87ea-e7fd5b4740a8/resource/bd0af107-6623-4572-b899-a73b0ab16c67/download/portal-2010-2019-finalna-verzija-1.xls)
  - National, all accidents (including property damage only with large damage): 4,019 (2017), 3,740 (2018), 3,233 (2019); injured 5,164 in 2019 — [direct XLS](https://data.gov.mk/dataset/0ea2d970-bee6-46e3-87ea-e7fd5b4740a8/resource/bd0af107-6623-4572-b899-a73b0ab16c67/download/portal-2010-2019-finalna-verzija-1.xls)
  - The most frequent causes listed are speeding, failure to yield, wrong lane/direction, and improper turning, nationally and by СВР — [direct XLS](https://data.gov.mk/dataset/0ea2d970-bee6-46e3-87ea-e7fd5b4740a8/resource/bd0af107-6623-4572-b899-a73b0ab16c67/download/portal-2010-2019-finalna-verzija-1.xls)
- Other MVR traffic datasets on data.gov.mk (XLSX, CC0, 2010–2017): "Сообраќајни незгоди по видови последици од 2010 до 2017" — [dataset](https://data.gov.mk/dataset/coo6pakajhn-he3rodn-no-bndobn-nocjiednun); "Најчести фактори за сообраќајни несреќи од 2010 до 2017" — [dataset](https://data.gov.mk/dataset/hajhectn-qpaktopn-3a-coo6pakajhn-hecpekn-od-2010-do-2017); "Вкупно сообраќајни незгоди по Сектори за внатрешни работи од 2010 до 2017 година" — [dataset](https://data.gov.mk/dataset/bkynho-coo6pakajhn-he3rodn-no-cektopn-3a-bhatpewhn-pa6otn-od-2010-do-2017-rodnha); "Споредбена статистика – сообраќај 2017 и 2018" (XLSX) — [dataset](https://data.gov.mk/dataset/cnoped6eha-ctatnctnka-coo6pakaj-2017-n-2018-rodnha); "Број на регистрирани возила според општината и видот на возилото од 2010 до 2017 година" (XLSX) — listed in [data.gov.mk search "МВР"](https://data.gov.mk/dataset?q=%D0%9C%D0%92%D0%A0) (slug truncated, so no direct link)
- 2020: 7,223 traffic collisions recorded and 125 killed nationally. The Interior Minister announced work on a "blackspot map" of severe-collision locations — [MIA](https://mia.mk/en/story/road-control-increased-citizens-are-safer-as-number-of-car-crashes-drops)
- From 01.12.2025, MVR began a trial of the "Безбеден Град" (Safe City) automated enforcement system, first in Skopje. It detects speeding, red-light running, expired registration and illegal parking, and recorded more than 100,000 violations in Skopje on 1 December 2025 alone — [RSBSP Annual Report 2025, p. ~3](https://rsbsp.org.mk/wp-content/uploads/2026/06/rsbsp-godisen-izvestaj-mkd-za-2025-godina.pdf)

### Inferences
- The MVR figure of 7,223 total collisions (2020) and the SSO figure of 3,696 accidents with casualties (2020) count different things: MVR includes property-damage-only collisions. When citing numbers, state which definition is used.
- СВР Скопје accounts for roughly 35–45% of the country's injury accidents in 2015–2019 (e.g. 1,617 of 3,882 in 2017). Applying that share to the 2025 national hour profile is one way to estimate a Skopje profile, with the assumption clearly flagged.
- Safe City cameras could become a source of traffic-flow and speed data, but nothing from them is published as open data.

### Gaps
- **No geolocated or point-level accident data** (coordinates, intersection, time) is published by MVR. No blackspot map publication was found. Access would probably need a Free Access to Public Information request (Барање за слободен пристап до информации од јавен карактер) to MVR or СВР Скопје.
- No СВР Скопје accident statistics after 2019 were found online. The 2010–2025 "Збирна анализа" XLS was not opened, so it is unknown whether it contains traffic sheets.
- No hour-of-day accident profile specific to Skopje was found.

---

## Q3. Republic Road Safety Council (РСБСП, rsbsp.org.mk)

### Takeaway
РСБСП publishes annual activity reports (PDF) with national casualty headlines, but no data tables, Skopje breakdowns or downloadable datasets.

### Cited Findings
- The РСБСП Annual Report for 2025 (PDF, Macedonian) states 132 road deaths in 2025 versus 142 in 2024 (−7%). It notes the country missed the Second National Road Safety Strategy target of fewer than 100 deaths a year (5 per 100,000). It describes the Safe City trial in Skopje. The rest is mostly campaigns and events — [RSBSP Годишен извештај 2025](https://rsbsp.org.mk/wp-content/uploads/2026/06/rsbsp-godisen-izvestaj-mkd-za-2025-godina.pdf)
- The site has a pedestrian-safety statistics/advice article — [rsbsp.org.mk статистика и совети за пешаци](https://rsbsp.org.mk/statistika-i-soveti-za-pogolema-bezbednost-na-peshacite-vo-soobrakjajot/)

### Inferences
- РСБСП is useful for context and for citing national fatality trends in the thesis, but not for calibration.

### Gaps
- No РСБСП dataset, accident database, or Skopje / municipality breakdown was found. The Municipal Road Safety Councils (ОСБСП) of the Skopje municipalities were not searched.

---

## Q4. National open-data portal (data.gov.mk = otvorenipodatoci.gov.mk) and City of Skopje open data

### Takeaway
otvorenipodatoci.gov.mk redirects to data.gov.mk, a CKAN portal with a JSON API and CC0 licences. Its traffic content is thin: the MVR 2010–2019 accident/vehicle files and one City of Skopje dataset, the **parking register of JP "Градски паркинг"**. **No separate City of Skopje open-data portal was found** (opendata.skopje.gov.mk did not resolve; skopje.gov.mk/mk/otvoreni-podatoci/ returned 404). The City publishes 17 datasets through data.gov.mk, mostly administrative. No datasets were found on traffic lights, road works, public transport (GTFS) or traffic counts.

### Cited Findings
- `https://otvorenipodatoci.gov.mk` redirects (HTTP 200) to `https://data.gov.mk/`. The CKAN API endpoint used was `https://data.gov.mk/api/3/action/package_search` — [data.gov.mk](https://data.gov.mk/)
- The national portal was set up by the Ministry of Information Society and Administration, following the 2018 Open Data Strategy — [OGP commitment MK0135](https://www.opengovpartnership.org/members/north-macedonia/commitments/MK0135/)
- City of Skopje datasets on data.gov.mk (organization "Град Скопје", plus "Град Скопје – Заштита на животната средина"). The only traffic-relevant one is **"Регистар на паркинзи и паркинг места со кои стопанисува ЈП „Градски паркинг“ – Скопје"**, available as XLSX and CSV under CC0 — [dataset](https://data.gov.mk/dataset/pernctap-ha-napknh3n-n-napknhr-mecta-co-kon-ctonahncyba-jtt-rpadckn-napknhr-ckonje); [CSV](https://data.gov.mk/dataset/5e4f6f66-7b4a-49a3-ae98-1a5dd385d25f/resource/26370661-1734-4ec3-b7ae-876a93351b1f/download/registar-na-parking-mesta-so-koi-stopanisuva-jp-gradski-parking.csv); [XLSX](https://data.gov.mk/dataset/5e4f6f66-7b4a-49a3-ae98-1a5dd385d25f/resource/7d906b37-893a-499f-8ff3-6f6a06e72e88/download/registar-na-parking-mesta-so-koi-stopanisuva-jp-gradski-parking.xlsx)
- The other City of Skopje datasets are: property 2021, administration register, public enterprises register, budget 2021 (revenues/expenditures), council members, public procurement 2021 (published, plan, contracts), funded NGO projects 2020, landslides in the Skopje region, torrent hotspots, public institutions, secondary schools, urban-equipment permits, and a well register for the Skopje region (2019) — [data.gov.mk search "Град Скопје"](https://data.gov.mk/dataset?q=%D0%93%D1%80%D0%B0%D0%B4+%D0%A1%D0%BA%D0%BE%D0%BF%D1%98%D0%B5)
- CKAN searches on data.gov.mk for "незгоди" (0 results), "семафори" (0), "јавен превоз" (0), "Јавно претпријатие за државни патишта" (0) and "сообраќај" (2, neither about Skopje road traffic) — [data.gov.mk](https://data.gov.mk/dataset)
- The City of Skopje's OGP commitment "To Resilient Skopje via Data Availability" ran from August 2018 to August 2020. A climate open-data report describes a planned City open-data portal — [OGP MK0135](https://www.opengovpartnership.org/members/north-macedonia/commitments/MK0135/); [Report Support for Open Climate Data (City of Skopje)](https://zivotnasredina.skopje.gov.mk/wp-content/uploads/2020/03/Report-Support-for-Open-Climate-Data_v2-MK.pdf)
- The ЖРСМ Инфраструктура dataset (railway stops open to passenger traffic, HTML) and a Bitola tow-service licence dataset also appear in traffic searches. They are not relevant to Skopje roads — [data.gov.mk search "сообраќај"](https://data.gov.mk/dataset?q=%D1%81%D0%BE%D0%BE%D0%B1%D1%80%D0%B0%D1%9C%D0%B0%D1%98)

### Inferences
- The parking register (locations and space counts of city-managed car parks) can define SUMO `parkingArea` elements and trip destinations in the centre.
- For signal timings, public-transport routes and traffic counts, the realistic route is a direct request (or a Free Access to Information request) to the City of Skopje Sector for Traffic, JSP Skopje, the Public Enterprise for State Roads (ЈПДП), or the Skopje traffic management centre. OSM / third-party GTFS are the fallback.

### Gaps
- No City of Skopje open-data portal is reachable. opendata.skopje.gov.mk gave no response, and jsp.com.mk also did not respond, so JSP data was not checked.
- No open datasets were found for: traffic-signal locations or plans, road works or closures, traffic counts, public-transport GTFS, or accident locations.
- The ЈПДП (state roads) automatic traffic counter data / annual AADT counts were not checked in this scope.

---

## Q5. Eurostat regional transport statistics for North Macedonia / Skopje region

### Takeaway
The Eurostat regional transport tables (`tran_r_vehst`, `tran_r_elvehst`, `tran_r_acci`) include North Macedonia **only at NUTS 2 level, MK00 = the whole country**. There is no NUTS3 (Skopje region) breakdown, so Eurostat adds nothing Skopje-specific beyond MAKStat.

### Cited Findings
- `tran_r_vehst` "Stock of vehicles by category and NUTS 2 region" (updated 2026-11-24). The geographic units for North Macedonia are only MK, MK0 and MK00. Total vehicles excluding trailers (TOT_X_TM): 476,668 (2020), 530,212 (2021), 537,073 (2022), 615,753 (2023), 645,367 (2024), 684,399 (2025). Lorries (LOR) 57,168 in 2025 — [Eurostat API tran_r_vehst](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tran_r_vehst?format=JSON&lang=EN&sinceTimePeriod=2019)
- `tran_r_elvehst` electric cars: 69 (2020), 561 (2023), 1,507 (2024), 2,047 (2025), equal to 0.33% of cars — [Eurostat API tran_r_elvehst](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tran_r_elvehst?format=JSON&lang=EN&sinceTimePeriod=2019)
- `tran_r_acci` "Victims in road accidents by NUTS 2 region": killed 125 (2020) … 142 (2024), 132 (2025); 78 per million inhabitants in 2024 — [Eurostat API tran_r_acci](https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/tran_r_acci?format=JSON&lang=EN&sinceTimePeriod=2019)

### Inferences
- The Eurostat vehicle stock (684,399 in 2025) matches MAKStat's 741,894 once trailers and tractors are excluded, so it is the same MVR register source.
- The NUTS3 code for the Skopje region was not needed, because Eurostat has no NUTS3 transport data for MK. Do not cite "MK007" without checking: in NUTS 2021 the Skopje region is believed to be MK008, but this was not verified here.

### Gaps
- No Eurostat dataset gives Skopje-level vehicles, accidents, traffic or vehicle-km. The Eurostat urban audit (`urb_*`) tables for Skopje were not checked in this scope.
