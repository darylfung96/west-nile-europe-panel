# References

The manuscript cites a key as `[@key]`. <!-- prose-ok: citation-format definition --> The rows below build the reference list, one entry per
line:

    key | authors | year | title | journal | volume | pages | doi | block | verified | claim

  `verified` is the date the DOI was resolved on Crossref, or `unverified`. Every
row here resolved on 2026-11-19. `claim` names the sentence the entry supports,
which is the check a resolving DOI cannot make.

  Check with `make bib`, which runs `scripts/check_bibliography.py` against
  `MANUSCRIPT.md`: unknown keys, uncited entries, block minimums and DOI
  resolution.

## Blocks

| Block | Holds | Minimum |
|---|---|---|
| `wnv-europe` | WNV in Europe: epidemiology, outbreaks, surveillance history | 20 |
| `climate-vector` | climate, temperature and vector biology | 15 |
| `land-water` | land cover, water, irrigation, habitat | 10 |
| `surveillance` | under-reporting, completeness, timeliness, case definitions | 8 |
| `transfer` | cross-validation, transportability, distribution shift | 8 |
| `count-models` | hurdle, negative binomial, zero inflation, scoring rules | 6 |
| `ml-epi` | machine learning in epidemiology and ecology | 6 |
| `reproducibility` | FAIR, open data, reproducible analysis | 4 |

## Entries


### wnv-europe (28)
- [@erazo2024] Erazo D, Grant E, Ghisbain G, et al. | 2024 | Contribution of climate change to the spatial expansion of West Nile virus in Europe | Nature Communications | 15 | 1196 | 10.1038/s41467-024-45290-3 | wnv-europe | 2026-12-04 | the split between climate and population density in the European expansion

- [@calistri2010] Calistri P | 2010 | Epidemiology of West Nile in Europe and in the Mediterranean Basin | The Open Virology Journal | 4 | 29-37 | 10.2174/1874357901004010029 | wnv-europe | 2026-11-19 | the historical shape of WNV in Europe and the Mediterranean
- [@sambri2013] Sambri V, Capobianchi M, Charrel R, et al. | 2013 | West Nile virus in Europe: emergence, epidemiology, diagnosis, treatment, and prevention | Clinical Microbiology and Infection | 19 | 699-704 | 10.1111/1469-0691.12211 | wnv-europe | 2026-11-19 | WNV emergence, diagnosis and prevention in Europe
- [@martin2019] Martin MF, Simonin Y | 2019 | West Nile virus historical progression in Europe | Virologie | 23 | 265-270 | 10.1684/vir.2019.0787 | wnv-europe | 2026-11-19 | the chronological progression of WNV across Europe
- [@petersen2009] Petersen LR | 2009 | Global Epidemiology of West Nile Virus | West Nile Encephalitis Virus Infection | n/a | 1-23 | 10.1007/978-0-387-79840-0_1 | wnv-europe | 2026-11-19 | global WNV epidemiology
- [@zannoli2019] Zannoli S, Sambri V | 2019 | West Nile Virus and Usutu Virus Co-Circulation in Europe: Epidemiology and Implications | Microorganisms | 7 | 184 | 10.3390/microorganisms7070184 | wnv-europe | 2026-11-19 | WNV and Usutu co-circulation in Europe
- [@young2019] Young JJ, Coulombier D, Domanović D, et al. | 2019 | One Health approach for West Nile virus surveillance in the European Union: relevance of equine data for blood safety | Eurosurveillance | 24 | n/a | 10.2807/1560-7917.es.2019.24.16.1800349 | wnv-europe | 2026-11-19 | the One Health surveillance arrangement in the EU
- [@barzon2009] Barzon L, Squarzon L, Cattai M, et al. | 2009 | West Nile virus infection in Veneto region, Italy, 2008-2009 | Eurosurveillance | 14 | n/a | 10.2807/ese.14.31.19289-en | wnv-europe | 2026-11-19 | the Veneto outbreak, Italy 2008-2009
- [@delbue2014] Delbue S, Ferrante P, Mariotto S, et al. | 2014 | Review of West Nile virus epidemiology in Italy and report of a case of West Nile virus encephalitis | Journal of NeuroVirology | 20 | 437-441 | 10.1007/s13365-014-0276-0 | wnv-europe | 2026-11-19 | Italian WNV epidemiology
- [@calistri2019] Calistri P, Conte A, Monaco F, et al. | 2019 | Possible drivers for the increased West Nile virus transmission in Italy in 2018 | International Journal of Infectious Diseases | 79 | 27-28 | 10.1016/j.ijid.2018.11.082 | wnv-europe | 2026-11-19 | drivers of the 2018 Italian increase
- [@calistri2014] Calistri P, Savini L, Candeloro L, et al. | 2016 | A Transitional Model for the Evaluation of West Nile Virus Transmission in Italy | Transboundary and Emerging Diseases | 63 | 485-496 | 10.1111/tbed.12290 | wnv-europe | 2026-11-19 | a transmission model for WNV in Italy
- [@lachmann2024] Lachmann R, Domingo C, Frank C, et al. | 2024 | West Nile Virus Emergence in Germany 2019: Looking for Hidden Human West Nile Virus Infections | Vector-Borne and Zoonotic Diseases | 24 | 396-401 | 10.1089/vbz.2023.0103 | wnv-europe | 2026-11-19 | Germany's 2019 emergence
- [@sotelo2009] Sotelo E, Fernandez-Pinero J, Llorente F, et al. | 2009 | Characterization of West Nile virus isolates from Spain: New insights into the distinct West Nile virus eco-epidemiology in the Western Mediterranean | Virology | 395 | 289-297 | 10.1016/j.virol.2009.09.013 | wnv-europe | 2026-11-19 | WNV isolates from Spain
- [@bakonyi2005] Bakonyi T, Hubálek Z, Rudolf I, et al. | 2005 | Novel Flavivirus or New Lineage of West Nile Virus, Central Europe | Emerging Infectious Diseases | 11 | 225-231 | 10.3201/eid1102.041028 | wnv-europe | 2026-11-19 | lineage 2 first described in central Europe
- [@papa2014] Papa A, Testa T, Papadopoulou E | 2014 | Detection of West Nile virus lineage 2 in the urine of acute human infections | Journal of Medical Virology | 86 | 2142-2145 | 10.1002/jmv.23949 | wnv-europe | 2026-11-19 | lineage 2 in acute human infection
- [@burki2018] Burki T | 2018 | Increase of West Nile virus cases in Europe for 2018 | The Lancet | 392 | 1000 | 10.1016/s0140-6736(18)32286-4 | wnv-europe | 2026-11-19 | the record 2018 European season
- [@bagcchi2026] Bagcchi S | 2026 | Increase of West Nile virus cases in Europe | The Lancet Infectious Diseases | 26 | e449 | 10.1016/s1473-3099(26)00540-2 | wnv-europe | 2026-11-19 | the most recent European increase
- [@wise2026] Wise J | 2026 | West Nile virus: Cases rise in parts of Europe | BMJ | 394 | e100417 | 10.1136/bmj-2026-100417 | wnv-europe | 2026-11-19 | the 2026 European season in the news record
- [@record2026] Science News | 2026 | Europe hit by a record West Nile virus season | Science | n/a | n/a | 10.1126/science.z17t5rf | wnv-europe | 2026-11-19 | the record 2026 season
- [@simonin2024] Simonin Y | 2024 | Circulation of West Nile Virus and Usutu Virus in Europe: Overview and Challenges | Viruses | 16 | 599 | 10.3390/v16040599 | wnv-europe | 2026-11-19 | contemporary WNV and USUV circulation in Europe
- [@malkinson2002] Malkinson M, Banet C | 2002 | The Role of Birds in the Ecology of West Nile Virus in Europe and Africa | Current Topics in Microbiology and Immunology | n/a | 309-322 | 10.1007/978-3-642-59403-8_15 | wnv-europe | 2026-11-19 | birds as the WNV reservoir in Europe and Africa
- [@gould2003] Gould EA | 2003 | Implications for Northern Europe of the emergence of West Nile virus in the USA | Epidemiology and Infection | 131 | 583-589 | 10.1017/s0950268803008707 | wnv-europe | 2026-11-19 | why WNV emergence mattered for northern Europe
- [@charles2003] Charles P, Zeller H, Bonnotte B, et al. | 2003 | Imported West Nile Virus Infection in Europe | Emerging Infectious Diseases | 9 | 750-750 | 10.3201/eid0906.020723 | wnv-europe | 2026-11-19 | imported WNV infection in Europe
- [@stiasny2013] Stiasny K, Aberle SW, Heinz FX | 2013 | Retrospective identification of human cases of West Nile virus infection in Austria (2009 to 2010) by serological differentiation from Usutu and other flavivirus infections | Eurosurveillance | 18 | n/a | 10.2807/1560-7917.es2013.18.43.20614 | wnv-europe | 2026-11-19 | retrospective identification of Austrian cases
- [@chevalier2011] Chevalier V, Lecollinet S, Durand B | 2011 | West Nile Virus in Europe: A Comparison of Surveillance System Designs in a Changing Epidemiological Context | Vector-Borne and Zoonotic Diseases | 11 | 1085-1091 | 10.1089/vbz.2010.0234 | wnv-europe | 2026-11-19 | how European surveillance designs differ
- [@pisani2016] Pisani G, Cristiano K, Pupella S, et al. | 2016 | West Nile Virus in Europe and Safety of Blood Transfusion | Transfusion Medicine and Hemotherapy | 43 | 158-167 | 10.1159/000446219 | wnv-europe | 2026-11-19 | blood safety and WNV in Europe
- [@barrett2014] Barrett ADT | 2014 | Economic Burden of West Nile Virus in the United States | The American Society of Tropical Medicine and Hygiene | 90 | 389-390 | 10.4269/ajtmh.14-0009 | wnv-europe | 2026-11-19 | the economic burden of WNV
- [@efsa2025] EFSA and ECDC | 2025 | Surveillance of West Nile virus infections in humans and animals in Europe, monthly report | EFSA Journal | 23 | n/a | 10.2903/j.efsa.2025.9594 | wnv-europe | 2026-11-19 | the EU One Health zoonoses report that supplies the counts
- [@gayle2020] Gayle AA | 2020 | Additive Compendium Map of Outbreak Risk Determinants of West Nile Virus in Europe at NUTS3 | medRxiv | n/a | n/a | 10.1101/2020.08.27.20183194 | wnv-europe | 2026-11-19 | a NUTS3-level map of WNV outbreak risk determinants

### climate-vector (19)

- [@farooq2022] Farooq Z, Rocklöv J, Wallin J, et al. | 2022 | Artificial intelligence to predict West Nile virus outbreaks with eco-climatic drivers | The Lancet Regional Health - Europe | 17 | 100370 | 10.1016/j.lanepe.2022.100370 | ml-epi | 2026-11-27 | XGBoost applied to European eco-climatic drivers, the boosted comparator
- [@serres2024] Serres K, Erazo D, Despréaux G, et al. | 2024 | Integrating indicator-based and event-based surveillance data for risk mapping of West Nile virus, Europe, 2006 to 2021 | Eurosurveillance | 29 | 2400084 | 10.2807/1560-7917.ES.2024.29.44.2400084 | surveillance | 2026-11-27 | what a surveillance-derived risk map can and cannot represent
- [@pappa2026] Pappa A, Kioutsioukis I. | 2026 | An explainable machine-learning framework for seasonal early warning of West Nile virus using predictive climate data | iScience | 29 | 118062 | 10.1016/j.isci.2026.118062 | ml-epi | 2026-11-27 | prospective seasonal-forecast benchmark, the contrast with a retrospective design
- [@angelou2025] Angelou A, Pappa A, Markov PV, et al. | 2025 | Early warning system of the seasonal West Nile virus infection risk in humans in northern Greece, 2020-2024 | Scientific Reports | 15 | 7129 | 10.1038/s41598-025-91996-9 | ml-epi | 2026-11-27 | municipal-level seasonal early warning in Greece
- [@hosseini2026] Hosseini S, Cohnstaedt LW, Marjani M, Scoglio C. | 2026 | A data-parsimonious model for long-term risk assessments of West Nile virus spillover | Scientific Reports | 16 | 16794 | 10.1038/s41598-026-47413-w | ml-epi | 2026-12-07 | long-horizon spillover risk from a parsimonious model, not a count forecast
- [@marini2021] Marini G, Manica M, Delucchi L, et al. | 2021 | Spring temperature shapes West Nile virus transmission in Europe | Acta Tropica | 215 | 105796 | 10.1016/j.actatropica.2020.105796 | climate-vector | 2026-11-19 | spring temperature as the leading European driver
- [@semenza2016] Semenza JC, Tran A, Espinosa L, et al. | 2016 | Climate change projections of West Nile virus infections in Europe: implications for blood safety practices | Environmental Health | 15 | n/a | 10.1186/s12940-016-0105-4 | climate-vector | 2026-11-19 | climate projections of WNV infection risk in Europe
- [@farooq2023] Farooq Z, Sjödin H, Semenza JC, et al. | 2023 | European projections of West Nile virus transmission under climate change scenarios | One Health | 16 | 100509 | 10.1016/j.onehlt.2023.100509 | climate-vector | 2026-11-19 | projected WNV transmission under climate scenarios
- [@heidecke2023] Heidecke J, Lavarello Schettini A, Rocklöv J | 2023 | West Nile virus eco-epidemiology and climate change | PLOS Climate | 2 | e0000129 | 10.1371/journal.pclm.0000129 | climate-vector | 2026-11-19 | WNV eco-epidemiology under climate change
- [@aivir2022] Fay RL, Keyel AC, Ciota AT | 2022 | West Nile virus and climate change | Advances in Virus Research | 111 | 147-193 | 10.1016/bs.aivir.2022.08.002 | climate-vector | 2026-11-19 | WNV and climate change, review
- [@paz2013] Paz S, Semenza J | 2013 | Environmental Drivers of West Nile Fever Epidemiology in Europe and Western Asia—A Review | International Journal of Environmental Research and Public Health | 10 | 3543-3562 | 10.3390/ijerph10083543 | climate-vector | 2026-11-19 | environmental drivers of WNV fever in Europe
- [@tran2014] Tran A, Sudre B, Paz S, et al. | 2014 | Environmental predictors of West Nile fever risk in Europe | International Journal of Health Geographics | 13 | n/a | 10.1186/1476-072x-13-26 | climate-vector | 2026-11-19 | environmental predictors of WNV risk across Europe
- [@marcantonio2015] Marcantonio M, Rizzoli A, Metz M, et al. | 2015 | Identifying the Environmental Conditions Favouring West Nile Virus Outbreaks in Europe | PLOS ONE | 10 | e0121158 | 10.1371/journal.pone.0121158 | climate-vector | 2026-11-19 | environmental conditions favouring European outbreaks
- [@paz2006] Paz S | 2006 | The west nile virus outbreak in Israel (2000) from a new perspective: The regional impact of climate change | International Journal of Environmental Health Research | 16 | 1-13 | 10.1080/09603120500392400 | climate-vector | 2026-11-19 | the 2000 Israel outbreak and its climate context
- [@richards2007] Richards SL, Mores CN, Lord CC, et al. | 2007 | Impact of Extrinsic Incubation Temperature and Virus Exposure on Vector Competence of Culex pipiens quinquefasciatus Say (Diptera: Culicidae) for West Nile Virus | Vector-Borne and Zoonotic Diseases | 7 | 629-636 | 10.1089/vbz.2007.0101 | climate-vector | 2026-11-19 | extrinsic incubation temperature and vector competence
- [@vollans2024] Vollans M, Day J, Cant S, et al. | 2024 | Modelling the temperature dependent extrinsic incubation period of West Nile Virus using Bayesian time delay models | Journal of Infection | 89 | 106296 | 10.1016/j.jinf.2024.106296 | climate-vector | 2026-11-19 | modelling the temperature-dependent incubation period
- [@heidecke2024] Heidecke J, Wallin J, Fransson P, et al. | 2024 | Uncovering temperature sensitivity of West Nile virus transmission: novel computational approaches to mosquito-pathogen trait responses | n/a | n/a | n/a | 10.1101/2024.09.16.613097 | climate-vector | 2026-11-19 | temperature sensitivity of WNV transmission
- [@becker2008] Becker N | 2008 | Influence of climate change on mosquito development and mosquito-borne diseases in Europe | Parasitology Research | 103 | 19-28 | 10.1007/s00436-008-1210-2 | climate-vector | 2026-11-19 | climate change and mosquito development
- [@dodson2012] Dodson BL, Kramer LD, Rasgon JL | 2012 | Effects of larval rearing temperature on immature development and West Nile virus vector competence of Culex tarsalis | Parasites & Vectors | 5 | n/a | 10.1186/1756-3305-5-199 | climate-vector | 2026-11-19 | larval temperature and vector development
- [@yoo2018] Yu D, Madras N, Zhu H | 2018 | Temperature-driven population abundance model for Culex pipiens and Culex restuans (Diptera: Culicidae) | Journal of Theoretical Biology | 443 | 28-38 | 10.1016/j.jtbi.2018.01.024 | climate-vector | 2026-11-19 | a temperature-driven Culex abundance model
- [@sambado2025] Sambado S, Sipin TJ, Rennie Z, et al. | 2025 | The paradoxical impact of drought on West Nile virus risk: insights from long-term ecological data | Proceedings of the Royal Society B: Biological Sciences | 292 | n/a | 10.1098/rspb.2025.1365 | climate-vector | 2026-11-19 | the paradoxical effect of drought on WNV risk
- [@sambado2026] Sambado S, MacDonald AJ, Konings AG, et al. | 2026 | Water availability has stronger effects on West Nile virus dynamics in water-limited regions | n/a | n/a | n/a | 10.64898/2026.05.29.728787 | climate-vector | 2026-11-19 | water availability as a stronger driver in water-limited regions
- [@sauer2022] Sauer FG, Timmermann E, Lange U, et al. | 2022 | Effects of Hibernation Site, Temperature, and Humidity on the Abundance and Survival of Overwintering Culex pipiens pipiens and Anopheles messeae (Diptera: Culicidae) | Journal of Medical Entomology | 59 | 2013-2021 | 10.1093/jme/tjac139 | climate-vector | 2026-11-19 | hibernation site, temperature and humidity for Culex
- [@goossens2026] Goossens S, Sohier C, De Regge N | 2026 | Vector competence of Belgian Anopheles plumbeus mosquitoes for West Nile virus under different temperature conditions | Parasites & Vectors | 19 | n/a | 10.1186/s13071-026-07346-9 | climate-vector | 2026-11-19 | vector competence of European mosquitoes for WNV

### land-water (16)
- [@pekel2016] Pekel JF, Cottam A, Gorelick N, et al. | 2016 | High-resolution mapping of global surface water and its long-term changes | Nature | 540 | 418-422 | 10.1038/nature20584 | land-water | 2026-12-04 | what the occurrence and recurrence bands mean

- [@deichmeister2011] Deichmeister JM, Telang A | 2011 | Abundance of West Nile virus mosquito vectors in relation to climate and landscape variables | Journal of Vector Ecology | 36 | 75-85 | 10.1111/j.1948-7134.2011.00143.x | land-water | 2026-11-19 | mosquito abundance against climate and landscape
- [@landuse2019] Talbot B, Ardis M, Kulkarni MA | 2019 | Influence of Demography, Land Use, and Urban Form on West Nile Virus Risk and Human West Nile Virus Incidence in Ottawa, Canada | Vector-Borne and Zoonotic Diseases | 19 | 533-539 | 10.1089/vbz.2018.2366 | land-water | 2026-11-19 | demography, land use and urban form in WNV risk
- [@urban2019] Weng Q | 2019 | Urban Ecology of West Nile Virus | Techniques and Methods in Urban Remote Sensing | n/a | 233-265 | 10.1002/9781119307303.ch10 | land-water | 2026-11-19 | urban ecology of WNV
- [@irrigation2024] Kovach TJ, Kilpatrick AM | 2024 | Irrigation increases and stabilizes mosquito populations and increases West Nile virus incidence | Scientific Reports | 14 | n/a | 10.1038/s41598-024-70592-3 | land-water | 2026-11-19 | irrigation increases and stabilises mosquito populations
- [@liu2012] Liu H, Weng Q | 2012 | Enhancing temporal resolution of satellite imagery for public health studies: A case study of West Nile Virus outbreak in Los Angeles in 2007 | Remote Sensing of Environment | 117 | 57-71 | 10.1016/j.rse.2011.06.023 | land-water | 2026-11-19 | satellite imagery for public-health studies
- [@yoo2013] Yoo EH | 2013 | Exploring space-time models for West Nile virus mosquito abundance data | Applied Geography | 45 | 203-210 | 10.1016/j.apgeog.2013.09.007 | land-water | 2026-11-19 | space-time models for WNV mosquito abundance
- [@ndvi2013] Pettorelli N | 2013 | The Normalized Difference Vegetation Index | n/a | n/a | n/a | 10.1093/acprof:osobl/9780199693160.001.0001 | land-water | 2026-11-19 | the NDVI as a vegetation index
- [@corine2] Feranec J | 2016 | Chapter 2 Project CORINE Land Cover | European Landscape Dynamics | n/a | 9-14 | 10.1201/9781315372860-3 | land-water | 2026-11-19 | the CORINE land cover project
- [@corine3] Feranec J, Hazeu G, Kosztra B, et al. | 2016 | Chapter 3 CORINE Land Cover Nomenclature | European Landscape Dynamics | n/a | 15-26 | 10.1201/9781315372860-4 | land-water | 2026-11-19 | the CORINE nomenclature
- [@corine7] Büttner G | 2016 | Chapter 7 CORINE Land Cover Products | European Landscape Dynamics | n/a | 55-58 | 10.1201/9781315372860-8 | land-water | 2026-11-19 | the CORINE land cover products
- [@jackson2006] Jackson BT, Paulson SL | 2006 | Seasonal abundance of Culex restuans and Culex pipiens in southwestern Virginia through ovitrapping | Journal of the American Mosquito Control Association | 22 | 206-212 | 10.2987/8756-971x(2006)22[206:saocra]2.0.co;2 | land-water | 2026-11-19 | seasonal Culex abundance and its drivers
- [@omeara2010] O'Meara GF, Cutwa-Francis M, Rey JR | 2010 | Seasonal Variation in the Abundance of Culex nigripalpus and Culex quinquefasciatus in Wastewater Ponds at Two Florida Dairies | Journal of the American Mosquito Control Association | 26 | 160-166 | 10.2987/09-5971.1 | land-water | 2026-11-19 | seasonal variation in Culex abundance
- [@habitat2021] Moua Y, Kotchi SO, Ludwig A, et al. | 2021 | Mapping the Habitat Suitability of West Nile Virus Vectors in Southern Quebec and Eastern Ontario, Canada, with Species Distribution Modeling and Satellite Earth Observation Data | Remote Sensing | 13 | 1637 | 10.3390/rs13091637 | land-water | 2026-11-19 | habitat suitability mapping for WNV vectors
- [@rs2019] Parselia E, Kontoes C, Tsouni A, et al. | 2019 | Satellite Earth Observation Data in Epidemiological Modeling of Malaria, Dengue and West Nile Virus: A Scoping Review | Remote Sensing | 11 | 1862 | 10.3390/rs11161862 | land-water | 2026-11-19 | earth observation in epidemiological modelling
- [@mosq2026] Baafi J, Zhu H | 2026 | Modeling Mosquito Dynamics and West Nile Virus Risk in Canada: A Systematic Mapping Review of Approaches and Research Gaps | n/a | n/a | n/a | 10.32942/x2v70s | land-water | 2026-11-19 | a systematic review of mosquito dynamics and WNV risk
- [@eidson2001] Eidson M, Miller J, Kramer L, et al. | 2001 | Dead Crow Densities and Human Cases of West Nile Virus, New York State, 2000 | Emerging Infectious Diseases | 7 | 662-664 | 10.3201/eid0704.017411 | land-water | 2026-11-19 | dead crow density as an early indicator

### surveillance (11)

- [@gonorrhea2009] Hsieh YH, Kuo MJ, Hsieh TC, et al. | 2009 | Underreporting and underestimation of gonorrhea cases in the Taiwan National Gonorrhea Notifiable Disease System in the Tainan region: evaluation by a pilot physician-based sentinel surveillance on Neisseria gonorrhoeae infection | International Journal of Infectious Diseases | 13 | e413-e419 | 10.1016/j.ijid.2009.02.006 | surveillance | 2026-11-19 | under-reporting measured against a notification system
- [@aids2002] Books SJ | 2002 | Regarding “The Completeness, Validity, and Timeliness of AIDS Surveillance Data” | Annals of Epidemiology | 12 | 284 | 10.1016/s1047-2797(02)00249-1 | surveillance | 2026-11-19 | completeness, validity and timeliness of surveillance data
- [@seroprev2020] METZ M, Olufemi O, Daly J, et al. | 2020 | Systematic review and meta-analysis of the seroprevalence of West Nile virus in equids in Europe between 2001 and 2018 | n/a | n/a | n/a | 10.22541/au.159835327.72641685 | surveillance | 2026-11-19 | seroprevalence and the hidden infection fraction
- [@seroprev2023] Feng H, Vicco A, Marini G, et al. | 2023 | A Systematic Review of West Nile Virus (Wnv) Human Seroprevalence in Europe | n/a | n/a | n/a | 10.2139/ssrn.4655110 | surveillance | 2026-11-19 | a systematic review of WNV seroprevalence in Europe
- [@greece2026] Christodoulou M, Billinis C, Papagiannis D | 2026 | West Nile virus in Greece: One Health surveillance for early warning | Academia Global and Public Health | 2 | n/a | 10.20935/acadphealth8615 | surveillance | 2026-11-19 | Greek One Health surveillance for early warning
- [@timeliness2026] Rosu ME, Sacco C, Giufrè M, et al. | 2026 | Evaluation of the simplicity, representativeness, data completeness and timeliness of the national surveillance system for invasive Haemophilus influenzae disease in Italy, 2016–2023 | Scientific Reports | 16 | n/a | 10.1038/s41598-026-59945-2 | surveillance | 2026-11-19 | simplicity, representativeness, completeness and timeliness of surveillance
- [@idnow2026] Martinot M | 2026 | The interest and benefits of real-time mapping of notifiable infectious diseases | Infectious Diseases Now | 56 | 105188 | 10.1016/j.idnow.2025.105188 | surveillance | 2026-11-19 | real-time mapping of notifiable diseases
- [@cdi2015] NNDSS Annual Report Writing Group | 2015 | Australia’s notifiable disease status, 2012: Annual report of the National Notifiable Diseases Surveillance System | Communicable Diseases Intelligence | 39 | 46-136 | 10.33321/cdi.2015.39.7 | surveillance | 2026-11-19 | an annual notifiable disease report as a data source
- [@cdi2019] NNDSS Annual Report Writing Group | 2019 | Australia’s notifiable disease status, 2015: Annual report of the National Notifiable Diseases Surveillance System | Communicable Diseases Intelligence | 43 | n/a | 10.33321/cdi.2019.43.6 | surveillance | 2026-11-19 | a second annual notifiable disease report
- [@cdi2021] NNDSS Annual Report Writing Group | 2021 | Australia’s notifiable disease status, 2016: Annual report of the National Notifiable Diseases Surveillance System | Communicable Diseases Intelligence | 45 | n/a | 10.33321/cdi.2021.45.28 | surveillance | 2026-11-19 | a third annual notifiable disease report
- [@def2019] Lair S, Shearn-Bochsler VI, Zimmer M | 2024 | West Nile virus (avian) case definition for wildlife | Techniques and Methods | n/a | n/a | 10.3133/tm19c1 | surveillance | 2026-11-19 | a wildlife case definition for WNV

### transfer (11)
- [@field2007] Field CA, Welsh AH | 2007 | Bootstrapping clustered data | Journal of the Royal Statistical Society Series B | 69 | 369-390 | 10.1111/j.1467-9868.2007.00593.x | transfer | 2026-12-04 | resampling clusters rather than rows
- [@cameron2008] Cameron AC, Gelbach JB, Miller DL | 2008 | Bootstrap-based improvements for inference with clustered errors | Review of Economics and Statistics | 90 | 414-427 | 10.1162/rest.90.3.414 | transfer | 2026-12-04 | few-cluster bootstrap inference

- [@roberts2017] Roberts DR, Bahn V, Ciuti S, et al. | 2017 | Cross‐validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure | Ecography | 40 | 913-929 | 10.1111/ecog.02881 | transfer | 2026-11-19 | cross-validation for temporally and spatially structured data
- [@blockcv2020] Ploton P, Mortier F, Réjou-Méchain M, et al. | 2020 | Spatial validation reveals poor predictive performance of large-scale ecological mapping models | Nature Communications | 11 | n/a | 10.1038/s41467-020-18321-y | transfer | 2026-11-19 | spatial validation revealing poor predictive performance
- [@maxent2010] Elith J, Phillips SJ, Hastie T, et al. | 2011 | A statistical explanation of MaxEnt for ecologists | Diversity and Distributions | 17 | 43-57 | 10.1111/j.1472-4642.2010.00725.x | transfer | 2026-11-19 | the statistical basis of a presence-only spatial model
- [@guisan2005] Guisan A, Thuiller W | 2005 | Predicting species distribution: offering more than simple habitat models | Ecology Letters | 8 | 993-1009 | 10.1111/j.1461-0248.2005.00792.x | transfer | 2026-11-19 | species distribution models beyond habitat suitability
- [@strobl2007] Strobl C, Boulesteix AL, Zeileis A, et al. | 2007 | Bias in random forest variable importance measures: Illustrations, sources and a solution | BMC Bioinformatics | 8 | n/a | 10.1186/1471-2105-8-25 | transfer | 2026-11-19 | bias in random-forest variable importance
- [@olden2004] OLDEN J | 2004 | An accurate comparison of methods for quantifying variable importance in artificial neural networks using simulated data | Ecological Modelling | n/a | n/a | 10.1016/s0304-3800(04)00156-5 | transfer | 2026-11-19 | comparing methods for variable importance
- [@zuur2009] Zuur AF, Ieno EN, Elphick CS | 2009 | A protocol for data exploration to avoid common statistical problems | Methods in Ecology and Evolution | 1 | 3-14 | 10.1111/j.2041-210x.2009.00001.x | transfer | 2026-11-19 | a data-exploration protocol before modelling
- [@icejam2007] Mahabir C, Hicks F, Fayek AR | 2007 | Transferability of a neuro-fuzzy river ice jam flood forecasting model | Cold Regions Science and Technology | 48 | 188-201 | 10.1016/j.coldregions.2006.12.004 | transfer | 2026-11-19 | transferability of a fitted environmental model
- [@flow2017] Chen W, Olden JD | 2017 | Evaluating transferability of flow–ecology relationships across space, time and taxonomy | Freshwater Biology | 63 | 817-830 | 10.1111/fwb.13041 | transfer | 2026-11-19 | transferability of ecological relationships across space and time
- [@transport2022] Fehr J, Piccininni M, Kurth T, et al. | 2022 | Assessing the transportability of clinical prediction models for cognitive impairment using causal models | n/a | n/a | n/a | 10.1101/2022.03.01.22271617 | transfer | 2026-11-19 | assessing transportability of a clinical prediction model
- [@gen2003] Nadeau C, Bengio Y | 2003 | Inference for the Generalization Error | Machine Learning | 52 | 239-281 | 10.1023/a:1024068626366 | transfer | 2026-11-19 | inference for the generalisation error

### count-models (10)

- [@mullahy1986] Mullahy J | 1986 | Specification and testing of some modified count data models | Journal of Econometrics | 33 | 341-365 | 10.1016/0304-4076(86)90002-3 | count-models | 2026-11-19 | the hurdle specification for count data
- [@lambert1992] Lambert D | 1992 | Zero-Inflated Poisson Regression, with an Application to Defects in Manufacturing | Technometrics | 34 | 1 | 10.2307/1269547 | count-models | 2026-11-19 | zero-inflated Poisson as the alternative to a hurdle
- [@hilbe2011] Hilbe JM | 2011 | Negative Binomial Regression | n/a | n/a | n/a | 10.1017/cbo9780511973420 | count-models | 2026-11-19 | the negative binomial variance function
- [@cameron2013] Cameron AC, Trivedi PK | 2013 | Regression Analysis of Count Data | n/a | n/a | n/a | 10.1017/cbo9781139013567 | count-models | 2026-11-19 | regression analysis of count data
- [@gneiting2007] Gneiting T, Raftery AE | 2007 | Strictly Proper Scoring Rules, Prediction, and Estimation | Journal of the American Statistical Association | 102 | 359-378 | 10.1198/016214506000001437 | count-models | 2026-11-19 | strictly proper scoring rules
- [@overdisp1995] Lindsey Jk | 1995 | Overdispersion and cluster models | Modelling Frequency and Count Data | n/a | 231-258 | 10.1093/oso/9780198523314.003.0010 | count-models | 2026-11-19 | overdispersion and cluster models
- [@overdisp2008] VIVES J | 2008 | OVERDISPERSION TESTS IN COUNT-DATA ANALYSIS | Psychological Reports | 103 | 145 | 10.2466/pr0.103.5.145-160 | count-models | 2026-11-19 | tests for overdispersion in count data
- [@hurdle2012] SAFFAR SE, ADNAN R, GREENE W | 2012 | PARAMETER ESTIMATION ON HURDLE POISSON REGRESSION MODEL WITH CENSORED DATA | Jurnal Teknologi | 57 | n/a | 10.11113/jt.v57.1533 | count-models | 2026-11-19 | parameter estimation for a hurdle Poisson model
- [@zip2019] Adarabioyo MI, Ipinyomi RA | 2019 | Comparing Zero-inflated Poisson, Zero-inflated Negative Binomial and Zero-inflated Geometric in Count Data with Excess Zero | Asian Journal of Probability and Statistics | n/a | 1-10 | 10.9734/ajpas/2019/v4i230113 | count-models | 2026-11-19 | comparing zero-inflated and hurdle specifications
- [@bootstrap1979] Efron B | 1979 | Bootstrap Methods: Another Look at the Jackknife | The Annals of Statistics | 7 | 1-26 | 10.1214/aos/1176344552 | count-models | 2026-11-19 | the bootstrap for interval estimation

### ml-epi (7)

- [@breiman2001] Breiman L | 2001 | Random Forests | Machine Learning | 45 | 5-32 | 10.1023/a:1010933404324 | ml-epi | 2026-11-19 | random forests
- [@xgboost2016] Chen T, Guestrin C | 2016 | XGBoost | Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining | n/a | 785-794 | 10.1145/2939672.2939785 | ml-epi | 2026-11-19 | gradient boosting as the challenger model
- [@mlsurv2026] Geffroy M, Bogado Machuca JV, Suzán G, et al. | 2026 | Advances in mosquito-borne disease surveillance using machine learning | New Microbes and New Infections | 71 | 101757 | 10.1016/j.nmni.2026.101757 | ml-epi | 2026-11-19 | machine learning in mosquito-borne disease surveillance
- [@mltransl2026] Ohia CM, Jannatkhah M, Ahmad T | 2026 | Translational applications of artificial intelligence and machine learning for mosquito-borne disease control in low- and middle-income countries | Public Health | 258 | 106369 | 10.1016/j.puhe.2026.106369 | ml-epi | 2026-11-19 | translational machine learning in public health
- [@spatialdiff2026] Farooq Z, Semenza J | 2026 | Spatial diffusion and climatic suitability shape West Nile Virus invasion risk across Europe | n/a | n/a | n/a | 10.21203/rs.3.rs-10383062/v1 | ml-epi | 2026-11-19 | spatial diffusion and climatic suitability across Europe
- [@forecast2026] Harsita H | 2026 | Forecasting human West Nile Virus cases using eco-climate and demographic surveillance data | n/a | n/a | n/a | 10.58445/rars.3959 | ml-epi | 2026-11-19 | forecasting human WNV cases from eco-climate drivers

### reproducibility (6)

- [@fair2016] Wilkinson MD, Dumontier M, Aalbersberg IJ, et al. | 2016 | The FAIR Guiding Principles for scientific data management and stewardship | Scientific Data | 3 | n/a | 10.1038/sdata.2016.18 | reproducibility | 2026-11-19 | the FAIR principles
- [@fair2022] Dumontier M | 2022 | A formalization of one of the main claims of “The FAIR Guiding Principles for scientific data management and stewardship” by Wilkinson et al. 2016 | Data Science | 5 | 53-56 | 10.3233/ds-210047 | reproducibility | 2026-11-19 | formalising the FAIR claims
- [@opensci2021] Isbell DR | 2021 | Open Science, Data Analysis, and Data Sharing | n/a | n/a | n/a | 10.31219/osf.io/pdj9y | reproducibility | 2026-11-19 | open science, data analysis and data sharing
- [@rdm2024] Sunami N | 2024 | Research Data Management towards FAIR | n/a | n/a | n/a | 10.53962/kr9t-rzak | reproducibility | 2026-11-19 | research data management towards FAIR
- [@repro2007] Suber P | 2007 | OA for text, data, and code to make research reproducible | n/a | n/a | n/a | 10.63485/2w8zh-6te13 | reproducibility | 2026-11-19 | open text, data and code for reproducible research
- [@repro2025] Bogan A, Platt L | 2025 | Advancing reproducible and transparent research with practical skills in data and code management | n/a | n/a | n/a | 10.22541/essoar.176590620.05979262/v1 | reproducibility | 2026-11-19 | practical steps for reproducible research
