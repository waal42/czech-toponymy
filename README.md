<div align="center">

# Czech Toponymy for GeoGuessr

**🇬🇧 English** &nbsp;|&nbsp; [🇨🇿 Čeština](README.cs.md) &nbsp;|&nbsp; [🗺️ Interactive Map](https://waal42.github.io/czech-toponymy/)

*Automated Czech placename analysis, Dark Slate regionguessing maps, and an interactive regex explorer — built strictly from official ČÚZK RÚIAN open data.*

</div>

---

Inspired by [MX-Futhark/geoguessr-docs](https://github.com/MX-Futhark/geoguessr-docs/tree/master/general-french-toponymy), this repository maps **33 curated Czech toponymic patterns** across **15,282 official settlements** (**6,258** municipalities + **9,024** distinct parts of municipalities) using the official **ČÚZK RÚIAN** (`ST_UKSG`, snapshot `2026-11`, CC-BY 4.0) dataset.

> **Why regional share (`%` in region)?**
> Central Bohemia has far more villages than Karlovy Vary. Ranking regions by the **percentage of settlements in that region** matching a pattern eliminates population-density bias and gives a much sharper GeoGuessr regionguessing signal.
>
> **Why Czech labels inside the maps?**
> On Czech road signs you always read Czech settlement and region names — keeping the in-map labels in Czech makes the visual reference directly match what you see in-game.

### Interactive Explorer (GitHub Pages)
👉 **[Open Interactive Czech Toponymy Explorer](https://waal42.github.io/czech-toponymy/)**

The [`web/`](web/) folder contains a zero-backend interactive web app (Vite + TypeScript + D3-geo/Canvas) with:
- Instant **EN / CZ** language toggle and **Dark / Light** theme
- **Live Regex Sandbox** (with optional Czech diacritics-insensitive mode) over all 15,282 settlements
- Scope filter (**All settlements** / **Municipalities only** / **Parts only**) & shareable URLs

---

## Table of Contents
- [Settlement Suffixes](#settlement-suffixes) (8)
- [Medieval Colonization & Historical Names](#medieval-colonization) (7)
- [Germanic Roots & Borderland (Sudetenland)](#germanic-borderland) (5)
- [Prepositional, River & Land Clauses](#prepositional-clauses) (7)
- [Nature, Terrain & Vegetation](#nature-landscape) (6)
- [Reproducing Locally](#reproducing-locally)
- [Data Source & License](#data-source--license)

---

<a id="settlement-suffixes"></a>
## Settlement Suffixes

Classic Slavic patronymic, possessive, and collective endings that reveal early medieval settlement zones and historical Bohemia–Moravia–Silesia divides.

### Comparison: -ice vs. -ov vs. -any

Side-by-side distribution of Czechia's three flagship Slavic settlement suffixes.

| Series | Regex | Matches | Share | Top Region (% in region) | Sample Places |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **-ice** | `ice(?:$|[\s-])` | 4,014 | 26.3% | South Moravia (39.5%) | Albrechtice, Albrechtice nad Orlicí, Albrechtice nad Vltavou, Albrechtice v Jizerských horách |
| **-ov** | `ov(?:$|[\s-])` | 2,192 | 14.3% | Vysočina (21.0%) | Adamov, Alojzov, Archlebov, Bakov nad Jizerou |
| **-any** | `any(?:$|[\s-])` | 393 | 2.6% | Prague (5.3%) | Bařice-Velké Těšany, Blšany, Blšany u Loun, Borkovany |

> **GeoGuessr tip:** All three thin out sharply in former German-speaking borderlands. -any hugs the fertile Elbe/Ohře/Vltava lowlands and Central Moravia, while -ice and -ov dominate the interior.

![Comparison: -ice vs. -ov vs. -any](assets/maps/compare-ice-ov-any.png)

### Suffix -ice

Patronymic Slavic suffix ('people of [founder]') — one of the most frequent Czech endings.

- **Regex:** `ice(?:$|[\s-])`
- **Matches:** **4,014** (26.3% of all settlements — 1,914 municipalities, 2,100 parts)
- **Top regions (by regional share):** South Moravia (39.5%, 365) · Zlín (33.1%, 148) · Moravian-Silesian (31.4%, 201)

- **Examples:** Albrechtice, Albrechtice nad Orlicí, Albrechtice nad Vltavou, Albrechtice v Jizerských horách, Arneštovice, Arnoltice

> **GeoGuessr tip:** Very dense in South/Central Bohemia, Vysočina, and Moravia; noticeably sparse in Karlovy Vary, northern Liberec, and high border mountains.

![Suffix -ice](assets/maps/suffix-ice.png)

### Suffix -ovice

Extended patronymic suffix with a strong Moravian and Silesian cluster.

- **Regex:** `ovice(?:$|[\s-])`
- **Matches:** **1,510** (9.9% of all settlements — 706 municipalities, 804 parts)
- **Top regions (by regional share):** Moravian-Silesian (18.2%, 117) · South Moravia (16.3%, 151) · Zlín (14.3%, 64)

- **Examples:** Arneštovice, Barchovice, Bartošovice, Bartošovice v Orlických horách, Batňovice, Bačkovice

> **GeoGuessr tip:** Higher concentration in Moravia (Zlín, South Moravia, Olomouc) and Moravian-Silesian than plain -ice, plus a secondary belt in Central/South Bohemia.

![Suffix -ovice](assets/maps/suffix-ovice.png)

### Suffix -ov

Possessive masculine suffix ('estate/court of [founder]').

- **Regex:** `ov(?:$|[\s-])`
- **Matches:** **2,192** (14.3% of all settlements — 839 municipalities, 1,353 parts)
- **Top regions (by regional share):** Vysočina (21.0%, 297) · Olomouc (19.4%, 152) · Karlovy Vary (18.7%, 99)

- **Examples:** Adamov, Alojzov, Archlebov, Bakov nad Jizerou, Barchov, Bartoušov

> **GeoGuessr tip:** Strongest in Vysočina, Pardubice, East/South Bohemia, and South Moravia; relatively weaker in Karlovy Vary and north-west Sudetenland.

![Suffix -ov](assets/maps/suffix-ov.png)

### Suffix -any

Inhabitant-group suffix ('people living by [feature]'), tied to the oldest fertile lowlands.

- **Regex:** `any(?:$|[\s-])`
- **Matches:** **393** (2.6% of all settlements — 212 municipalities, 181 parts)
- **Top regions (by regional share):** Prague (5.3%, 6) · Ústí nad Labem (5.2%, 61) · South Moravia (4.8%, 44)

- **Examples:** Bařice-Velké Těšany, Blšany, Blšany u Loun, Borkovany, Borovany, Božičany

> **GeoGuessr tip:** Classic GeoGuessr lowland clue! Heavily concentrated in Ústí/Central Bohemia (Ohře & Elbe basins), Plzeň basin, and fertile South/Central Moravia — almost absent in Vysočina and mountains.

![Suffix -any](assets/maps/suffix-any.png)

### Suffix -ín

Possessive suffix ('belonging to [founder]'), dense across Bohemia and Moravia.

- **Regex:** `ín(?:$|[\s-])`
- **Matches:** **672** (4.4% of all settlements — 263 municipalities, 409 parts)
- **Top regions (by regional share):** Ústí nad Labem (6.9%, 80) · Olomouc (6.8%, 53) · Vysočina (6.1%, 86)

- **Examples:** Banín, Bačetín, Bdín, Bechlín, Bohdalín, Bohdašín

> **GeoGuessr tip:** Strong presence in Central/South Bohemia, Vysočina, and Moravia (Zlín, South Moravia); much rarer in the north-west borderlands.

![Suffix -ín](assets/maps/suffix-in.png)

### Suffix -ky

Plural diminutive or collective feminine ending (e.g., Benátky, Roztoky, Paseky).

- **Regex:** `ky(?:$|[\s-])`
- **Matches:** **584** (3.8% of all settlements — 213 municipalities, 371 parts)
- **Top regions (by regional share):** South Moravia (6.3%, 58) · Zlín (5.2%, 23) · Olomouc (5.1%, 40)

- **Examples:** Albrechtičky, Bačalky, Benátky, Benátky nad Jizerou, Bezděčí u Trnávky, Biskoupky

> **GeoGuessr tip:** Broadly distributed with notable peaks in Central/East Bohemia and Moravia; useful when paired with root words like Paseky (east) or Horky.

![Suffix -ky](assets/maps/suffix-ky.png)

### Suffix -sko

Neuter adjectival suffix (e.g., Blansko, Lipsko, Daňkovsko).

- **Regex:** `sko(?:$|[\s-])`
- **Matches:** **107** (0.7% of all settlements — 39 municipalities, 68 parts)
- **Top regions (by regional share):** Zlín (1.8%, 8) · Liberec (1.7%, 13) · Olomouc (1.3%, 10)

- **Examples:** Blansko, Budětsko, Bílsko, Bílsko u Hořic, Březsko, Chotilsko

> **GeoGuessr tip:** Rare enough to stand out — clusters notably in East Bohemia (Pardubice, Hradec Králové), Central Bohemia, and Moravia.

![Suffix -sko](assets/maps/suffix-sko.png)


<a id="medieval-colonization"></a>
## Medieval Colonization & Historical Names

High-medieval settlement waves (12th–14th century) such as tax-exempt Lhoty, demarcated Újezdy, and slash-and-burn Žďáry.

### Lhota / Lhotka / Lhoty

Villages founded with a temporary medieval tax grace period ('lhůta'), over 300 across Czechia.

- **Regex:** `(?:^|[\s-])lh[oů]t`
- **Matches:** **315** (2.1% of all settlements — 84 municipalities, 231 parts)
- **Top regions (by regional share):** Zlín (4.5%, 20) · South Bohemia (2.8%, 56) · Hradec Králové (2.7%, 30)

- **Examples:** Balkova Lhota, Bradlecká Lhota, Bílá Lhota, Chodská Lhota, Dlouhá Lhota, Dolní Lhota

> **GeoGuessr tip:** Iconic Czech colonization map! Forms a massive arc across Central/South/East Bohemia, Vysočina, and Central/East Moravia, while completely avoiding the old Sudetenland border ring.

![Lhota / Lhotka / Lhoty](assets/maps/col-lhota.png)

### Újezd / Újezdec

Early medieval land grants whose borders were marked by riding around them on horseback.

- **Regex:** `(?:^|[\s-])újezd`
- **Matches:** **113** (0.7% of all settlements — 51 municipalities, 62 parts)
- **Top regions (by regional share):** Plzeň (1.8%, 28) · Prague (1.8%, 2) · Zlín (1.1%, 5)

- **Examples:** Bílý Újezd, Chodský Újezd, Dlouhý Újezd, Dolní Újezd, Drahoňův Újezd, Horní Újezd

> **GeoGuessr tip:** Strongly tied to older interior settlement corridors: Central/West/South Bohemia, Pardubice, and South/Central Moravia — almost absent in northern mountains.

![Újezd / Újezdec](assets/maps/col-ujezd.png)

### Žďár / Žďárek

Settlements created by slash-and-burn forest clearing ('žďáření').

- **Regex:** `(?:^|[\s-])žďár`
- **Matches:** **48** (0.3% of all settlements — 15 municipalities, 33 parts)
- **Top regions (by regional share):** Liberec (0.9%, 7) · Karlovy Vary (0.8%, 4) · Vysočina (0.7%, 10)

- **Examples:** Dolní Žďár, Pluhův Žďár, Veselý Žďár, Žďár, Žďár nad Metují, Žďár nad Orlicí

> **GeoGuessr tip:** Heavily favors Bohemia and the Bohemian-Moravian Highlands (Vysočina, Plzeň, South/Central/East Bohemia) — very rare in southern and eastern Moravia.

![Žďár / Žďárek](assets/maps/col-zdar.png)

### Paseka / Paseky

Forest clearing settlements ('paseka'), especially linked to later Wallachian and mountain colonization.

- **Regex:** `(?:^|[\s-])pasek`
- **Matches:** **21** (0.1% of all settlements — 4 municipalities, 17 parts)
- **Top regions (by regional share):** Liberec (0.5%, 4) · Karlovy Vary (0.4%, 2) · Vysočina (0.3%, 5)

- **Examples:** Horní Paseka, Paseka, Paseky, Paseky nad Jizerou, Dolení Paseky, Dolní Paseka

> **GeoGuessr tip:** Strong eastern & upland bias: look first in Zlín (Wallachia), Olomouc, Vysočina, and mountain foothills (Krkonoše/Šumava).

![Paseka / Paseky](assets/maps/col-paseka.png)

### Nová Ves

Literally 'New Village' — one of the most repeated settlement names in Czechia.

- **Regex:** `(?:^|[\s-])nov(?:á|é|ou)\s+v(?:es|si)`
- **Matches:** **96** (0.6% of all settlements — 34 municipalities, 62 parts)
- **Top regions (by regional share):** Vysočina (0.9%, 13) · South Bohemia (0.8%, 16) · Ústí nad Labem (0.7%, 8)

- **Examples:** Hradec-Nová Ves, Kuřimská Nová Ves, Moravská Nová Ves, Nová Ves, Nová Ves I, Nová Ves nad Lužnicí

> **GeoGuessr tip:** Spread nationwide, including borderlands (often translating German Neudorf), so Nová Ves alone is not region-specific — always look for its qualifier (e.g., pod Pleší, v Horách).

![Nová Ves](assets/maps/col-nova-ves.png)

### Týn / Týnec / Týniště

Old Slavic term for a fenced or fortified enclosure/trading post.

- **Regex:** `(?:^|[\s-])týn`
- **Matches:** **35** (0.2% of all settlements — 13 municipalities, 22 parts)
- **Top regions (by regional share):** Plzeň (0.5%, 8) · Ústí nad Labem (0.5%, 6) · Olomouc (0.4%, 3)

- **Examples:** Horšovský Týn, Hrochův Týnec, Panenský Týnec, Týn nad Bečvou, Týn nad Vltavou, Týnec

> **GeoGuessr tip:** Strongly Bohemian! Concentrated in Central, West (Plzeň), South, and East Bohemia; almost absent in Moravia except a handful along the southern edge.

![Týn / Týnec / Týniště](assets/maps/col-tyn.png)

### Hradiště / Hradec

Sites of early Slavic hillforts ('hradiště') or small castles ('hradec').

- **Regex:** `(?:^|[\s-])hrad(?:išt|ec)`
- **Matches:** **51** (0.3% of all settlements — 22 municipalities, 29 parts)
- **Top regions (by regional share):** Plzeň (0.8%, 12) · Karlovy Vary (0.6%, 3) · South Bohemia (0.6%, 11)

- **Examples:** Choustníkovo Hradiště, Dolní Hradiště, Doupovské Hradiště, Hradec, Hradec Králové, Hradec nad Moravicí

> **GeoGuessr tip:** Found across both Bohemia and Moravia with notable density in Plzeň, South/Central Bohemia, and East Bohemia.

![Hradiště / Hradec](assets/maps/col-hradiste.png)


<a id="germanic-borderland"></a>
## Germanic Roots & Borderland (Sudetenland)

Adapted German castle/mountain/forest suffixes and characteristic mountain-valley naming patterns concentrated along Czechia's historic borderlands.

### Suffix -šperk / -berk / -perk

Czechized forms of German '-berg' (mountain/hill/castle), e.g., Šumperk, Kašperk, Vimperk.

- **Regex:** `(?:šperk|berk|perk)(?:$|[\s-])`
- **Matches:** **23** (0.1% of all settlements — 14 municipalities, 9 parts)
- **Top regions (by regional share):** Moravian-Silesian (0.5%, 3) · Pardubice (0.4%, 4) · South Bohemia (0.3%, 6)

- **Examples:** Brušperk, Kamberk, Kružberk, Kynšperk nad Ohří, Liberk, Rožmberk nad Vltavou

> **GeoGuessr tip:** Strong borderland & upland signal — especially Šumava (South Bohemia/Plzeň), North Bohemia (Ústí/Liberec), and Jeseníky/Šumperk (Olomouc).

![Suffix -šperk / -berk / -perk](assets/maps/ger-sperk-berk.png)

### Suffix -štejn / -stein

Czechized form of German '-stein' (stone/rock castle), e.g., Karlštejn, Pernštejn, Valdštejn.

- **Regex:** `(?:štejn|stein)(?:$|[\s-])`
- **Matches:** **18** (0.1% of all settlements — 9 municipalities, 9 parts)
- **Top regions (by regional share):** Liberec (0.5%, 4) · South Moravia (0.3%, 3) · Pardubice (0.2%, 2)

- **Examples:** Boskovštejn, Frýdštejn, Holštejn, Hoštejn, Jenštejn, Karlštejn

> **GeoGuessr tip:** Clusters in rocky castle regions: North Bohemia (Ústí, Liberec), Central Bohemia, and the Moravian-Bohemian uplands.

![Suffix -štejn / -stein](assets/maps/ger-stejn.png)

### Suffix -vald / -wald

Czechized form of German '-wald' (forest), e.g., Harrachov/Šenvald/Grunwald/Petřvald.

- **Regex:** `(?:vald|wald)(?:$|[\s-])`
- **Matches:** **9** (0.1% of all settlements — 6 municipalities, 3 parts)
- **Top regions (by regional share):** Moravian-Silesian (0.8%, 5) · Liberec (0.1%, 1) · Olomouc (0.1%, 1)

- **Examples:** Kunvald, Petřvald, Rychvald, Tanvald, Šumvald, Krumvald

> **GeoGuessr tip:** Almost exclusively northern and eastern borderlands: Liberec, Ústí, Královéhradecký, Olomouc, and Moravian-Silesian.

![Suffix -vald / -wald](assets/maps/ger-vald.png)

### Suffix -dorf / -torf / -tál / -thal

Direct survivors of German '-dorf' (village) and '-tal/-thal' (valley), e.g., Varnsdorf, Bruntál.

- **Regex:** `(?:dorf|torf|tál|thal)(?:$|[\s-])`
- **Matches:** **11** (0.1% of all settlements — 6 municipalities, 5 parts)
- **Top regions (by regional share):** South Moravia (0.2%, 2) · Zlín (0.2%, 1) · Moravian-Silesian (0.2%, 1)

- **Examples:** Bruntál, Liptál, Nový Šaldorf-Sedlešovice, Rožmitál na Šumavě, Rožmitál pod Třemšínem, Varnsdorf

> **GeoGuessr tip:** Textbook Sudetenland marker! Almost 100% restricted to the northern, western, and Silesian border belt (Ústí, Liberec, Karlovy Vary, Moravian-Silesian).

![Suffix -dorf / -torf / -tál / -thal](assets/maps/ger-dorf-tal.png)

### Prefix Horní / Dolní (Upper / Lower)

Paired valley villages (Upper/Lower), extremely common in linear mountain valleys.

- **Regex:** `(?:^|[\s-])(?:horní|dolní)\s+`
- **Matches:** **521** (3.4% of all settlements — 166 municipalities, 355 parts)
- **Top regions (by regional share):** Karlovy Vary (5.9%, 31) · Liberec (5.4%, 42) · Moravian-Silesian (5.3%, 34)

- **Examples:** Dolní Benešov, Dolní Bezděkov, Dolní Bečva, Dolní Beřkovice, Dolní Bojanovice, Dolní Bousov

> **GeoGuessr tip:** Noticeably denser along mountain rims (Liberec, Královéhradecký, Olomouc, Moravian-Silesian, Karlovy Vary, Šumava) than in flat central lowlands.

![Prefix Horní / Dolní (Upper / Lower)](assets/maps/ger-horni-dolni.png)


<a id="prepositional-clauses"></a>
## Prepositional, River & Land Clauses

Explicit geographic qualifiers naming rivers (nad Labem, nad Vltavou), mountain ranges (pod ...), or historic lands (v Čechách, na Moravě, ve Slezsku).

### Historical Lands: v Čechách vs. na Moravě vs. ve Slezsku

Explicit land qualifiers added to disambiguate identical town names across historic lands.

| Series | Regex | Matches | Share | Top Region (% in region) | Sample Places |
| :--- | :--- | ---: | ---: | :--- | :--- |
| **v Čechách (Bohemia)** | `(?:^|\s)v\s+čechách(?:$|[\s-])` | 1 | 0.0% | Liberec (0.1%) | Sloup v Čechách |
| **na Moravě (Moravia)** | `(?:^|\s)na\s+moravě(?:$|[\s-])` | 5 | 0.0% | Pardubice (0.2%) | Mladějov na Moravě, Nová Ves u Nového Města na Moravě, Nové Město na Moravě, Příbram na Moravě |
| **ve Slezsku (Silesia)** | `(?:^|\s)ve\s+slezsku(?:$|[\s-])` | 2 | 0.0% | Moravian-Silesian (0.3%) | Háj ve Slezsku, Čermná ve Slezsku |

> **GeoGuessr tip:** Instant free regionguess! 've Slezsku' pins you tightly to Moravian-Silesian/Jeseníky, 'na Moravě' to Moravia (especially Vysočina/South Moravia), and 'v Čechách' to Bohemia.

![Historical Lands: v Čechách vs. na Moravě vs. ve Slezsku](assets/maps/prep-historical-lands.png)

### Preposition 'nad ...' (on/above a river)

Settlements explicitly naming the river they sit on (e.g., nad Labem, nad Vltavou, nad Nisou).

- **Regex:** `(?:^|\s)nad\s+`
- **Matches:** **262** (1.7% of all settlements — 195 municipalities, 67 parts)
- **Top regions (by regional share):** Hradec Králové (3.5%, 38) · Olomouc (3.1%, 24) · Liberec (3.0%, 23)

- **Examples:** Albrechtice nad Orlicí, Albrechtice nad Vltavou, Babice nad Svitavou, Bakov nad Jizerou, Benešov nad Ploučnicí, Benešov nad Černou

> **GeoGuessr tip:** Whenever you see 'nad [River]' on a Czech sign, knowing the top 10 Czech rivers gives an instant pinpoint corridor across the map!

![Preposition 'nad ...' (on/above a river)](assets/maps/prep-nad-general.png)

### nad Labem (on the Elbe)

Towns along the Elbe river from Krkonoše through Hradec Králové and Central Bohemia to Ústí.

- **Regex:** `(?:^|\s)nad\s+labem(?:$|[\s-])`
- **Matches:** **25** (0.2% of all settlements — 19 municipalities, 6 parts)
- **Top regions (by regional share):** Ústí nad Labem (0.7%, 8) · Hradec Králové (0.5%, 5) · Pardubice (0.4%, 4)

- **Examples:** Brandýs nad Labem-Stará Boleslav, Bukovina nad Labem, Dvůr Králové nad Labem, Kladruby nad Labem, Kostelec nad Labem, Kostomlaty nad Labem

> **GeoGuessr tip:** Traces a crisp northern Bohemian arc: Královéhradecký → Pardubický → Středočeský → Ústecký kraj.

![nad Labem (on the Elbe)](assets/maps/prep-nad-labem.png)

### nad Vltavou (on the Vltava)

Towns along the Vltava river running south-to-north from Šumava through Prague to Mělník.

- **Regex:** `(?:^|\s)nad\s+vltavou(?:$|[\s-])`
- **Matches:** **17** (0.1% of all settlements — 15 municipalities, 2 parts)
- **Top regions (by regional share):** South Bohemia (0.5%, 9) · Central Bohemia (0.3%, 8)

- **Examples:** Albrechtice nad Vltavou, Boršov nad Vltavou, Dolany nad Vltavou, Hluboká nad Vltavou, Kamýk nad Vltavou, Kostelec nad Vltavou

> **GeoGuessr tip:** Strict north-south corridor through South Bohemia (Jihočeský) and Central Bohemia (Středočeský).

![nad Vltavou (on the Vltava)](assets/maps/prep-nad-vltavou.png)

### nad Ohří (on the Ohře)

Towns along the Ohře river in northwestern Bohemia.

- **Regex:** `(?:^|\s)nad\s+ohří(?:$|[\s-])`
- **Matches:** **13** (0.1% of all settlements — 9 municipalities, 4 parts)
- **Top regions (by regional share):** Ústí nad Labem (0.9%, 10) · Karlovy Vary (0.6%, 3)

- **Examples:** Bohušovice nad Ohří, Brozany nad Ohří, Budyně nad Ohří, Dolánky nad Ohří, Klášterec nad Ohří, Kynšperk nad Ohří

> **GeoGuessr tip:** Laser-focused northwestern Bohemia line running strictly through Karlovy Vary and Ústí nad Labem regions.

![nad Ohří (on the Ohře)](assets/maps/prep-nad-ohri.png)

### nad Sázavou (on the Sázava)

Towns along the Sázava river between Vysočina and southern Central Bohemia.

- **Regex:** `(?:^|\s)nad\s+sázavou(?:$|[\s-])`
- **Matches:** **20** (0.1% of all settlements — 9 municipalities, 11 parts)
- **Top regions (by regional share):** Vysočina (1.0%, 14) · Central Bohemia (0.2%, 6)

- **Examples:** Hamry nad Sázavou, Ledeč nad Sázavou, Lipnice nad Sázavou, Poříčí nad Sázavou, Rataje nad Sázavou, Světlá nad Sázavou

> **GeoGuessr tip:** Tight east-west corridor linking Vysočina (Žďár, Světlá) with Středočeský kraj (Týnec, Kamenný Přívoz).

![nad Sázavou (on the Sázava)](assets/maps/prep-nad-sazavou.png)

### Preposition 'pod ...' (below a hill/mountain)

Settlements referencing a nearby mountain, peak, castle, or ridge (e.g., pod Radhoštěm, pod Sněžkou).

- **Regex:** `(?:^|\s)pod\s+`
- **Matches:** **70** (0.5% of all settlements — 48 municipalities, 22 parts)
- **Top regions (by regional share):** Liberec (1.8%, 14) · Zlín (1.3%, 6) · Moravian-Silesian (1.1%, 7)

- **Examples:** Bezděkov pod Třemšínem, Blatnice pod Svatým Antonínkem, Bystřice pod Hostýnem, Bystřice pod Lopeníkem, Bělá pod Bezdězem, Bělá pod Pradědem

> **GeoGuessr tip:** Naturally hugs uplands and iconic peaks: Beskydy (MSK/ZLK), Krkonoše & Ještěd (LBK/HKK), Šumava, Brdy, and Bohemian Central Highlands.

![Preposition 'pod ...' (below a hill/mountain)](assets/maps/prep-pod-general.png)


<a id="nature-landscape"></a>
## Nature, Terrain & Vegetation

Toponyms derived from native tree species, soil, marshes, and river fords that correlate with elevation and climate.

### Březí / Březová / Březina (Birch)

Names derived from birch trees ('bříza').

- **Regex:** `(?:^|[\s-])břez`
- **Matches:** **93** (0.6% of all settlements — 39 municipalities, 54 parts)
- **Top regions (by regional share):** Zlín (1.1%, 5) · Ústí nad Labem (0.9%, 11) · Pardubice (0.9%, 9)

- **Examples:** Březejc, Březina, Březinky, Březiny, Březnice, Březno

> **GeoGuessr tip:** Widespread in hilly/upland zones (Vysočina, Central/South Bohemia, Moravia, Karlovy Vary); useful secondary clue for wooded countryside.

![Březí / Březová / Březina (Birch)](assets/maps/nat-brezi.png)

### Doubrava / Dubí / Dub (Oak)

Names derived from oak trees ('dub') and oak groves ('doubrava').

- **Regex:** `(?:^|[\s-])(?:doubrav|dub(?:$|[\s-]|í|ec|ň|n|ov|y|á|sk))`
- **Matches:** **85** (0.6% of all settlements — 24 municipalities, 61 parts)
- **Top regions (by regional share):** Liberec (1.8%, 14) · South Bohemia (0.7%, 14) · Central Bohemia (0.6%, 18)

- **Examples:** Dolní Dubňany, Doubrava, Doubravice, Doubravice nad Svitavou, Doubravička, Doubravník

> **GeoGuessr tip:** Oaks thrive in warmer lowlands and foothills: strong presence in Central/East/South Bohemia, Ústí, and Moravia, scarcer in cold border peaks.

![Doubrava / Dubí / Dub (Oak)](assets/maps/nat-doubrava.png)

### Lípa / Lipová / Lipnice (Linden)

Names derived from the Czech national tree, the linden ('lípa').

- **Regex:** `(?:^|[\s-])(?:líp|lipov|lipnic|lipn)`
- **Matches:** **53** (0.3% of all settlements — 22 municipalities, 31 parts)
- **Top regions (by regional share):** Olomouc (1.5%, 12) · Karlovy Vary (0.8%, 4) · Liberec (0.6%, 5)

- **Examples:** Krásná Lípa, Lipnice nad Sázavou, Lipno, Lipno nad Vltavou, Lipník, Lipník nad Bečvou

> **GeoGuessr tip:** Found across all regions with notable clusters in Vysočina, East Bohemia, South Bohemia, and northern Moravia/Silesia.

![Lípa / Lipová / Lipnice (Linden)](assets/maps/nat-lipa.png)

### Buk / Buková / Bukovina (Beech)

Names derived from beech forests ('buk'), typical of mid-elevation hills.

- **Regex:** `(?:^|[\s-])buk(?:ov|y|á|e)?(?:$|[\s-])|(?:^|[\s-])bukov`
- **Matches:** **72** (0.5% of all settlements — 31 municipalities, 41 parts)
- **Top regions (by regional share):** Hradec Králové (1.0%, 11) · Olomouc (0.9%, 7) · Liberec (0.8%, 6)

- **Examples:** Buk, Bukov, Bukovany, Bukovec, Bukovice, Bukovina

> **GeoGuessr tip:** Favors uplands and foothills (South Bohemia, Plzeň, Vysočina, East Bohemia, Olomouc) rather than the driest central lowlands.

![Buk / Buková / Bukovina (Beech)](assets/maps/nat-bukova.png)

### Brod / Brůdek (River Ford)

Historic river-crossing settlements ('brod' = ford), including several regional centers.

- **Regex:** `(?:^|[\s-])brod`
- **Matches:** **24** (0.2% of all settlements — 13 municipalities, 11 parts)
- **Top regions (by regional share):** Olomouc (0.5%, 4) · Plzeň (0.3%, 4) · Ústí nad Labem (0.3%, 3)

- **Examples:** Brod nad Dyjí, Brod nad Tichou, Brodce, Brodec, Brodek u Konice, Brodek u Prostějova

> **GeoGuessr tip:** Compact set of major towns and villages: Havlíčkův Brod (VYS), Uherský Brod (ZLK), Český Brod (STC), Železný Brod (LBK), Vyšší Brod (JHC).

![Brod / Brůdek (River Ford)](assets/maps/nat-brod.png)

### Slatina / Slatiny (Fen / Marsh)

Settlements near wet meadows, fens, or peatlands ('slatina').

- **Regex:** `(?:^|[\s-])slatin`
- **Matches:** **21** (0.1% of all settlements — 14 municipalities, 7 parts)
- **Top regions (by regional share):** Hradec Králové (0.4%, 4) · South Moravia (0.3%, 3) · Plzeň (0.3%, 4)

- **Examples:** Horní Slatina, Slatina, Slatina nad Zdobnicí, Slatina nad Úpou, Slatinice, Slatinky

> **GeoGuessr tip:** Clusters prominently in East Bohemia (Hradec Králové, Pardubice), Plzeň, South Bohemia, and Moravia.

![Slatina / Slatiny (Fen / Marsh)](assets/maps/nat-slatina.png)


---

## Reproducing Locally

All raw data is fetched automatically from official ČÚZK RÚIAN open-data endpoints — nothing needs to be downloaded manually.

```bash
# 1. Install Python dependencies (requires uv)
uv sync

# 2. Run the full pipeline (fetch -> parse -> match -> render -> docs -> export-web)
uv run cz-toponymy all

# 3. Run the interactive web app locally
npm --prefix web install
npm --prefix web run dev
```

On Windows PowerShell (if script execution policy blocks `npm.ps1`), use `npm.cmd --prefix web ...`.

---

## Data Source & License

- **Code:** Licensed under the [MIT License](LICENSE).
- **Geographic Data:** Derived from official open data of the **Czech Office for Surveying, Mapping and Cadastre (ČÚZK)** — **RÚIAN** (*Registr územní identifikace, adres a nemovitostí*, `ST_UKSG`, snapshot `2026-11`), transformed from S-JTSK (`EPSG:5514`) to WGS84 (`EPSG:4326`), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).