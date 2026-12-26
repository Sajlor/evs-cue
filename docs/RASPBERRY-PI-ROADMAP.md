# EVS Cue för Raspberry Pi – roadmap

**Uppdaterad 2026-12-26 · Planerad utveckling · Ingen release fastställd**

Pi v0.9 har redan en [webbmonitor och Webconfig](RASPBERRY-PI-INSTALLATION.md). Nästa steg är att göra det lika enkelt att dela monitorn och konfigurera knapparna som i [macOS M2](https://github.com/Sajlor/evs-cue/blob/3f5c654380d858d65d4d8f0f99481760ecf11a6c/docs/MACOS-M2.md). Samtliga punkter nedan är planerade. Ingen är genomförd i Pi-versionen ännu.

## 01 – Webbmonitor, QR-kod och Bonjour

| ID | Planerad funktion | Godkänd när |
|---|---|---|
| PI-01.01 | Web sharing i Webconfig | Operatören kan välja nätverksgränssnitt och slå av eller på visning direkt. Avstängning påverkar inte HDMI, Stream Deck, kön eller behörig administration. |
| PI-01.02 | Skrivskyddad visning | En iPad eller dator visar samma sju första cues, totalt antal, namn och logotyp som HDMI samt lokal klocka. Visningssidan ger ingen åtkomst till konfiguration eller kökommandon. Vid avbrott döljs gamla cues och sidan visar OFFLINE tills anslutningen återställts. |
| PI-01.03 | Länk och QR-kod | Visa den aktiva /monitor-adressen med rätt port i cue-fönstret och Webconfig. Erbjud kopiering och en lokalt genererad QR-kod för både IP-adress och Bonjour. Dölj ogiltiga länkar och QR-koder när delningen är avstängd eller nätverket saknas. |
| PI-01.04 | Automatisk nätverksövervakning | Vid ny IP-adress binds monitorn om och länken och QR-koden uppdateras utan omstart. Vid avbrott visas en varning. Vänta på samma gränssnitt och återuppta delningen där utan att byta nätverk. Respektera avstängd delning. |
| PI-01.05 | Bonjour och DNS-SD | Publicera HTTP-tjänsten med sökvägen /monitor på valt nätverk när delningen är aktiv. Visa det faktiska .local-namnet. Hantera namnkonflikter när Pi och Mac kör samtidigt. Behåll IP-länken som alternativ om Bonjour saknas. |

## 02 – Setup och Webconfig i NEP-stil

Använd [macOS-konfigurationen](https://github.com/Sajlor/evs-cue/blob/3f5c654380d858d65d4d8f0f99481760ecf11a6c/macos/Sources/EVSCue/Configuration.swift) som visuell förebild. Anpassa layouten för webbläsare och pekskärm.

| ID | Planerad ändring | Godkänd när |
|---|---|---|
| PI-02.01 | Gemensamt utseende | Följ Macens NEP-profil med marinblå bakgrund, tydlig typografi, logotyp, anslutningsstatus och samlade kontroller för namn, logotyp och webbdelning. |
| PI-02.02 | Samma arbetsflöde för knappar | Visa en numrerad förhandsvisning bredvid färg- och namnlistan på breda skärmar. Stöd Mini, Standard/MK.2 och XL, tomma platser, dra och släpp, flytt med tryck samt separata placeringar för Setup, NEXT och CLEAR. Visa osparade ändringar och erbjud Spara och Ångra. |
| PI-02.03 | Fysisk Setup-sida | Anpassa Stream Deck-knapparnas grafik till samma NEP-stil. Behåll IP-adress, Cue, Quit Chromium och Pi-versionens befintliga strömfunktioner med tre sekunders nedräkning och avbrott vid tidigt släpp. |

## Verifiering före release

- [ ] Uppgradera från v0.9 med sparade layouter, egna namn, lösenord och logotyp. Kontrollera att befintliga inställningar och behörigheter bevaras.
- [ ] Prova visning och QR-koder från iPad och dator. Jämför med HDMI vid fler än sju cues och verifiera NEXT och CLEAR från ett fysiskt Stream Deck.
- [ ] Byt DHCP-adress, koppla ur och återanslut nätverket. Kontrollera att den nya QR-koden fungerar, att gamla länkar försvinner och att inget annat gränssnitt börjar dela.
- [ ] Kör Pi och Mac samtidigt på samma nät. Kontrollera att respektive Bonjour-länk öppnar rätt kö och att avstängd delning drar tillbaka tjänsten.
- [ ] Kontrollera att visningsklienter inte kan ändra kön eller inställningarna. Testa Webconfig på dator och pekskärm samt Pi-specifika Setup-funktioner utanför produktion.
