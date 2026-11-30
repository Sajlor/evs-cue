# EVS Cue – installationsguide

[Svenska](INSTALLATION.md) · [English](INSTALLATION.en.md)

Guiden gäller **v0.1-rc.8** på Raspberry Pi OS Desktop (64-bit). Den här versionskandidaten är avsedd för hårdvarutest före den slutliga v0.1-versionen.

## 1. Rekommenderad utrustning

- Raspberry Pi 4 eller 5, gärna 4 GB RAM.
- Officiell nätadapter, lämplig kylning och microSD på minst 32 GB (eller SSD).
- Raspberry Pi OS Desktop, 64-bit.
- HDMI-skärm, helst 1920 × 1080 vid 50 eller 60 Hz beroende på bildkedjan.
- USB-ansluten Elgato Stream Deck med fysiska bildknappar. Standardmodellen med 15 knappar rekommenderas. Exakt modellkompatibilitet måste testas.
- Trådbundet Ethernet och DHCP-reservation eller statisk IP enligt nätverksplan.

## 2. Förbered Raspberry Pi

Installera Raspberry Pi OS Desktop (64-bit) med Raspberry Pi Imager och skapa en vanlig skrivbordsanvändare. Anslut Ethernet, HDMI och Stream Deck. Installationen behöver internetåtkomst för att hämta beroenden. Om kommandot `unzip` saknas, kör `sudo apt update && sudo apt install unzip`.

## 3. Kopiera ZIP-filen

Kopiera `evs-cue-v0.1-rc.8.zip` till Pi-enheten, exempelvis till katalogen **Downloads** med ett USB-minne. Pi-enheten behöver varken Git eller GitHub-inloggning.

## 4. Installera EVS Cue

Öppna Terminal som vanlig skrivbordsanvändare. Om ZIP-filen finns i Downloads, kör:

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.1-rc.8.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

Vid första installationen väljer och bekräftar du lösenordet för `admin` i Webconfig. Vid uppdatering behålls befintligt lösenord. Installationen lägger till Chromium vid behov, skapar Python-miljön, ställer in USB-behörigheter och startar båda EVS Cue-tjänsterna. Den lägger även till en sudoers-regel för `systemctl reboot` och `systemctl poweroff`, som den fysiska Stream Deck använder.

Välj om Pi-enheten ska starta direkt i HDMI-kiosken. Installationen visar Webconfig-adresserna när programmet svarar. Koppla ur och in USB-kabeln om Stream Deck redan var ansluten. Starta om vid behov för att tillämpa nya USB-gruppbehörigheter.

Verifiera installationen:

```bash
systemctl status evs-cue evs-streamdeck --no-pager
curl -fsS http://127.0.0.1:8080/api/state
```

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
- **Stream Deck configuration** – välj modell i listan. Klicka på en färgförinställning för att lägga till den sist, eller dra en färg till en knapp i förhandsvisningen. Under **Colour order** kan du ändra ordning, välja färg eller skriva ett eget namn. Ett tomt namnfält använder färgens standardnamn. **Clear Names** återställer standardnamnen. Välj **Save configuration** för att spara ändringarna.
- **Monitor title and logo** – ändra rubriken för HDMI och fjärrmonitorn med **Save title**. Spara ett tomt fält för att återställa **EVS Cue**. Välj en PNG- eller JPG-fil och klicka på **Upload logo** för att ersätta NEP-logotypen på HDMI och fjärrmonitorn. **Remove logo** återställer NEP-logotypen.
- **Browser monitor** i vänstermenyn öppnar fjärrmonitorn. **About** visar version, releasedatum och utgivare.

![Pekpanel med knapplayouten för vald Stream Deck-modell](screenshots/webconfig-queue-controls.png)

På den fysiska Stream Deck öppnas **Setup** först. Tryck på **Cue** för att visa köknapparna. I Webconfig väljer du modellen, klickar på **Assign Setup key**, väljer en knapp i förhandsvisningen och sparar. Knappen tar dig tillbaka till Setup. Använd **Assign NEXT key** och **Assign CLEAR key** för att placera knapparna var för sig. Spara för att använda de nya platserna.

![Tilldelning av knappar på Cue-sidan](screenshots/webconfig-assign-controls.png)

Setup visar NEP-logotypen och Pi-enhetens IPv4-adress. Tryck på **Quit Chromium** längst upp till höger för att återgå till skrivbordet. På modeller med två rader visas nedräkningen för Shutdown tillfälligt på den platsen. Håll **Restart** eller **Shutdown** i tre sekunder. Knappen ovanför räknar ned och ett tidigt släpp avbryter. Restart startar om Pi-enheten. Shutdown stänger av den.

## 6. HDMI i kioskläge

Om du hoppade över kioskinställningen vid installationen, öppna Terminal på Pi-enhetens skrivbord och kör:

```bash
cd "$HOME/evs-cue"
bash setup-kiosk.sh
```

Scriptet aktiverar automatisk skrivbordsinloggning, stänger av skärmsläckning och ställer in Chromium så att HDMI-monitorn öppnas i helskärm. Använd ett separat kioskkonto om den lokala policyn kräver det. Starta om när du är redo och kontrollera att monitorn öppnas utan manuell inloggning. Kör `bash kiosk.sh` för att öppna kiosken igen från skrivbordet. Efter uppdatering behöver kiosken öppnas på nytt för att Stream Deck-knappen ska fungera.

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

Uppdatera under ett servicefönster med tom kö. Öppna **About → Version update** i Webconfig och förbered den nyare ZIP-filen. Kör sedan följande kommando på Pi-enheten. Byt ut `TRUSTED_SHA256` mot kontrollsumman från din betrodda kopia av ZIP-filen. Webconfig visar den uppladdade versionen och kontrollsumman så att du kan jämföra dem.

```bash
cd "$HOME/evs-cue"
python3 update_package.py TRUSTED_SHA256
```

Det lokala installationsscriptet verkställer uppdateringen och startar om båda tjänsterna. Du kan också använda ZIP-installationen direkt enligt nedan.

 Kopiera den nyare ZIP-filen till Pi-enheten och använd kommandona i avsnitt 4 med det nya filnamnet. Packa upp till samma katalog och kör `bash install.sh` igen. Sparade inställningar och lösenord finns kvar i `data/`. Eventuella lösenordsinställningar i systemd gäller fortfarande. Ladda om kiosksidan efter installationen.

Vid återställning, använd den senast verifierade ZIP-filen och återställ den matchande säkerhetskopian. Kör installationsscriptet och upprepa acceptanstestet.

### Hämta uppdateringar direkt från GitHub

Skapa en [finkornig GitHub-token](https://github.com/settings/personal-access-tokens/new) med **Sajlor** som resursägare. Välj **evs-cue** under **Only select repositories** och ge **Contents: Read-only**. Spara token på Pi-enheten som samma användare som installerade EVS Cue:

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
