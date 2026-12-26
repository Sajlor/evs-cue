# EVS Cue for macOS – Project To-Do List

**Senast uppdaterad:** 2026-12-26<br>
**Projektstatus:** v1.0-beta.1 publicerad som förhandsversion för test (M6). M2–M5 har öppna punkter. [SwiftUI och bygginstruktioner](MACOS-M2.md) · [M1](MACOS-M1.md)<br>
**Mål:** Fristående macOS-applikation för professionell liveproduktion.  
**Första planerade release:** v1.0 macOS  
**Föreslagen grafisk profil:** NEP

Detta är projektets levande roadmap. Uppdatera status per ID vid varje uppföljning. Beslutade krav är inte detsamma som genomförd implementation. Förslag behöver bekräftas innan de betraktas som bindande.

## Bekräftade krav

- macOS-versionen ska inte ha Reboot eller Shutdown av hårdvara: inga knappar, Webconfig-funktioner eller API-anrop, inte heller i Remote Mode. Inga administratörsrättigheter för strömhantering.
- Raspberry Pi-versionens befintliga funktionalitet ska vara oförändrad.
- Restart Cue Engine via Setup och Stream Deck; tre sekunders knapptryckning på Stream Deck. Endast motorn startas om, inte appen eller datorn. Konfigurationen bevaras, FIFO-kön töms och Cue Monitor och Stream Deck återansluts. Visa RESTARTING följt av READY.
- Watchdog & Automatic Recovery: återstarta motorn vid krasch, återanslut gränssnitt och Stream Deck, logga händelsen. Begränsa antalet försök för att undvika restart-loopar; tre misslyckade försök och ENGINE FAULT är föreslaget beteende.

## Statusförklaring

- **Beslutat:** bekräftat krav (inte implementerat).
- **Förslag:** föreslaget teknikval eller krav som ännu inte uttryckligen bekräftats.
- **Pågår:** arbete pågår.
- **Ej påbörjat:** implementation eller verifiering återstår.
- **Fysisk test:** kräver fysisk utrustning; ännu inte verifierat.
- **Klart:** genomfört och verifierat.

## 01 – Projektdefinition

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 01.01 | Fastställa övergripande kravspecifikation | Hög | Pågår |
| 01.02 | SwiftUI med gemensam Python-backend | Hög | Förslag |
| 01.03 | Behålla gemensamt GitHub-repository | Hög | Förslag |
| 01.04 | Använda NEP:s grafiska profil | Hög | Förslag |
| 01.05 | Apple Silicon som initial plattform | Hög | Förslag |
| 01.06 | macOS 14 som föreslagen lägsta version | Medel | Förslag |
| 01.07 | Fristående drift utan Raspberry Pi | Hög | Förslag |
| 01.08 | Ingen Reboot/Shutdown av hårdvara | Hög | Beslutat |
| 01.09 | Restart Cue Engine | Hög | Beslutat |
| 01.10 | Watchdog & Automatic Recovery | Hög | Beslutat |

## 02 – Development Environment

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 02.01 | Förbereda Xcode-miljö | Hög | Klart |
| 02.02 | Skapa macOS development branch | Hög | Klart |
| 02.03 | Skapa SwiftUI-projekt | Hög | Klart |
| 02.04 | Anpassa repositorystruktur | Hög | Klart |
| 02.05 | Separera plattformsspecifik och gemensam kod | Hög | Pågår |
| 02.06 | Inventera Python-beroenden | Hög | Klart |
| 02.07 | Konfigurera automatiserade tester | Medel | Pågår |
| 02.08 | Förbereda GitHub Actions för macOS | Medel | Ej påbörjat |
| 02.09 | Integrera vårt gemensamma Apple Development Framework | Medel | Ej påbörjat |

## 03 – Cue Engine & Backend

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 03.01 | Anpassa befintlig Python-backend | Hög | Pågår |
| 03.02 | Implementera FIFO Cue Engine | Hög | Klart |
| 03.03 | Bibehålla kompatibilitet med befintligt API (undantag: strömfunktioner) | Hög | Pågår |
| 03.04 | Implementera lokal webbserver | Hög | Klart |
| 03.05 | Anpassa Webconfig | Hög | Ej påbörjat |
| 03.06 | Paketera Python utan externa installationskrav | Hög | Klart |
| 03.07 | Implementera konfigurationslagring | Hög | Pågår |
| 03.08 | Import/export av Raspberry Pi-konfigurationer | Medel | Ej påbörjat |
| 03.09 | Konfigurerbar nätverksport | Medel | Ej påbörjat |
| 03.10 | Hantering av portkonflikter | Medel | Klart |
| 03.11 | Säker hantering av lösenord | Hög | Ej påbörjat |
| 03.12 | Säkerställa full funktionalitet offline | Hög | Ej påbörjat |
| 03.13 | Avlägsna hårdvarurelaterade strömfunktioner, inklusive API-anrop | Hög | Pågår |

## 04 – Graphical User Interface

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 04.01 | Implementera NEP Design System | Hög | Pågår |
| 04.02 | Skapa macOS-appikon | Medel | Klart |
| 04.03 | Main Dashboard | Hög | Klart |
| 04.04 | Current Cue Display | Hög | Klart |
| 04.05 | Upcoming Cue Queue | Hög | Klart |
| 04.06 | NEXT & CLEAR Controls | Hög | Klart |
| 04.07 | Virtuell Stream Deck | Medel | Ej påbörjat |
| 04.08 | Settings Window | Hög | Klart |
| 04.09 | System Status Panel | Hög | Pågår |
| 04.10 | About & Version Information | Medel | Klart |
| 04.11 | macOS Menu Bar Integration | Medel | Ej påbörjat |
| 04.12 | Tangentbordsgenvägar | Medel | Pågår |
| 04.13 | Log Viewer | Medel | Ej påbörjat |
| 04.14 | Dark Mode | Medel | Ej påbörjat |

## 05 – Cue Monitor & Video Output

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 05.01 | Native Cue Monitor-fönster | Hög | Pågår |
| 05.02 | Kantlöst fullskärmsläge | Hög | Ej påbörjat |
| 05.03 | Val av extern bildskärm | Hög | Ej påbörjat |
| 05.04 | Automatisk detektering av bildskärmar | Hög | Ej påbörjat |
| 05.05 | Stöd för olika upplösningar | Hög | Ej påbörjat |
| 05.06 | Stöd för flera Cue Monitors (förslag) | Medel | Ej påbörjat |
| 05.07 | Återställning av vald bildskärm vid programstart | Medel | Ej påbörjat |
| 05.08 | Förhindra viloläge under aktiv produktion | Hög | Ej påbörjat |
| 05.09 | Hantera frånkopplad bildskärm | Hög | Ej påbörjat |
| 05.10 | Testa HDMI-output | Hög | Fysisk test |
| 05.11 | Testa USB-C/DisplayPort-output | Hög | Fysisk test |
| 05.12 | Mäta latens från knapptryckning till bild | Hög | Fysisk test |

## 06 – Stream Deck Integration

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 06.01 | Verifiera USB/HID-kompatibilitet på macOS | Kritisk | Fysisk test |
| 06.02 | Anpassa befintlig Stream Deck Worker | Hög | Pågår |
| 06.03 | Automatisk detektering av Stream Deck | Hög | Ej påbörjat |
| 06.04 | Stream Deck Mini | Hög | Fysisk test |
| 06.05 | Stream Deck Standard | Hög | Fysisk test |
| 06.06 | Stream Deck XL | Hög | Klart |
| 06.07 | Konfigurerbara knapplayouter | Hög | Klart |
| 06.08 | Återanvända befintlig knappgrafik | Hög | Ej påbörjat |
| 06.09 | Setup Page | Hög | Pågår |
| 06.10 | Cue Page | Hög | Klart |
| 06.11 | Restart Cue Engine-knapp | Hög | Ej påbörjat |
| 06.12 | Tre sekunders nedräkning vid omstart | Hög | Ej påbörjat |
| 06.13 | Automatisk återanslutning vid USB-avbrott | Hög | Ej påbörjat |
| 06.14 | Hantera konflikt med Elgatos egen mjukvara | Kritisk | Fysisk test |
| 06.15 | Ta bort Reboot/Shutdown-knappar | Hög | Pågår |
| 06.16 | Stöd för flera anslutna Stream Decks (förslag) | Låg | Ej påbörjat |

## 07 – Watchdog & System Reliability

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 07.01 | Implementera övervakning av Cue Engine | Kritisk | Ej påbörjat |
| 07.02 | Automatisk återstart vid krasch | Kritisk | Ej påbörjat |
| 07.03 | Manuell Restart Cue Engine från Setup och Stream Deck | Hög | Pågår |
| 07.04 | Behålla konfiguration vid omstart | Hög | Klart |
| 07.05 | Nollställa FIFO-kön vid omstart | Hög | Klart |
| 07.06 | Återansluta Stream Deck automatiskt | Hög | Klart |
| 07.07 | Återansluta Cue Monitor automatiskt | Hög | Ej påbörjat |
| 07.08 | Statusindikering RESTARTING | Hög | Pågår |
| 07.09 | Statusindikering READY | Hög | Klart |
| 07.10 | Statusindikering ENGINE FAULT | Hög | Pågår |
| 07.11 | Begränsa automatiska återstartsförsök (föreslaget max tre misslyckade) | Hög | Ej påbörjat |
| 07.12 | Logga krascher och återstarter | Hög | Ej påbörjat |
| 07.13 | Förhindra oändliga restart-loopar | Kritisk | Ej påbörjat |
| 07.14 | Automatisk programstart vid inloggning | Medel | Ej påbörjat |
| 07.15 | Säker avstängning av applikationen | Hög | Klart |
| 07.16 | Definiera säker bildstatus vid motorfel | Kritisk | Ej påbörjat |

## 08 – Remote Mode

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 08.01 | Standalone/Remote Mode-väljare | Medel | Ej påbörjat |
| 08.02 | Ansluta till Raspberry Pi-baserad EVS Cue | Medel | Ej påbörjat |
| 08.03 | Ansluta till annan macOS-baserad EVS Cue | Medel | Ej påbörjat |
| 08.04 | Remote Queue Control | Medel | Ej påbörjat |
| 08.05 | Remote Cue Monitor | Medel | Klart |
| 08.06 | Automatisk återanslutning vid nätverksavbrott | Medel | Ej påbörjat |
| 08.07 | Connection Status | Medel | Ej påbörjat |
| 08.08 | Bonjour för webbmonitor (DNS-SD och .local) | Låg | Klart |
| 08.09 | Blockera fjärrstyrning av hårdvarans strömfunktioner | Hög | Ej påbörjat |

## 09 – Installation & Distribution

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 09.01 | Bygga fristående .app | Hög | Klart |
| 09.02 | Skapa DMG-installationspaket | Hög | Klart |
| 09.03 | Apple Developer-certifikat | Hög | Ej påbörjat |
| 09.04 | Code Signing | Hög | Pågår |
| 09.05 | Apple Notarization | Hög | Ej påbörjat |
| 09.06 | GitHub Releases | Hög | Ej påbörjat |
| 09.07 | Inbyggd versionskontroll | Medel | Ej påbörjat |
| 09.08 | Automatisk uppdateringsfunktion (förslag) | Medel | Ej påbörjat |
| 09.09 | Förhindra automatiska uppdateringar under produktion | Hög | Ej påbörjat |
| 09.10 | Backup och återställning av konfiguration | Medel | Ej påbörjat |

## 10 – Testing & Quality Assurance

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 10.01 | Unit Tests | Hög | Ej påbörjat |
| 10.02 | API Compatibility Tests | Hög | Pågår |
| 10.03 | Raspberry Pi Regression Tests | Hög | Pågår |
| 10.04 | Apple Silicon Compatibility Tests | Hög | Fysisk test |
| 10.05 | Stream Deck Hardware Tests | Kritisk | Fysisk test |
| 10.06 | Multi-monitor Tests | Hög | Fysisk test |
| 10.07 | Network Interruption Tests | Hög | Fysisk test |
| 10.08 | Engine Crash & Recovery Tests | Kritisk | Fysisk test |
| 10.09 | CPU & Memory Performance Tests | Hög | Fysisk test |
| 10.10 | 24 timmars kontinuerligt drifttest | Hög | Fysisk test |
| 10.11 | 72 timmars kontinuerligt drifttest | Hög | Fysisk test |
| 10.12 | Verifiera installation på ren Mac | Hög | Fysisk test |
| 10.13 | Verifiera att appen inte erbjuder hårdvarans strömfunktioner | Kritisk | Fysisk test |
| 10.14 | Test i verklig broadcastproduktion | Kritisk | Fysisk test |

## 11 – Documentation

| ID | Uppgift | Prioritet | Status |
|---|---|---|---|
| 11.01 | Uppdatera GitHub README | Hög | Pågår |
| 11.02 | Installation Guide – English | Hög | Ej påbörjat |
| 11.03 | Installation Guide – Swedish | Medel | Ej påbörjat |
| 11.04 | Operator Quick Guide | Hög | Ej påbörjat |
| 11.05 | Technical Documentation | Hög | Pågår |
| 11.06 | API Documentation | Medel | Ej påbörjat |
| 11.07 | Troubleshooting Guide | Hög | Ej påbörjat |
| 11.08 | Release Notes | Hög | Ej påbörjat |
| 11.09 | Production Acceptance Checklist | Hög | Ej påbörjat |

## Development Roadmap

| Milestone | Leverans | Uppskattad arbetsinsats |
|---|---|---:|
| M1 – Proof of Concept | Python-backend och Stream Deck på Mac | 4–8 h |
| M2 – Core Application | Fungerande SwiftUI-applikation | 8–12 h |
| M3 – Production Features | Cue Monitor, bildskärmar och inställningar | 6–10 h |
| M4 – Reliability | Watchdog, recovery och loggning | 4–8 h |
| M5 – Remote Mode | Nätverksbaserad fjärrstyrning | 4–8 h |
| M6 – Beta Release | Installation och DMG | 4–8 h |
| M7 – Production Release | Verifiering och dokumentation | 8–12 h |
| | **Totalt** | **38–66 h** |

Preliminär uppskattning. Fysiska långtidstester tillkommer.

## Project Progress

| Status | Antal |
|---|---:|
| Totalt | 132 |
| Pågår | 22 |
| Förslag | 6 |
| Beslutat | 3 |
| Ej påbörjat | 55 |
| Fysisk test | 18 |
| Klart | 28 |

## Test 2026-12-25

06.01, 06.06, 06.14 – macOS och DeviceManager hittade ett Stream Deck XL med 32 knappar. HID-öppning misslyckades även utanför sandlådan med Elgatos app igång. När Elgatos app hade avslutats öppnades samma XL via HID och firmware 1.01.000 lästes. Anslutningen stängdes utan ändringar av knapparna. 

## Test 2026-12-26

06.06 – XL godkänd i M1 med Elgatos app avslutad. Alla sex tryck och släpp registrerades i en isolerad kö. Cue → RED → GREEN → NEXT lämnade GREEN kvar. CLEAR tömde kön och Setup återställde startsidan. Operatören bekräftade grafiken och räknaren 0 → 1 → 2 → 1 → 0.

## M2 – 2026-12-26

SwiftUI-panelen startade på Apple Silicon med en egen Python-process på en ledig lokal port. RED → GREEN → BLUE visades i ordning. Retur avancerade till GREEN och CLEAR tömde kön. Omstart via kugghjulet rensade YELLOW och återgick till READY i samma fönster. Alla 24 befintliga tester och två Mac-tester godkändes. Utvecklingsbygget kräver lokal Python. XL-testet ovan gäller M1.

06.02, 06.06, 06.10 – **Connect XL** kopplar en separat XL-process till samma autentiserade kö som SwiftUI. Fysiskt test godkänt. RED från panelen, GREEN och NEXT från XL gav GREEN som enda cue. Operatören bekräftade räknaren 1 → 2 → 1. CLEAR i panelen gav Standby. 27 tester godkända. USB-återanslutning och ny anslutning efter motoromstart återstår att verifiera.

03.07, 04.01, 04.08, 05.01 – NEP-logotyp, klocka, totalt antal och de sju första färgraderna i en lista enligt Pi. Monitorläge i samma fönster. Åtta köposter och NEXT verifierade i SwiftUI. Namn och logotyp kan ändras och återställas. 28 tester godkända inklusive PNG, JPEG och namn via API. Separat monitorfönster återstår.

04.08, 06.07 – separat NEP-fönster för färger, namn, ordning, modellvisa layouter och placering av Setup, NEXT och CLEAR. Namn och logotyp nås i samma fönster. Förhandsvisning med XL ansluten kontrollerad. 29 Python- och 3 Swift-tester godkända. Sparad XL-layout verifierad mot config.json och fysisk enhet. Tangenterna 1, 2, 3, 8, 9 och 11 gav BLUE, RED, CYAN, SILVER och GREEN i rätt ordning. Tangent 3 var tom och gav ingen cue. Vid separat namnprov visades REPLAY och CAM 2 korrekt på fysisk XL och i kön i rätt ordning. Köade namn behölls när BLUE och RED återställdes. Konfigurationen verifierades mot kopian före testet.

07.04–07.06 – omstart via Setup godkänd med fysisk XL. SwiftUI låg kvar, motor och XL-process startades om, YELLOW tömdes och READY visades. Oförändrad config.json vid bytejämförelse. XL återanslöt automatiskt. Tangenterna 1, 3 och 11 gav BLUE och GREEN utan extra cue. USB-avbrott och omstart från fysisk knapp ingick inte.

08.05 – valbar skrivskyddad webbmonitor för iPad och dator. Länk och QR-kod i Mac-fönstret. Verifierat på vald nätverksadress i Mac-webbläsaren med RED, GREEN, NEXT och CLEAR. Operatören bekräftade att XL-tryckningar visades på en annan enhet i nätverket. Separat lyssnare utan skrivåtkomst. 35 tester godkända. Delningen stängs vid motoromstart.

04.08, 08.05 – Web sharing i Configuration styr samma webbmonitor som huvudfönstret. På, av och på igen verifierat med bibehållet nätverksval och samma länk. Ändringen gäller direkt.

08.08 – webbmonitorn följer vald nätverksport vid byte av privat IPv4-adress. Länk och QR-kod uppdateras. Vid avbrott väntar appen på samma gränssnitt. Bonjour-adress evs-cue.local och tjänsten EVS Cue via _http._tcp verifierade på Mac. Operatören bekräftade att Bonjour-länken öppnade monitorn på en andra enhet. 37 tester godkända inklusive simulerade adressbyten och avkodning av QR-koder. Fysiskt DHCP-byte återstår att prova.

## v1.0-beta.1 – internt test, Apple Silicon

[GitHub Pre-release](https://github.com/Sajlor/evs-cue/releases/tag/v1.0-beta.1) publicerad. DMG och SHA-256-fil hämtade från GitHub och verifierade.

[Installations- och testguide](MACOS-BETA.md) för macOS 14+ på Apple Silicon. DMG med SwiftUI, Python 3.12.16, HIDAPI 0.15.0 och övriga beroenden. 37 tester godkända. Diskavbild och kontrollsumma verifierade. En kopia från monterad DMG klarade signaturkontroll och motortest med isolerad hemkatalog. XL identifierades. Kön nollställdes vid omstart och inställningarna sparades.

 Lokal ad hoc-signering för test. Developer ID, notarisering och installation på en annan Mac återstår. Ingen produktionsrelease.

## Nästa steg

1. Installera på en annan Mac utan utvecklingsverktyg och testa XL, konfiguration och webbmonitor.
2. M2 – implementera omstart från Stream Deck med tre sekunders nedräkning.
3. USB-återanslutning är uppskjuten. Mini, Standard och fysisk Pi-regression återstår från M1.
4. Följ upp Elgato-konflikten och val av målplattform. Följ upp roadmap i Software Development Weekly.
