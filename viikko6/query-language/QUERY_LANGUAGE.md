# Pelaajakyselyjen kieli

Kyselykielellä voi valita pelaajia joukkueen ja tilastojen perusteella.
`parse` muuntaa kyselymerkkijonon matcheriksi, jonka voi antaa
`Statistics.matches`-metodille:

```python
from query_parser import parse

matcher = parse("team = NYR and goals >= 10 and goals < 20")
for player in stats.matches(matcher):
    print(player)
```

Esimerkissä `stats` on jo luotu `Statistics`-olio. Vuoden 2024–2025
aineistolla kysely palauttaa:

```text
Alexis Lafrenière    NYR          17 + 28 = 45
Jonny Brodzinski     NYR          12 + 7  = 19
Adam Fox             NYR          10 + 51 = 61
```

## Syntaksi

Yksittäinen ehto on jokin seuraavista:

| Ehto | Merkitys | Esimerkki |
| --- | --- | --- |
| `team = joukkue` | Pelaaja pelaa annetussa joukkueessa. | `team = NYR` |
| `attribuutti >= luku` | Attribuutin arvo on vähintään luku. | `goals >= 10` |
| `attribuutti < luku` | Attribuutin arvo on pienempi kuin luku. | `assists < 10` |

Numeerisia pelaajan attribuutteja ovat `goals` (maalit), `assists` (syötöt)
ja `points` (maalien ja syöttöjen summa). Luku on kokonaisluku ja voi sisältää
etumerkin. Joukkueen arvo voi sisältää ASCII-kirjaimia, numeroita ja
alaviivoja; vertailu on kirjainkokoriippuvainen. Attribuutin nimen on alettava
ASCII-kirjaimella tai alaviivalla, ja se voi jatkua samoilla merkeillä tai
numeroilla.

Välilyöntejä voi käyttää ehtojen sisällä vapaasti, esimerkiksi `goals>=10` ja
`goals >= 10` ovat samanarvoisia. Ehdot yhdistetään pienillä kirjaimilla
kirjoitetuilla sanoilla `and` ja `or`:

- `and`: molempien ehtojen on täytyttävä.
- `or`: vähintään yhden ehdon on täytyttävä.

`and` sitoo vahvemmin kuin `or`. Esimerkiksi seuraava kysely valitsee joko
PHI:n pelaajat, joilla on vähintään 10 syöttöä ja alle 10 maalia, tai EDM:n
pelaajat, joilla on vähintään 50 pistettä:

```text
team = PHI and assists >= 10 and goals < 10 or team = EDM and points >= 50
```

Sulkeita ja muita vertailuoperaattoreita, kuten `>` tai `<=`, ei tueta.
Tyhjä tai syntaksiltaan virheellinen kysely aiheuttaa `ValueError`-poikkeuksen.
Parseri ei tarkista attribuutin olemassaoloa tai vertailukelpoisuutta: virhe
ilmenee vasta, kun matcheria kokeillaan pelaajaan.

## Toteutus

[`parse`](src/query_parser.py) jakaa kyselyn säännöllisellä lausekkeella ensin
`or`-sanojen ja sitten kunkin ryhmän `and`-sanojen kohdalta. Sanarajat
`\b` varmistavat, ettei yhdysoperaattoria tunnisteta toisen sanan sisältä.
Kullekin AND-ryhmälle luodaan oma [`QueryBuilder`](src/matchers.py).

```mermaid
flowchart TD
    A["Kyselymerkkijono"] --> B["Jaa or-sanojen kohdalta"]
    B --> C["Luo QueryBuilder kullekin ryhmälle"]
    C --> D["Jaa ryhmä and-sanojen kohdalta"]
    D --> E["Tarkista ja lisää jokainen ehto"]
    E --> F{"Yksi ryhmä?"}
    F -->|Kyllä| G["build()"]
    F -->|Ei| H["one_of(ryhmät).build()"]
    G --> I["Matcher"]
    H --> I
    I --> J["Statistics.matches(matcher)"]
```

Apufunktio `_add_condition` tarkistaa koko ehdon ja kutsuu builderin metodia
`plays_in`, `has_at_least` tai `has_fewer_than`. Kunkin ryhmän `build()`
muodostaa `And`-matcherin. Jos ryhmiä on useita, ulomman builderin `one_of`
muodostaa niistä `Or`-matcherin, ja ulompi `build()` palauttaa sen sisältävän
`And`-matcherin. Parseri ei siis toteuta pelaajien vertailua uudelleen.

Esimerkkikyselyn matcher-rakenne on:

```mermaid
flowchart TD
    A["And"] --> O["Or"]
    O --> P["And: PHI-ryhmä"]
    O --> E["And: EDM-ryhmä"]
    P --> P1["PlaysIn: PHI"]
    P --> P2["HasAtLeast: assists 10"]
    P --> P3["HasFewerThan: goals 10"]
    E --> E1["PlaysIn: EDM"]
    E --> E2["HasAtLeast: points 50"]
```

`Statistics.matches` kokeilee palautettua matcheria jokaiseen pelaajaan ja
palauttaa hyväksytyt pelaajat alkuperäisessä järjestyksessä.

## Testit

Parserin yksikkö- ja integraatiotestit tarkistavat muun muassa vertailujen
rajat, AND/OR-etusijaisuuden, virheelliset kyselyt ja NYR-esimerkin tuloksen.
Testit käyttävät testidataa eivätkä tarvitse verkkoyhteyttä. Ne voi suorittaa
projektin juuresta:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
```