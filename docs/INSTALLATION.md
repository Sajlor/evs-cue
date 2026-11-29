# EVS Cue – installationsguide

[Svenska](INSTALLATION.md) · [English](INSTALLATION.en.md)

Gäller utvecklingsversion v0.1. Guiden är avsedd för Raspberry Pi i broadcastmiljö. Hårdvaran och installationsscriptet är ännu inte verifierade i praktisk drift.

## 1. Rekommenderad utrustning

- Raspberry Pi 4 eller 5, gärna 4 GB RAM.
- Officiell nätadapter, lämplig kylning och microSD på minst 32 GB (eller SSD).
- Raspberry Pi OS Desktop, 64-bit.
- HDMI-skärm, helst 1920 × 1080 vid 50 eller 60 Hz beroende på bildkedjan.
- USB-ansluten Elgato Stream Deck med fysiska bildknappar. Standardmodellen med 15 knappar rekommenderas. Exakt modellkompatibilitet måste testas.
- Trådbundet Ethernet och DHCP-reservation eller statisk IP enligt nätverksplan.

## 2. Förbered operativsystemet

Installera Raspberry Pi OS Desktop med Raspberry Pi Imager. Skapa en vanlig användare, konfigurera nätverk och aktivera SSH vid behov. Använd inte root som normal användare.

Öppna terminalen:

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y git curl
command -v chromium || command -v chromium-browser
```

Om Chromium saknas, installera paketet för din OS-version (normalt `sudo apt install chromium`). Ställ in önskad HDMI-upplösning och stäng av skärmsläckning i skrivbordets inställningar.

## 3. Åtkomst till privat GitHub-repository

Använd en SSH-nyckel, helst en skrivskyddad deploy key för just EVS Cue på produktionsenheten.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/evs-cue -C evs-cue-pi
cat ~/.ssh/evs-cue.pub
```

Lägg den publika nyckeln i repositoryts Settings → Deploy keys → Add deploy key. Lämna skrivbehörighet avstängd. Dela aldrig den privata nyckeln. Verifiera GitHubs SSH-värdnyckel mot GitHubs officiella dokumentation vid första anslutningen.

```bash
GIT_SSH_COMMAND="ssh -i $HOME/.ssh/evs-cue -o IdentitiesOnly=yes" git clone git@github.com:Sajlor/evs-cue.git "$HOME/evs-cue"
cd "$HOME/evs-cue"
git config core.sshCommand "ssh -i $HOME/.ssh/evs-cue -o IdentitiesOnly=yes"
```

## 4. Installera EVS Cue

Kör som vanlig skrivbordsanvändare:

```bash
cd "$HOME/evs-cue"
bash install.sh
sudo reboot
```

Scriptet skapar en Python-miljö, installerar beroenden, konfigurerar USB-behörigheter och aktiverar systemd-tjänsterna evs-cue och evs-streamdeck. Installationen lägger också till en sudoers-regel för de två strömkommandon som Stream Deck-tjänsten använder, `systemctl reboot` och `systemctl poweroff`. Anslut Stream Deck och koppla vid behov ur och in USB-kabeln efter omstart.

Verifiera:

```bash
systemctl status evs-cue evs-streamdeck --no-pager
curl -fsS http://127.0.0.1:8080/api/state
hostname -I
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

På labwc eller annan miljö som inte använder XDG-autostart, konfigurera motsvarande compositor-autostart enligt OS-versionen. Kontrollera efter omstart att Chromium öppnar monitorvyn i helskärm. HDMI-kioskstart är inte automatiskt konfigurerad av install.sh.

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

Webconfig och skrivande API-anrop kräver HTTP Basic-inloggning med användarnamn admin och initialt lösenord som meddelats separat. Monitor och läsande API är öppna. Lokala Stream Deck-kökommandon är undantagna. HTTP saknar TLS. Använd ett isolerat produktions-VLAN och begränsa åtkomsten med brandvägg/ACL. Exponera aldrig porten mot Internet. Använd inte delade eller oskyddade nät.

Loggar:

```bash
journalctl -u evs-cue -u evs-streamdeck -n 100 --no-pager
journalctl -u evs-streamdeck -f
```

Om Stream Deck inte hittas: kontrollera USB-kabel, ström, udev-regler och gruppmedlemskap (`id`). Om webben inte svarar: kontrollera tjänsten, IP och port 8080. Om HDMI inte fungerar: testa Chromium i den lokala skrivbordssessionen.

## 9. Backup och uppdatering

Spara katalogen data/ (konfiguration och logotyp) separat. Den är avsiktligt undantagen från Git. Dokumentera aktuell version:

```bash
cd "$HOME/evs-cue"
git rev-parse HEAD
```

Uppdatera endast under servicefönster och med tom kö. Spara aktuell commit och backup innan uppdatering:

```bash
git pull --ff-only
.venv/bin/pip install -r requirements.txt
sudo systemctl restart evs-cue evs-streamdeck
```

Uppdatera även kioskwebbläsaren genom att ladda om sidan. Kör `bash install.sh` på nytt när versionen ändrar systemtjänster, USB-regler eller strömbehörigheter. Kör det även första gången du uppgraderar till versionen med Setup-sidan. Vid fel, återgå till tidigare verifierad commit, återställ kompatibla beroenden och data vid behov, starta om tjänsterna och upprepa acceptanstestet.

Se även [README](../README.md).

## Webconfig authentication / Lösenord
Username / Användarnamn: `admin`. Change the initial password using `sudo systemctl edit evs-cue` and add:
```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```
Then run `sudo systemctl daemon-reload` and `sudo systemctl restart evs-cue evs-streamdeck`. Basic authentication is not encrypted over HTTP. Do not expose the service to untrusted networks. Authentication and local Stream Deck operation require acceptance testing.
