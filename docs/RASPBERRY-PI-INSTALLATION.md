# EVS Cue – installationsguide för Raspberry Pi

[Svenska](RASPBERRY-PI-INSTALLATION.md) · [English](RASPBERRY-PI-INSTALLATION.en.md) · [Deutsch](RASPBERRY-PI-INSTALLATION.de.md)

Guiden gäller **v0.9** på Raspberry Pi OS Desktop (64-bit). Genomför acceptanstestet på den aktuella hårdvaran före produktionsdrift.

## 1. Rekommenderad utrustning

- Raspberry Pi 4 eller 5, gärna 4 GB RAM.
- Officiell nätadapter, lämplig kylning och microSD på minst 32 GB (eller SSD).
- Raspberry Pi OS Desktop, 64-bit.
- HDMI-skärm, helst 1920 × 1080 vid 50 eller 60 Hz beroende på bildkedjan.
- USB-ansluten Elgato Stream Deck med fysiska bildknappar. Standardmodellen med 15 knappar rekommenderas. Exakt modellkompatibilitet måste testas.
- Trådbundet Ethernet och DHCP-reservation eller statisk IP enligt nätverksplan.

## 2. Förbered Raspberry Pi-skrivbordet

I Raspberry Pi Imager väljer du Pi-modellen, **Raspberry Pi OS (64-bit)** med skrivbord och Pi-enhetens microSD-kort eller SSD. Om skrivbordsversionen redan är installerad kan du gå vidare. Starta Pi-enheten och logga in på skrivbordet med kontot som ska köra EVS Cue. Anslut HDMI, Stream Deck och nätverk via Ethernet eller Wi-Fi. Installationen hämtar beroenden över internet.

## 3. Kopiera och packa upp ZIP-filen i filhanteraren

1. Hämta `evs-cue-v0.9.zip` från [v0.9-versionen på GitHub](https://github.com/Sajlor/evs-cue/releases/tag/v0.9) och kopiera den till ett USB-minne på din dator. Anslut USB-minnet till Pi-enheten.
2. Öppna **Filhanteraren** i Pi-enhetens aktivitetsfält. Välj USB-minnet i sidopanelen, högerklicka på ZIP-filen och välj **Kopiera**. Öppna **Hämtningar** (**Downloads**) och välj **Klistra in**.
3. Dubbelklicka på ZIP-filen i **Hämtningar** för att öppna den i arkivhanteraren. Välj **Packa upp** (**Extract**), välj din **hemmapp** som mål och packa upp alla filer. Om du får valet att skapa en extra mapp med ZIP-filens namn, låt det vara avmarkerat. Arkivet innehåller redan mappen `evs-cue`.
4. Öppna **Hem → evs-cue** i filhanteraren. Kontrollera att `install.sh`, `kiosk.sh` och `setup-kiosk.sh` ligger direkt i den mappen. Behåll mappen där så att autostarten fortsätter att fungera.

Pi-enheten behöver varken Git eller GitHub-inloggning för att installera från ZIP-filen.

## 4. Starta installationen från skrivbordet

1. Dubbelklicka på `install.sh` i **Hem → evs-cue** och välj **Kör i terminal** (**Execute in Terminal**). Installationsscriptet öppnar ett eget fönster där du svarar på frågorna.
2. Välj och bekräfta Webconfig-lösenordet för `admin`. Om Pi-enheten ber om ditt skrivbordslösenord för att godkänna installationen, ange det lösenordet. Tecknen visas inte när du skriver lösenord.
3. Svara **y** och tryck på **Enter** om Pi-enheten ska starta direkt i HDMI-kiosken. Det aktiverar automatisk inloggning och stänger av skärmsläckning. Välj annars **Nej**.
4. När installationen är klar öppnar du Chromium på Pi-enheten och går till `http://localhost:8080/config`. Logga in som `admin` med lösenordet du nyss valde. Öppna **About** och kontrollera att versionen stämmer överens med paketets version.
5. Om du aktiverade kiosken väljer du **Starta om** i skrivbordets strömmeny. Kontrollera att HDMI visas i helskärm och att Stream Deck öppnar **Setup**. Där visas också Pi-enhetens IP-adress. Om Stream Deck redan var ansluten vid installationen och saknas, koppla ur och in USB-kabeln.

Installationen ställer in Chromium vid behov, Python-miljön, USB-åtkomsten för Stream Deck och de två EVS Cue-tjänsterna. Den ger även skrivbordskontot behörighet att använda Stream Deck-enhetens två strömkommandon.

Om en textredigerare öppnas när du dubbelklickar, stäng den. Högerklicka på `install.sh` i filhanteraren, öppna **Egenskaper → Behörigheter** och kontrollera att ägaren får köra filen. Om körbara filer startas direkt på din version av filhanteraren, stäng av det valet under **Redigera → Inställningar** så att du kan välja **Kör i terminal**.

<details>
<summary>Alternativ med terminalkommandon</summary>

Om ZIP-filen ligger i Downloads kan du köra:

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.9.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

</details>

## 5. Webconfig och monitor

Ersätt PI-IP med Raspberry Pi-enhetens IP-adress.

| Adress | Funktion |
| --- | --- |
| http://PI-IP:8080/config | Konfiguration och manuell köstyrning |
| http://PI-IP:8080/monitor | Fjärrmonitor |
| http://PI-IP:8080/ | HDMI-display |
| http://PI-IP:8080/api/state | JSON-status |

Öppna **Webconfig** och logga in som `admin` med det konfigurerade lösenordet. Bilderna visar exempeldata och gränssnittets engelska knappnamn.

![Webconfig med färginställningar, Stream Deck och logotypuppladdning](screenshots/webconfig-overview.png)

- **Queue controls** i vänstermenyn öppnar en pekpanel som använder hela bredden. Välj en Stream Deck-modell för att visa dess antal knappar och sparade placeringar. **Setup** tar dig tillbaka till Webconfig. En färgknapp lägger till en cue sist i kön. **NEXT** (symbol för nästa) tar bort den äldsta och **CLEAR** (papperskorg) tömmer kön. HDMI och fjärrmonitorn visar de första sju, medan räknaren visar hela kön.
- **Stream Deck configuration** – välj modell i listan. Klicka på en färgförinställning för att lägga till den, eller släpp den direkt på den knapp du vill använda i förhandsvisningen. Tomma knappar förblir tomma. Dra en tilldelad färg till en annan för att byta plats. Under **Colour order** kan du ändra ordning, välja färg eller skriva ett eget namn. Ett tomt namnfält använder färgens standardnamn. **Clear Names** återställer standardnamnen. Välj **Save configuration** för att spara ändringarna.
- **Monitor title and logo** – ändra rubriken för HDMI och fjärrmonitorn med **Save title**. Spara ett tomt fält för att återställa **EVS Cue**. Välj en PNG- eller JPG-fil och klicka på **Upload logo** för att ersätta NEP-logotypen på HDMI och fjärrmonitorn. **Remove logo** återställer NEP-logotypen.
- **Browser monitor** i vänstermenyn öppnar fjärrmonitorn. **About** visar version, releasedatum och utgivare.

![Pekpanel med knapplayouten för vald Stream Deck-modell](screenshots/webconfig-queue-controls.png)

På den fysiska Stream Deck öppnas **Setup** först. Tryck på **Cue** för att visa köknapparna. I Webconfig väljer du modellen, klickar på **Assign Setup key**, väljer en knapp i förhandsvisningen och sparar. Knappen tar dig tillbaka till Setup. Använd **Assign NEXT key** och **Assign CLEAR key** för att placera knapparna var för sig. Spara för att använda de nya platserna.

![Tilldelning av knappar på Cue-sidan](screenshots/webconfig-assign-controls.png)

Setup visar NEP-logotypen och Pi-enhetens IPv4-adress. Tryck på **Quit Chromium** längst upp till höger för att återgå till skrivbordet. På modeller med två rader visas nedräkningen för Shutdown tillfälligt på den platsen. Håll **Restart** eller **Shutdown** i tre sekunder. Knappen ovanför räknar ned och ett tidigt släpp avbryter. Restart startar om Pi-enheten. Shutdown stänger av den.

## 6. HDMI i kioskläge

Om du hoppade över kioskinställningen vid installationen öppnar du **Hem → evs-cue** i filhanteraren. Dubbelklicka på `setup-kiosk.sh` och välj **Kör i terminal**. Scriptet aktiverar automatisk inloggning, stänger av skärmsläckning och ställer in Chromium att visa HDMI-monitorn i helskärm. Starta om från skrivbordets strömmeny och kontrollera att monitorn öppnas utan manuell inloggning.

För att öppna kiosken direkt i den aktuella skrivbordssessionen dubbelklickar du på `kiosk.sh` i samma mapp och väljer **Kör i terminal**. Du återgår till skrivbordet med **Quit Chromium** på Stream Deck-sidan **Setup**. Efter en uppdatering behöver kiosken öppnas på nytt för att den knappen ska fungera.

## 7. Acceptanstest före produktion

- [ ] Båda systemd-tjänsterna är aktiva efter kallstart.
- [ ] HDMI visar rätt upplösning och hela titelraden samt sju balkar.
- [ ] Tre olika färgknappar ger rätt färger och namn i rätt ordning.
- [ ] NEXT tar bort äldsta cue; CLEAR tömmer hela kön.
- [ ] Fler än sju cues ger korrekt totalräknare och FIFO-beteende.
- [ ] Fjärrmonitor och HDMI visar samma kö.
- [ ] Ändrade färger och PNG- eller JPEG-logotyp överlever omstart.
- [ ] Logotypbyte visas på alla redan öppna monitorer utan att sidan laddas om.
- [ ] Stream Deck öppnar Setup efter kallstart och USB-återanslutning. IP-adressen visas och du kan växla mellan Setup och Cue.
- [ ] Flytta Setup-knappen i Webconfig och spara. Kontrollera att den fysiska knappen får samma plats.
- [ ] Testa strömknapparna på en Pi utanför produktion. Släpp tidigt för att avbryta och håll sedan i tre sekunder för att verifiera omstart och avstängning.
- [ ] Kiosken startar automatiskt efter omstart. Tryck på **Quit Chromium** på Setup-sidan och kontrollera att skrivbordet visas.
- [ ] Nätverksavbrott och återanslutning testas.
- [ ] Fördröjning och stabilitet verifieras under realistisk belastning.

Kön ligger i RAM och försvinner vid omstart av backend. Monitorpolling är 250 ms och inte bildrutesynkron. Kör inte skarpt innan testerna är godkända.

## 8. Säkerhet och drift

Webconfig och skrivande API-anrop kräver HTTP Basic-inloggning med användarnamn `admin` och lösenordet som valdes vid installationen. Monitor och läsande API är öppna. Lokala Stream Deck-kökommandon är undantagna. HTTP saknar TLS. Använd ett isolerat produktions-VLAN och begränsa åtkomsten med brandvägg/ACL. Exponera aldrig porten mot Internet. Använd inte delade eller oskyddade nät.

Loggar:

```bash
journalctl -u evs-cue -u evs-streamdeck -n 100 --no-pager
journalctl -u evs-streamdeck -f
```

Om Stream Deck inte hittas: kontrollera USB-kabel, ström, udev-regler och gruppmedlemskap (`id`). Om webben inte svarar: kontrollera tjänsten, IP och port 8080. Om HDMI inte fungerar: testa Chromium i den lokala skrivbordssessionen.

## 9. Säkerhetskopiering och uppdatering

Säkerhetskopiera `$HOME/evs-cue/data/` före varje uppdatering. Katalogen innehåller sparade färger, Setup-knappens placering, uppladdad logotyp och lösenordsfilen som installationen skapar. Förvara säkerhetskopian skyddat.

Uppdatera under ett servicefönster med tom kö.

### Uppdatera från skrivbordet

Kopiera den nya ZIP-filen till **Hämtningar** och upprepa avsnitt 3 och 4. Packa upp i **Hem** igen så att arkivets `evs-cue`-mapp slås ihop med den befintliga. Låt programfiler med samma namn ersättas, behåll mappen `data` och öppna den uppackade `install.sh` från filhanteraren. Sparade inställningar och lösenord finns kvar i `data/`. Eventuella lösenordsinställningar i systemd gäller fortfarande. Ladda om kiosksidan efter installationen.

### Installera en ZIP som förberetts i Webconfig

Öppna **About → Version update** i Webconfig och förbered den nyare ZIP-filen. Kör sedan följande kommando på Pi-enheten. Byt ut `TRUSTED_SHA256` mot kontrollsumman från din betrodda kopia av ZIP-filen. Webconfig visar den uppladdade versionen och kontrollsumman så att du kan jämföra dem.

```bash
cd "$HOME/evs-cue"
python3 update_package.py TRUSTED_SHA256
```

Det lokala installationsscriptet verkställer uppdateringen och startar om båda tjänsterna.

Vid återställning, använd den senast verifierade ZIP-filen och återställ den matchande säkerhetskopian. Kör installationsscriptet och upprepa acceptanstestet.

### Hämta uppdateringar direkt från GitHub

Publicerade versioner från ett publikt arkiv kan hämtas utan token. För ett privat arkiv, skapa en [finkornig GitHub-token](https://github.com/settings/personal-access-tokens/new) med **Sajlor** som resursägare. Välj **evs-cue** under **Only select repositories** och ge **Contents: Read-only**. Spara token på Pi-enheten som samma användare som installerade EVS Cue:

```bash
cd "$HOME/evs-cue"
install -m 600 /dev/null data/github-release-token
nano data/github-release-token
```

Välj **Download from GitHub** under **About → Version update**. Lämna taggfältet tomt för den senaste publicerade versionen eller ange den exakta taggen för en viss version eller förhandsversion. GitHub-versionen måste innehålla filen `evs-cue-<tag>.zip`. Webconfig verifierar kontrollsumman från GitHub innan ZIP-filen förbereds. Verkställ sedan uppdateringen i Pi-enhetens terminal med kommandot ovan. Skydda säkerhetskopior av `data/`, eftersom de kan innehålla token.

Se även [README](../README.md).

## Lösenord för Webconfig

För att åsidosätta det installerade lösenordet kör du `sudo systemctl edit evs-cue` och lägger till:

```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```

Tillämpa ändringen:

```bash
sudo systemctl daemon-reload
sudo systemctl restart evs-cue evs-streamdeck
```
