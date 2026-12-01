<div align="center">

# Česká toponymie pro GeoGuessr

[🇬🇧 English](README.md) &nbsp;|&nbsp; **🇨🇿 Čeština** &nbsp;|&nbsp; [🗺️ Interaktivní mapa](https://waal42.github.io/czech-toponymy/)

*Automatizovaná analýza českých místních jmen, tmavé kartografické mapy a interaktivní regex prohlížeč postavený čistě na oficiálních otevřených datech ČÚZK RÚIAN.*

</div>

---

Projekt inspirovaný repozitářem [MX-Futhark/geoguessr-docs](https://github.com/MX-Futhark/geoguessr-docs/tree/master/general-french-toponymy) mapuje **33 vybraných toponymických vzorů** napříč **15 282 oficiálními sídly ČR** (**6 258** samostatných obcí + **9 024** unikátních částí obcí) z datové sady **ČÚZK RÚIAN** (`ST_UKSG`, stav `2026-11`, licence CC-BY 4.0).

> **Proč řadíme kraje podle podílu (`%` v kraji)?**
> Středočeský kraj má násobně více obcí než např. Karlovarský. Řazení krajů podle **procentuálního podílu sídel v daném kraji** eliminuje zkreslení hustotou osídlení a dává přesnější regionguessing signál pro GeoGuessr.

### Interaktivní webová mapa (GitHub Pages)
👉 **[Otevřít interaktivní mapu české toponymie](https://waal42.github.io/czech-toponymy/)**

Ve složce [`web/`](web/) najdete čistě klientskou interaktivní aplikaci (Vite + TypeScript + D3-geo/Canvas):
- Okamžité přepínání jazyka **EN / CZ** a režimu **Dark / Light**
- **Live Regex Sandbox** (včetně volby ignorovat diakritiku) nad všemi 15 282 sídly v reálném čase
- Filtr **Všechna sídla** / **Pouze obce** / **Pouze části obcí** a sdílitelné URL odkazy

---

## Obsah
- [Přípony osídlení](#settlement-suffixes) (8)
- [Kolonizační a historické názvy](#medieval-colonization) (7)
- [Německé kořeny a pohraničí](#germanic-borderland) (5)
- [Předložkové, říční a zemské vazby](#prepositional-clauses) (7)
- [Příroda, terén a vegetace](#nature-landscape) (6)
- [Lokální spuštění](#lokalni-spusteni)
- [Zdroj dat a licence](#zdroj-dat-a-licence)

---

<a id="settlement-suffixes"></a>
## Přípony osídlení

Klasické slovanské patronymické, přivlastňovací a obyvatelské přípony, které odhalují starosídelní oblasti i rozdíly mezi Čechami, Moravou a Slezskem.

### Srovnání: -ice vs. -ov vs. -any

Společné porovnání tří nejvýraznějších slovanských přípon osídlení v ČR.

| Řada | Regex | Počet | Podíl | Top kraj (podíl v kraji) | Ukázky sídel |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **-ice** | `ice(?:$|[\s-])` | 4 014 | 26,3 % | Jihomoravský (39,5 %) | Albrechtice, Albrechtice nad Orlicí, Albrechtice nad Vltavou, Albrechtice v Jizerských horách |
| **-ov** | `ov(?:$|[\s-])` | 2 192 | 14,3 % | Vysočina (21,0 %) | Adamov, Alojzov, Archlebov, Bakov nad Jizerou |
| **-any** | `any(?:$|[\s-])` | 393 | 2,6 % | Praha (5,3 %) | Bařice-Velké Těšany, Blšany, Blšany u Loun, Borkovany |

> **GeoGuessr tip:** Všechny tři výrazně řídnou v horském pohraničí (bývalé Sudety). -any sledují úrodné nížiny Polabí, Poohří a Hané, zatímco -ice a -ov pokrývají celé vnitrozemí.

![Srovnání: -ice vs. -ov vs. -any](assets/maps/compare-ice-ov-any.png)

### Přípona -ice

Patronymická slovanská přípona (původně 'lidé náležející zakladateli').

- **Regex:** `ice(?:$|[\s-])`
- **Nalezeno:** **4 014** sídel (26,3 % ze všech — 1 914 obcí, 2 100 částí obcí)
- **Top kraje (podíl v kraji):** Jihomoravský (39,5 %, 365) · Zlínský (33,1 %, 148) · Moravskoslezský (31,4 %, 201)

- **Příklady:** Albrechtice, Albrechtice nad Orlicí, Albrechtice nad Vltavou, Albrechtice v Jizerských horách, Arneštovice, Arnoltice

> **GeoGuessr tip:** Velmi husté v jižních a středních Čechách, na Vysočině a Moravě; výrazně řídne na Karlovarsku, Frýdlantsku a v horském pohraničí.

![Přípona -ice](assets/maps/suffix-ice.png)

### Přípona -ovice

Rozšířená patronymická přípona s výrazným zastoupením na Moravě a ve Slezsku.

- **Regex:** `ovice(?:$|[\s-])`
- **Nalezeno:** **1 510** sídel (9,9 % ze všech — 706 obcí, 804 částí obcí)
- **Top kraje (podíl v kraji):** Moravskoslezský (18,2 %, 117) · Jihomoravský (16,3 %, 151) · Zlínský (14,3 %, 64)

- **Příklady:** Arneštovice, Barchovice, Bartošovice, Bartošovice v Orlických horách, Batňovice, Bačkovice

> **GeoGuessr tip:** Silná koncentrace ve Zlínském, Jihomoravském, Olomouckém a Moravskoslezském kraji; vedlejší pás vede středními a jižními Čechami.

![Přípona -ovice](assets/maps/suffix-ovice.png)

### Přípona -ov

Přivlastňovací přípona mužského rodu ('dvůr/majetek zakladatele').

- **Regex:** `ov(?:$|[\s-])`
- **Nalezeno:** **2 192** sídel (14,3 % ze všech — 839 obcí, 1 353 částí obcí)
- **Top kraje (podíl v kraji):** Vysočina (21,0 %, 297) · Olomoucký (19,4 %, 152) · Karlovarský (18,7 %, 99)

- **Příklady:** Adamov, Alojzov, Archlebov, Bakov nad Jizerou, Barchov, Bartoušov

> **GeoGuessr tip:** Nejsilnější zastoupení na Vysočině, Pardubicku, ve východních/jižních Čechách a na jižní Moravě; slabší na Karlovarsku a v SZ pohraničí.

![Přípona -ov](assets/maps/suffix-ov.png)

### Přípona -any

Obyvatelská přípona ('lidé sídlící u/na ...') vázaná na nejstarší úrodné nížiny.

- **Regex:** `any(?:$|[\s-])`
- **Nalezeno:** **393** sídel (2,6 % ze všech — 212 obcí, 181 částí obcí)
- **Top kraje (podíl v kraji):** Praha (5,3 %, 6) · Ústecký (5,2 %, 61) · Jihomoravský (4,8 %, 44)

- **Příklady:** Bařice-Velké Těšany, Blšany, Blšany u Loun, Borkovany, Borovany, Božičany

> **GeoGuessr tip:** Skvělý indikátor starosídelních nížin! Silné v Ústeckém a Středočeském kraji (Poohří, Polabí), na Plzeňsku a jižní/střední Moravě; na Vysočině a v horách téměř chybí.

![Přípona -any](assets/maps/suffix-any.png)

### Přípona -ín

Přivlastňovací přípona s hustým výskytem ve vnitrozemí Čech i Moravy.

- **Regex:** `ín(?:$|[\s-])`
- **Nalezeno:** **672** sídel (4,4 % ze všech — 263 obcí, 409 částí obcí)
- **Top kraje (podíl v kraji):** Ústecký (6,9 %, 80) · Olomoucký (6,8 %, 53) · Vysočina (6,1 %, 86)

- **Příklady:** Banín, Bačetín, Bdín, Bechlín, Bohdalín, Bohdašín

> **GeoGuessr tip:** Časté ve středních a jižních Čechách, na Vysočině i na Moravě (Zlín, Jihomoravský kraj); mnohem vzácnější v severozápadním pohraničí.

![Přípona -ín](assets/maps/suffix-in.png)

### Přípona -ky

Množné číslo zdrobnělin a hromadných jmen (např. Benátky, Roztoky, Paseky).

- **Regex:** `ky(?:$|[\s-])`
- **Nalezeno:** **584** sídel (3,8 % ze všech — 213 obcí, 371 částí obcí)
- **Top kraje (podíl v kraji):** Jihomoravský (6,3 %, 58) · Zlínský (5,2 %, 23) · Olomoucký (5,1 %, 40)

- **Příklady:** Albrechtičky, Bačalky, Benátky, Benátky nad Jizerou, Bezděčí u Trnávky, Biskoupky

> **GeoGuessr tip:** Široké rozšíření s vrcholy ve středních a východních Čechách a na Moravě; užitečné v kombinaci s kořenem (např. Paseky na východě).

![Přípona -ky](assets/maps/suffix-ky.png)

### Přípona -sko

Přípona středního rodu (např. Blansko, Holicko, Lipsko).

- **Regex:** `sko(?:$|[\s-])`
- **Nalezeno:** **107** sídel (0,7 % ze všech — 39 obcí, 68 částí obcí)
- **Top kraje (podíl v kraji):** Zlínský (1,8 %, 8) · Liberecký (1,7 %, 13) · Olomoucký (1,3 %, 10)

- **Příklady:** Blansko, Budětsko, Bílsko, Bílsko u Hořic, Březsko, Chotilsko

> **GeoGuessr tip:** Poměrně vzácný vzor — tvoří menší shluky ve východních a středních Čechách a na Moravě.

![Přípona -sko](assets/maps/suffix-sko.png)


<a id="medieval-colonization"></a>
## Kolonizační a historické názvy

Vrcholně středověká kolonizace (12.–14. století) — Lhoty s dočasným osvobozením od dávek, vymezené Újezdy či žďářené osady.

### Lhota / Lhotka / Lhoty

Středověké kolonizační vsi s dočasným osvobozením od dávek (lhůtou) — přes 300 sídel v ČR.

- **Regex:** `(?:^|[\s-])lh[oů]t`
- **Nalezeno:** **315** sídel (2,1 % ze všech — 84 obcí, 231 částí obcí)
- **Top kraje (podíl v kraji):** Zlínský (4,5 %, 20) · Jihočeský (2,8 %, 56) · Královéhradecký (2,7 %, 30)

- **Příklady:** Balkova Lhota, Bradlecká Lhota, Bílá Lhota, Chodská Lhota, Dlouhá Lhota, Dolní Lhota

> **GeoGuessr tip:** Ikonický vzor české kolonizace! Tvoří hustý oblouk přes střední, jižní a východní Čechy, Vysočinu a střední/východní Moravu, ale téměř zcela se vyhýbá pohraničí.

![Lhota / Lhotka / Lhoty](assets/maps/col-lhota.png)

### Újezd / Újezdec

Raně středověká darovaná území vymezená 'objetím' na koni.

- **Regex:** `(?:^|[\s-])újezd`
- **Nalezeno:** **113** sídel (0,7 % ze všech — 51 obcí, 62 částí obcí)
- **Top kraje (podíl v kraji):** Plzeňský (1,8 %, 28) · Praha (1,8 %, 2) · Zlínský (1,1 %, 5)

- **Příklady:** Bílý Újezd, Chodský Újezd, Dlouhý Újezd, Dolní Újezd, Drahoňův Újezd, Horní Újezd

> **GeoGuessr tip:** Vázáno na starší vnitrozemské oblasti: střední, západní a jižní Čechy, Pardubicko a jižní/střední Moravu — v severních horách téměř chybí.

![Újezd / Újezdec](assets/maps/col-ujezd.png)

### Žďár / Žďárek

Osady vzniklé žďářením (vypalováním) lesa při kolonizaci vyšších poloh.

- **Regex:** `(?:^|[\s-])žďár`
- **Nalezeno:** **48** sídel (0,3 % ze všech — 15 obcí, 33 částí obcí)
- **Top kraje (podíl v kraji):** Liberecký (0,9 %, 7) · Karlovarský (0,8 %, 4) · Vysočina (0,7 %, 10)

- **Příklady:** Dolní Žďár, Pluhův Žďár, Veselý Žďár, Žďár, Žďár nad Metují, Žďár nad Orlicí

> **GeoGuessr tip:** Výrazně převládá v Čechách a na Vysočině (Plzeňský, Jihočeský, Středočeský kraj); na jižní a východní Moravě je velmi vzácný.

![Žďár / Žďárek](assets/maps/col-zdar.png)

### Paseka / Paseky

Osady založené na lesních mýtinách a pasekách (často při pasekářské/valašské kolonizaci).

- **Regex:** `(?:^|[\s-])pasek`
- **Nalezeno:** **21** sídel (0,1 % ze všech — 4 obcí, 17 částí obcí)
- **Top kraje (podíl v kraji):** Liberecký (0,5 %, 4) · Karlovarský (0,4 %, 2) · Vysočina (0,3 %, 5)

- **Příklady:** Horní Paseka, Paseka, Paseky, Paseky nad Jizerou, Dolení Paseky, Dolní Paseka

> **GeoGuessr tip:** Výrazná převaha na východě a v podhůří: Zlínský a Olomoucký kraj (Valašsko, Nízký Jeseník), Vysočina a okraje Krkonoš či Šumavy.

![Paseka / Paseky](assets/maps/col-paseka.png)

### Nová Ves

Jeden z nejčastějších názvů sídel v ČR (včetně počeštěných pohraničních Neudorf).

- **Regex:** `(?:^|[\s-])nov(?:á|é|ou)\s+v(?:es|si)`
- **Nalezeno:** **96** sídel (0,6 % ze všech — 34 obcí, 62 částí obcí)
- **Top kraje (podíl v kraji):** Vysočina (0,9 %, 13) · Jihočeský (0,8 %, 16) · Ústecký (0,7 %, 8)

- **Příklady:** Hradec-Nová Ves, Kuřimská Nová Ves, Moravská Nová Ves, Nová Ves, Nová Ves I, Nová Ves nad Lužnicí

> **GeoGuessr tip:** Rozprostřeno po celé republice včetně pohraničí — samotná Nová Ves region neurčí, klíčový je vždy přívlastek (např. pod Pleší, v Horách).

![Nová Ves](assets/maps/col-nova-ves.png)

### Týn / Týnec / Týniště

Staroslovanský výraz pro ohrazené, opevněné místo či dvorec.

- **Regex:** `(?:^|[\s-])týn`
- **Nalezeno:** **35** sídel (0,2 % ze všech — 13 obcí, 22 částí obcí)
- **Top kraje (podíl v kraji):** Plzeňský (0,5 %, 8) · Ústecký (0,5 %, 6) · Olomoucký (0,4 %, 3)

- **Příklady:** Horšovský Týn, Hrochův Týnec, Panenský Týnec, Týn nad Bečvou, Týn nad Vltavou, Týnec

> **GeoGuessr tip:** Výrazně český vzor! Soustředěný ve středních, západních (Plzeňsko), jižních a východních Čechách; na Moravě se vyskytuje jen ojediněle.

![Týn / Týnec / Týniště](assets/maps/col-tyn.png)

### Hradiště / Hradec

Místa raně středověkých hradišť a menších hradů.

- **Regex:** `(?:^|[\s-])hrad(?:išt|ec)`
- **Nalezeno:** **51** sídel (0,3 % ze všech — 22 obcí, 29 částí obcí)
- **Top kraje (podíl v kraji):** Plzeňský (0,8 %, 12) · Karlovarský (0,6 %, 3) · Jihočeský (0,6 %, 11)

- **Příklady:** Choustníkovo Hradiště, Dolní Hradiště, Doupovské Hradiště, Hradec, Hradec Králové, Hradec nad Moravicí

> **GeoGuessr tip:** Vyskytuje se v Čechách i na Moravě s vyšší hustotou na Plzeňsku, v jižních/středních a východních Čechách.

![Hradiště / Hradec](assets/maps/col-hradiste.png)


<a id="germanic-borderland"></a>
## Německé kořeny a pohraničí

Počeštěné německé hradní, horské a lesní přípony i typické lánové názvy soustředěné v historickém pohraničí (Sudety).

### Přípona -šperk / -berk / -perk

Počeštěné podoby německého '-berg' (hora/hrad), např. Šumperk, Vimperk, Rýžoviště/Rožmberk.

- **Regex:** `(?:šperk|berk|perk)(?:$|[\s-])`
- **Nalezeno:** **23** sídel (0,1 % ze všech — 14 obcí, 9 částí obcí)
- **Top kraje (podíl v kraji):** Moravskoslezský (0,5 %, 3) · Pardubický (0,4 %, 4) · Jihočeský (0,3 %, 6)

- **Příklady:** Brušperk, Kamberk, Kružberk, Kynšperk nad Ohří, Liberk, Rožmberk nad Vltavou

> **GeoGuessr tip:** Výrazný pohraniční a podhorský signál — Šumava (Jihočeský/Plzeňský kraj), severní Čechy (Ústecký/Liberecký) a Šumpersko (Olomoucký).

![Přípona -šperk / -berk / -perk](assets/maps/ger-sperk-berk.png)

### Přípona -štejn / -stein

Počeštěná podoba německého '-stein' (skalní hrad), např. Karlštejn, Pernštejn, Rabštejn.

- **Regex:** `(?:štejn|stein)(?:$|[\s-])`
- **Nalezeno:** **18** sídel (0,1 % ze všech — 9 obcí, 9 částí obcí)
- **Top kraje (podíl v kraji):** Liberecký (0,5 %, 4) · Jihomoravský (0,3 %, 3) · Pardubický (0,2 %, 2)

- **Příklady:** Boskovštejn, Frýdštejn, Holštejn, Hoštejn, Jenštejn, Karlštejn

> **GeoGuessr tip:** Tvoří shluky ve skalnatých a hradních oblastech: severní Čechy (Ústecký, Liberecký kraj), střední Čechy a okolí Vysočiny/Jeseníků.

![Přípona -štejn / -stein](assets/maps/ger-stejn.png)

### Přípona -vald / -wald

Počeštěná podoba německého '-wald' (les), např. Petřvald, Šenvald, Mírová/Zelený.

- **Regex:** `(?:vald|wald)(?:$|[\s-])`
- **Nalezeno:** **9** sídel (0,1 % ze všech — 6 obcí, 3 částí obcí)
- **Top kraje (podíl v kraji):** Moravskoslezský (0,8 %, 5) · Liberecký (0,1 %, 1) · Olomoucký (0,1 %, 1)

- **Příklady:** Kunvald, Petřvald, Rychvald, Tanvald, Šumvald, Krumvald

> **GeoGuessr tip:** Téměř výhradně severní a severovýchodní pohraničí: Liberecký, Ústecký, Královéhradecký, Olomoucký a Moravskoslezský kraj.

![Přípona -vald / -wald](assets/maps/ger-vald.png)

### Přípona -dorf / -torf / -tál / -thal

Dochované německé přípony '-dorf' (ves) a '-tal/-thal' (údolí), např. Varnsdorf, Bruntál.

- **Regex:** `(?:dorf|torf|tál|thal)(?:$|[\s-])`
- **Nalezeno:** **11** sídel (0,1 % ze všech — 6 obcí, 5 částí obcí)
- **Top kraje (podíl v kraji):** Jihomoravský (0,2 %, 2) · Zlínský (0,2 %, 1) · Moravskoslezský (0,2 %, 1)

- **Příklady:** Bruntál, Liptál, Nový Šaldorf-Sedlešovice, Rožmitál na Šumavě, Rožmitál pod Třemšínem, Varnsdorf

> **GeoGuessr tip:** Učebnicový znak pohraničí (Sudet)! Téměř 100% výskyt v severním, západním a slezském pohraničí (Ústecký, Liberecký, Karlovarský, Moravskoslezský kraj).

![Přípona -dorf / -torf / -tál / -thal](assets/maps/ger-dorf-tal.png)

### Předpona Horní / Dolní

Dvojice údolních vsí podél potoků, mimořádně časté v horských lánových oblastech.

- **Regex:** `(?:^|[\s-])(?:horní|dolní)\s+`
- **Nalezeno:** **521** sídel (3,4 % ze všech — 166 obcí, 355 částí obcí)
- **Top kraje (podíl v kraji):** Karlovarský (5,9 %, 31) · Liberecký (5,4 %, 42) · Moravskoslezský (5,3 %, 34)

- **Příklady:** Dolní Benešov, Dolní Bezděkov, Dolní Bečva, Dolní Beřkovice, Dolní Bojanovice, Dolní Bousov

> **GeoGuessr tip:** Výrazně hustší podél pohraničních pohoří (Liberecký, Královéhradecký, Olomoucký, Moravskoslezský, Karlovarský kraj, Šumava) než v plochých nížinách.

![Předpona Horní / Dolní](assets/maps/ger-horni-dolni.png)


<a id="prepositional-clauses"></a>
## Předložkové, říční a zemské vazby

Přímé geografické přívlastky určující řeku (nad Labem, nad Vltavou), pohoří (pod ...) nebo historickou zemi (v Čechách, na Moravě, ve Slezsku).

### Historické země: v Čechách vs. na Moravě vs. ve Slezsku

Zemské přívlastky rozlišující stejnojmenné obce napříč historickými zeměmi.

| Řada | Regex | Počet | Podíl | Top kraj (podíl v kraji) | Ukázky sídel |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **v Čechách** | `(?:^|\s)v\s+čechách(?:$|[\s-])` | 1 | 0,0 % | Liberecký (0,1 %) | Sloup v Čechách |
| **na Moravě** | `(?:^|\s)na\s+moravě(?:$|[\s-])` | 5 | 0,0 % | Pardubický (0,2 %) | Mladějov na Moravě, Nová Ves u Nového Města na Moravě, Nové Město na Moravě, Příbram na Moravě |
| **ve Slezsku** | `(?:^|\s)ve\s+slezsku(?:$|[\s-])` | 2 | 0,0 % | Moravskoslezský (0,3 %) | Háj ve Slezsku, Čermná ve Slezsku |

> **GeoGuessr tip:** Okamžité určení části republiky! 've Slezsku' míří přesně na Moravskoslezský kraj/Jesenicko, 'na Moravě' na Moravu a 'v Čechách' do Čech.

![Historické země: v Čechách vs. na Moravě vs. ve Slezsku](assets/maps/prep-historical-lands.png)

### Předložka 'nad ...' (říční vazby)

Sídla nesoucí v názvu řeku, na které leží (např. nad Labem, nad Vltavou, nad Nisou).

- **Regex:** `(?:^|\s)nad\s+`
- **Nalezeno:** **262** sídel (1,7 % ze všech — 195 obcí, 67 částí obcí)
- **Top kraje (podíl v kraji):** Královéhradecký (3,5 %, 38) · Olomoucký (3,1 %, 24) · Liberecký (3,0 %, 23)

- **Příklady:** Albrechtice nad Orlicí, Albrechtice nad Vltavou, Babice nad Svitavou, Bakov nad Jizerou, Benešov nad Ploučnicí, Benešov nad Černou

> **GeoGuessr tip:** Jakmile na ceduli vidíte 'nad [řekou]', znalost hlavních českých řek okamžitě zúží oblast na jediný koridor.

![Předložka 'nad ...' (říční vazby)](assets/maps/prep-nad-general.png)

### nad Labem

Obce ležící podél řeky Labe od Krkonoš přes Polabí až po Ústí nad Labem.

- **Regex:** `(?:^|\s)nad\s+labem(?:$|[\s-])`
- **Nalezeno:** **25** sídel (0,2 % ze všech — 19 obcí, 6 částí obcí)
- **Top kraje (podíl v kraji):** Ústecký (0,7 %, 8) · Královéhradecký (0,5 %, 5) · Pardubický (0,4 %, 4)

- **Příklady:** Brandýs nad Labem-Stará Boleslav, Bukovina nad Labem, Dvůr Králové nad Labem, Kladruby nad Labem, Kostelec nad Labem, Kostomlaty nad Labem

> **GeoGuessr tip:** Vykresluje přesný oblouk severní polovinou Čech: Královéhradecký → Pardubický → Středočeský → Ústecký kraj.

![nad Labem](assets/maps/prep-nad-labem.png)

### nad Vltavou

Sídla podél Vltavy od Šumavy přes jižní Čechy a Prahu až po soutok u Mělníka.

- **Regex:** `(?:^|\s)nad\s+vltavou(?:$|[\s-])`
- **Nalezeno:** **17** sídel (0,1 % ze všech — 15 obcí, 2 částí obcí)
- **Top kraje (podíl v kraji):** Jihočeský (0,5 %, 9) · Středočeský (0,3 %, 8)

- **Příklady:** Albrechtice nad Vltavou, Boršov nad Vltavou, Dolany nad Vltavou, Hluboká nad Vltavou, Kamýk nad Vltavou, Kostelec nad Vltavou

> **GeoGuessr tip:** Úzký severojižní koridor výhradně v Jihočeském a Středočeském kraji.

![nad Vltavou](assets/maps/prep-nad-vltavou.png)

### nad Ohří

Obce podél řeky Ohře v severozápadních Čechách.

- **Regex:** `(?:^|\s)nad\s+ohří(?:$|[\s-])`
- **Nalezeno:** **13** sídel (0,1 % ze všech — 9 obcí, 4 částí obcí)
- **Top kraje (podíl v kraji):** Ústecký (0,9 %, 10) · Karlovarský (0,6 %, 3)

- **Příklady:** Bohušovice nad Ohří, Brozany nad Ohří, Budyně nad Ohří, Dolánky nad Ohří, Klášterec nad Ohří, Kynšperk nad Ohří

> **GeoGuessr tip:** Přesná linie v severozápadních Čechách — výhradně Karlovarský a Ústecký kraj.

![nad Ohří](assets/maps/prep-nad-ohri.png)

### nad Sázavou

Obce podél řeky Sázavy spojující Vysočinu a jižní část Středočeského kraje.

- **Regex:** `(?:^|\s)nad\s+sázavou(?:$|[\s-])`
- **Nalezeno:** **20** sídel (0,1 % ze všech — 9 obcí, 11 částí obcí)
- **Top kraje (podíl v kraji):** Vysočina (1,0 %, 14) · Středočeský (0,2 %, 6)

- **Příklady:** Hamry nad Sázavou, Ledeč nad Sázavou, Lipnice nad Sázavou, Poříčí nad Sázavou, Rataje nad Sázavou, Světlá nad Sázavou

> **GeoGuessr tip:** Úzký pás mezi Vysočinou (Žďár, Světlá) a Středočeským krajem (Týnec, Zruč).

![nad Sázavou](assets/maps/prep-nad-sazavou.png)

### Předložka 'pod ...' (podhůří a vrcholy)

Sídla odkazující na blízký vrchol, pohoří nebo hrad (např. pod Radhoštěm, pod Sněžkou, pod Řípem).

- **Regex:** `(?:^|\s)pod\s+`
- **Nalezeno:** **70** sídel (0,5 % ze všech — 48 obcí, 22 částí obcí)
- **Top kraje (podíl v kraji):** Liberecký (1,8 %, 14) · Zlínský (1,3 %, 6) · Moravskoslezský (1,1 %, 7)

- **Příklady:** Bezděkov pod Třemšínem, Blatnice pod Svatým Antonínkem, Bystřice pod Hostýnem, Bystřice pod Lopeníkem, Bělá pod Bezdězem, Bělá pod Pradědem

> **GeoGuessr tip:** Kopíruje pohoří a výrazné vrcholy: Beskydy, Krkonoše, Ještěd, Šumavu, Brdy i České středohoří.

![Předložka 'pod ...' (podhůří a vrcholy)](assets/maps/prep-pod-general.png)


<a id="nature-landscape"></a>
## Příroda, terén a vegetace

Místní jména odvozená od dřevin, půdy, mokřadů a brodů, která odrážejí nadmořskou výšku a ráz krajiny.

### Březí / Březová / Březina

Místní jména odvozená od bříz a březových porostů.

- **Regex:** `(?:^|[\s-])břez`
- **Nalezeno:** **93** sídel (0,6 % ze všech — 39 obcí, 54 částí obcí)
- **Top kraje (podíl v kraji):** Zlínský (1,1 %, 5) · Ústecký (0,9 %, 11) · Pardubický (0,9 %, 9)

- **Příklady:** Březejc, Březina, Březinky, Březiny, Březnice, Březno

> **GeoGuessr tip:** Časté v pahorkatinách a vrchovinách (Vysočina, střední/jižní Čechy, Morava, Karlovarsko).

![Březí / Březová / Březina](assets/maps/nat-brezi.png)

### Doubrava / Dubí / Dub

Místní jména odvozená od dubů a dubových hájů (doubrav).

- **Regex:** `(?:^|[\s-])(?:doubrav|dub(?:$|[\s-]|í|ec|ň|n|ov|y|á|sk))`
- **Nalezeno:** **85** sídel (0,6 % ze všech — 24 obcí, 61 částí obcí)
- **Top kraje (podíl v kraji):** Liberecký (1,8 %, 14) · Jihočeský (0,7 %, 14) · Středočeský (0,6 %, 18)

- **Příklady:** Dolní Dubňany, Doubrava, Doubravice, Doubravice nad Svitavou, Doubravička, Doubravník

> **GeoGuessr tip:** Duby vyhledávají teplejší nížiny a pahorkatiny: časté ve středních, východních a jižních Čechách, na Ústecku a Moravě.

![Doubrava / Dubí / Dub](assets/maps/nat-doubrava.png)

### Lípa / Lipová / Lipnice

Místní jména odvozená od českého národního stromu — lípy.

- **Regex:** `(?:^|[\s-])(?:líp|lipov|lipnic|lipn)`
- **Nalezeno:** **53** sídel (0,3 % ze všech — 22 obcí, 31 částí obcí)
- **Top kraje (podíl v kraji):** Olomoucký (1,5 %, 12) · Karlovarský (0,8 %, 4) · Liberecký (0,6 %, 5)

- **Příklady:** Krásná Lípa, Lipnice nad Sázavou, Lipno, Lipno nad Vltavou, Lipník, Lipník nad Bečvou

> **GeoGuessr tip:** Rozšířené po celé ČR s výraznějšími shluky na Vysočině, ve východních/jižních Čechách a na severní Moravě.

![Lípa / Lipová / Lipnice](assets/maps/nat-lipa.png)

### Buk / Buková / Bukovina

Místní jména odvozená od bukových lesů (typických pro střední polohy).

- **Regex:** `(?:^|[\s-])buk(?:ov|y|á|e)?(?:$|[\s-])|(?:^|[\s-])bukov`
- **Nalezeno:** **72** sídel (0,5 % ze všech — 31 obcí, 41 částí obcí)
- **Top kraje (podíl v kraji):** Královéhradecký (1,0 %, 11) · Olomoucký (0,9 %, 7) · Liberecký (0,8 %, 6)

- **Příklady:** Buk, Bukov, Bukovany, Bukovec, Bukovice, Bukovina

> **GeoGuessr tip:** Převažuje ve vrchovinách a podhůří (Jihočeský, Plzeňský kraj, Vysočina, východní Čechy, Olomoucko) oproti suchým nížinám.

![Buk / Buková / Bukovina](assets/maps/nat-bukova.png)

### Brod / Brodský

Historická sídla u říčních brodů, včetně několika známých okresních a regionálních měst.

- **Regex:** `(?:^|[\s-])brod`
- **Nalezeno:** **24** sídel (0,2 % ze všech — 13 obcí, 11 částí obcí)
- **Top kraje (podíl v kraji):** Olomoucký (0,5 %, 4) · Plzeňský (0,3 %, 4) · Ústecký (0,3 %, 3)

- **Příklady:** Brod nad Dyjí, Brod nad Tichou, Brodce, Brodec, Brodek u Konice, Brodek u Prostějova

> **GeoGuessr tip:** Snadno zapamatovatelná síť měst: Havlíčkův Brod (VYS), Uherský Brod (ZLK), Český Brod (STC), Železný Brod (LBK), Vyšší Brod (JHC).

![Brod / Brodský](assets/maps/nat-brod.png)

### Slatina / Slatiny

Sídla u mokřadů, rašelinišť a slatin.

- **Regex:** `(?:^|[\s-])slatin`
- **Nalezeno:** **21** sídel (0,1 % ze všech — 14 obcí, 7 částí obcí)
- **Top kraje (podíl v kraji):** Královéhradecký (0,4 %, 4) · Jihomoravský (0,3 %, 3) · Plzeňský (0,3 %, 4)

- **Příklady:** Horní Slatina, Slatina, Slatina nad Zdobnicí, Slatina nad Úpou, Slatinice, Slatinky

> **GeoGuessr tip:** Výrazné shluky ve východních Čechách (Královéhradecký, Pardubický kraj), na Plzeňsku, v jižních Čechách a na Moravě.

![Slatina / Slatiny](assets/maps/nat-slatina.png)


---

<a id="lokalni-spusteni"></a>
## Lokální spuštění

Veškerá zdrojová data se stahují automaticky přímo z oficiálních serverů ČÚZK RÚIAN.

```bash
# 1. Instalace Python závislostí (vyžaduje uv)
uv sync

# 2. Spuštění kompletního pipeline (fetch -> parse -> match -> render -> docs -> export-web)
uv run cz-toponymy all

# 3. Lokální spuštění interaktivní webové aplikace
npm --prefix web install
npm --prefix web run dev
```

Ve Windows PowerShellu (pokud je zakázáno spouštění `npm.ps1`) použijte `npm.cmd --prefix web ...`.

---

<a id="zdroj-dat-a-licence"></a>
## Zdroj dat a licence

- **Kód:** Licence [MIT](LICENSE).
- **Geografická data:** Zpracováno z oficiálních otevřených dat **Českého úřadu zeměměřického a katastrálního (ČÚZK)** — **RÚIAN** (*Registr územní identifikace, adres a nemovitostí*, `ST_UKSG`, stav `2026-11`), souřadnice převedeny ze S-JTSK (`EPSG:5514`) do WGS84 (`EPSG:4326`), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).