# EVS Cue – installationsguide

[Svenska](INSTALLATION.md) · [English](INSTALLATION.en.md)

Guiden gäller **v0.1-rc.1** på Raspberry Pi OS Desktop (64-bit). Den här versionskandidaten är avsedd för hårdvarutest före den slutliga v0.1-versionen.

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

Kopiera `evs-cue-v0.1-rc.1.zip` till Pi-enheten, exempelvis till katalogen **Downloads** med ett USB-minne. Pi-enheten behöver varken Git eller GitHub-inloggning.

## 4. Installera EVS Cue

Öppna Terminal som vanlig skrivbordsanvändare. Om ZIP-filen finns i Downloads, kör:

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.1-rc.1.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

Vid första installationen väljer och bekräftar du lösenordet för `admin` i Webconfig. Vid uppdatering behålls befintligt lösenord. Installationen lägger till Chromium vid behov, skapar Python-miljön, ställer in USB-behörigheter och startar båda EVS Cue-tjänsterna. Den lägger även till en sudoers-regel för `systemctl reboot` och `systemctl poweroff`, som den fysiska Stream Deck använder.

Välj om HDMI-kiosken ska starta automatiskt när användaren loggar in. Installationen visar Webconfig-adresserna när programmet svarar. Koppla ur och in USB-kabeln om Stream Deck redan var ansluten. Starta om vid behov för att tillämpa nya USB-gruppbehörigheter.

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

![Webconfig med köstyrning, färginställningar, Stream Deck och logotypuppladdning](screenshots/webconfig-overview.png)

- **Queue controls** – en färgknapp lägger till en cue sist i kön. **NEXT** tar bort den äldsta och **CLEAR** tömmer kön. HDMI och fjärrmonitorn visar de första sju, medan räknaren visar hela kön.
- **Stream Deck configuration** – välj modell i listan. Klicka på en färgförinställning för att lägga till den sist, eller dra en färg till en knapp i förhandsvisningen. Under **Colour order** kan du ändra ordning, välja färg eller skriva ett eget namn. Ett tomt namnfält använder färgens standardnamn. **Clear Names** återställer standardnamnen. Välj **Save configuration** för att spara ändringarna.
- **Monitor logo** – välj en PNG och klicka på **Upload PNG** för att ersätta NEP-logotypen på HDMI och fjärrmonitorn. **Remove logo** återställer NEP-logotypen.
- **Browser monitor** i vänstermenyn öppnar fjärrmonitorn. **About** visar version, releasedatum och utgivare.

På den fysiska Stream Deck öppnas **Setup** först. Tryck på **Cue** för att visa köknapparna. I Webconfig väljer du modellen, klickar på **Assign Setup key**, väljer en knapp i förhandsvisningen och sparar. Knappen tar dig tillbaka till Setup. **NEXT** och **CLEAR** har fasta platser längst ned till höger.

![Tilldelning av Setup-knappen på Cue-sidan i Webconfig](screenshots/webconfig-assign-setup.png)

Setup visar NEP-logotypen och Pi-enhetens IPv4-adress. Håll **Restart** eller **Shutdown** i tre sekunder. Knappen ovanför räknar ned och ett tidigt släpp avbryter. Restart startar om Pi-enheten. Shutdown stänger av den.

## 6. HDMI i kiosk-läge

Testa från terminalen i den lokala grafiska sessionen:

```bash
cd "$HOME/evs-cue"
bash kiosk.sh
```

För automatisk start, aktivera desktop auto-login om det är tillåtet enligt lokal säkerhetspolicy. På skrivbord som stöder XDG-autostart:

```bash
mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/evs-cue.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=EVS Cue
Exec=/bin/bash $HOME/evs-cue/kiosk.sh
Terminal=false
EOF
```

På labwc eller annan miljö som inte använder XDG-autostart, konfigurera motsvarande compositor-autostart enligt OS-versionen. Kontrollera efter omstart att Chromium öppnar monitorvyn i helskärm. Installationen kan skapa XDG-autostartfilen om du svarar ja. En befintlig fil behålls. Aktivera automatisk skrivbordsinloggning om kiosken ska öppnas direkt efter omstart och den lokala policyn tillåter det.

## 7. Acceptanstest före produktion

- [ ] Båda systemd-tjänsterna är aktiva efter kallstart.
- [ ] HDMI visar rätt upplösning och hela titelraden samt sju balkar.
- [ ] Tre olika färgknappar ger rätt färger och namn i rätt ordning.
- [ ] NEXT tar bort äldsta cue; CLEAR tömmer hela kön.
- [ ] Fler än sju cues ger korrekt totalräknare och FIFO-beteende.
- [ ] Fjärrmonitor och HDMI visar samma kö.
- [ ] Ändrade färger och PNG-logotyp överlever omstart.
- [ ] Logotypbyte visas på alla redan öppna monitorer utan att sidan laddas om.
- [ ] Stream Deck öppnar Setup efter kallstart och USB-återanslutning. IP-adressen visas och du kan växla mellan Setup och Cue.
- [ ] Flytta Setup-knappen i Webconfig och spara. Kontrollera att den fysiska knappen får samma plats.
- [ ] Testa strömknapparna på en Pi utanför produktion. Släpp tidigt för att avbryta och håll sedan i tre sekunder för att verifiera omstart och avstängning.
- [ ] Kiosk startar automatiskt efter omstart.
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

Uppdatera under ett servicefönster med tom kö. Kopiera den nyare ZIP-filen till Pi-enheten och använd kommandona i avsnitt 4 med det nya filnamnet. Packa upp till samma katalog och kör `bash install.sh` igen. Sparade inställningar och lösenord finns kvar i `data/`. Eventuella lösenordsinställningar i systemd gäller fortfarande. Ladda om kiosksidan efter installationen.

Vid återställning, använd den senast verifierade ZIP-filen och återställ den matchande säkerhetskopian. Kör installationsscriptet och upprepa acceptanstestet.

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
