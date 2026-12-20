# EVS Cue für Raspberry Pi – Installation und Betrieb

[Svenska](RASPBERRY-PI-INSTALLATION.md) · [English](RASPBERRY-PI-INSTALLATION.en.md) · [Deutsch](RASPBERRY-PI-INSTALLATION.de.md)

Diese Anleitung gilt für **v0.9** auf Raspberry Pi OS Desktop (64 Bit). Führen Sie vor dem ersten Produktionseinsatz die Tests in Abschnitt 7 auf dem vorgesehenen Gerät durch.

## 1. Empfohlene Ausstattung

- Raspberry Pi 4 oder 5, möglichst mit 4 GB RAM
- Originalnetzteil, geeignete Kühlung und eine microSD-Karte mit mindestens 32 GB oder eine SSD
- Raspberry Pi OS Desktop (64 Bit)
- HDMI-Bildschirm, idealerweise mit 1920 × 1080 Pixeln bei 50 oder 60 Hz, passend zur Videokette
- Elgato Stream Deck mit USB-Anschluss und physischen Displaytasten. Empfohlen wird das Standardmodell mit 15 Tasten. Prüfen Sie die Kompatibilität Ihres Modells.
- Ethernet per Kabel mit DHCP-Reservierung oder fester IP-Adresse gemäß Netzwerkplan

## 2. Raspberry Pi vorbereiten

Falls das Betriebssystem bereits installiert ist, überspringen Sie das Schreiben des Images. Andernfalls wählen Sie im Raspberry Pi Imager Ihr Pi-Modell, **Raspberry Pi OS (64-bit)** mit Desktop und die microSD-Karte oder SSD als Ziel. Schreiben Sie das Image.

Starten Sie den Pi und melden Sie sich mit dem Konto an, unter dem EVS Cue laufen soll. Schließen Sie den HDMI-Bildschirm und das Stream Deck an. Stellen Sie über Ethernet oder WLAN eine Internetverbindung her, damit das Installationsprogramm die benötigten Pakete herunterladen kann.

## 3. ZIP-Datei kopieren und entpacken

1. Laden Sie am Computer `evs-cue-v0.9.zip` aus dem [GitHub-Release v0.9](https://github.com/Sajlor/evs-cue/releases/tag/v0.9) herunter. Kopieren Sie die Datei auf einen USB-Stick und stecken Sie ihn in den Pi.
2. Öffnen Sie über die Taskleiste den Dateimanager. Wählen Sie links den USB-Stick aus. Klicken Sie mit der rechten Maustaste auf die ZIP-Datei und wählen Sie **Kopieren**. Öffnen Sie **Downloads** und wählen Sie **Einfügen**.
3. Öffnen Sie die ZIP-Datei per Doppelklick in der Archivverwaltung. Wählen Sie **Entpacken** und als Ziel Ihren persönlichen Ordner (**Home**). Entpacken Sie alle Dateien. Lassen Sie die Option zum Erstellen eines zusätzlichen Unterordners deaktiviert. Das Archiv enthält bereits den Ordner `evs-cue`.
4. Öffnen Sie **Home → evs-cue**. Dort müssen `install.sh`, `kiosk.sh` und `setup-kiosk.sh` direkt sichtbar sein. Belassen Sie den Ordner an dieser Stelle, damit die Startpfade gültig bleiben.

Für diese Installation benötigen Sie auf dem Pi weder Git noch GitHub-Zugangsdaten.

## 4. Installation vom Desktop aus starten

1. Doppelklicken Sie in **Home → evs-cue** auf `install.sh` und wählen Sie **Im Terminal ausführen** (**Execute in Terminal**). Folgen Sie den Anweisungen im neuen Fenster.
2. Legen Sie das Webconfig-Passwort für `admin` fest und bestätigen Sie es. Falls der Pi zur Freigabe der Installation nach dem Passwort Ihres Desktop-Kontos fragt, geben Sie dieses ein. Passworteingaben bleiben unsichtbar.
3. Soll der Pi direkt im HDMI-Kioskmodus starten, geben Sie **y** ein und drücken Sie die Eingabetaste. Dadurch wird die automatische Desktop-Anmeldung aktiviert und die Bildschirmabschaltung deaktiviert. Andernfalls übernehmen Sie **No**.
4. Öffnen Sie auf dem Pi in Chromium `http://localhost:8080/config`. Melden Sie sich als `admin` mit dem neuen Webconfig-Passwort an. Vergleichen Sie die Version unter **About** mit der Paketversion.
5. Bei aktiviertem Kioskmodus starten Sie den Pi über das Desktop-Menü neu. Prüfen Sie, ob die HDMI-Anzeige im Vollbild erscheint und das Stream Deck **Setup** mit der IP-Adresse des Pi anzeigt. Falls das bereits angeschlossene Deck fehlt, ziehen Sie das USB-Kabel ab und stecken Sie es wieder ein.

Das Installationsprogramm richtet bei Bedarf Chromium sowie die Python-Umgebung, den USB-Zugriff und beide EVS-Cue-Dienste ein. Das Desktop-Konto erhält die Berechtigung, den Pi über das Stream Deck neu zu starten und herunterzufahren.

**Falls sich ein Texteditor öffnet**, schließen Sie ihn. Klicken Sie mit der rechten Maustaste auf `install.sh` und erlauben Sie unter **Eigenschaften → Berechtigungen** dem Eigentümer die Ausführung. Falls der Dateimanager ausführbare Dateien ohne Nachfrage startet, deaktivieren Sie diese Option unter **Bearbeiten → Einstellungen**. Dann können Sie **Im Terminal ausführen** auswählen.

<details>
<summary>Alternative Installation im Terminal</summary>

Wenn die ZIP-Datei in Downloads liegt, führen Sie folgende Befehle aus.

```bash
unzip -o "$HOME/Downloads/evs-cue-v0.9.zip" -d "$HOME"
cd "$HOME/evs-cue"
bash install.sh
```

</details>

## 5. Webconfig und Monitor

Ersetzen Sie `PI-IP` durch die IP-Adresse des Pi.

| Adresse | Funktion |
| --- | --- |
| `http://PI-IP:8080/config` | EVS Cue konfigurieren und Warteschlange bedienen |
| `http://PI-IP:8080/monitor` | Monitor im Browser eines anderen Geräts |
| `http://PI-IP:8080/` | HDMI-Anzeige |
| `http://PI-IP:8080/api/state` | Aktueller Zustand im JSON-Format |

Melden Sie sich in **Webconfig** als `admin` an. Die Bildschirmfotos zeigen Beispieldaten.

![Webconfig mit Farbeinstellungen, Stream-Deck-Vorschau und Logo-Upload](screenshots/webconfig-overview.png)

### Warteschlange bedienen

Öffnen Sie in der Seitenleiste **Queue controls**. Das Touchpanel nutzt die gesamte Breite. Wählen Sie das Deck-Modell aus, um dessen Tastenanzahl und gespeicherte Belegung zu übernehmen.

- Eine Farbtaste fügt einen Cue am Ende der Warteschlange hinzu.
- **NEXT** (Vorwärtssymbol) entfernt den ältesten Cue.
- **CLEAR** (Papierkorb) leert die gesamte Warteschlange.
- **Setup** führt zurück zu Webconfig.

HDMI und Browser zeigen die ersten sieben Cues an. Der Zähler erfasst alle Cues.

![Touchpanel mit der Tastenbelegung des gewählten Modells](screenshots/webconfig-queue-controls.png)

### Farben und Anzeige einrichten

Wählen Sie unter **Stream Deck configuration** Ihr Modell. Klicken Sie auf eine Farbvorgabe oder ziehen Sie sie auf die gewünschte Taste in der Vorschau. Freie Tasten bleiben leer. Ziehen Sie eine belegte Farbtaste auf eine andere, um die Farben zu tauschen.

Unter **Colour order** können Sie die Reihenfolge ändern, Farben auswählen und eigene Namen eingeben. Ein leeres Feld übernimmt den Standardnamen. **Clear Names** stellt alle Standardnamen wieder her. Übernehmen Sie die Änderungen mit **Save configuration**.

Unter **Monitor title and logo** speichern Sie die Überschrift für HDMI und Browser mit **Save title**. Ein leerer Titel stellt **EVS Cue** wieder her. Wählen Sie eine PNG- oder JPG-Datei und klicken Sie auf **Upload logo**, um das NEP-Logo zu ersetzen. **Remove logo** stellt das NEP-Logo wieder her.

**Browser monitor** öffnet die Fernanzeige. **About** zeigt Version, Veröffentlichungsdatum und Herausgeber.

### Stream Deck bedienen

Das Deck startet auf **Setup**. Drücken Sie **Cue**, um die Warteschlange zu bedienen. Um die Rückkehrtaste zu verschieben, wählen Sie in Webconfig Ihr Modell und dann **Assign Setup key**. Klicken Sie in der Vorschau auf die gewünschte Taste. Mit **Assign NEXT key** und **Assign CLEAR key** platzieren Sie die beiden anderen Funktionen unabhängig voneinander. Speichern Sie die Belegung.

![Funktionstasten für die Cue-Seite zuweisen](screenshots/webconfig-assign-controls.png)

**Setup** zeigt das NEP-Logo und die IPv4-Adresse des Pi. **Quit Chromium** oben rechts führt zum Desktop zurück. Halten Sie **Restart** zum Neustarten oder **Shutdown** zum Herunterfahren drei Sekunden lang gedrückt. Die Taste darüber zeigt den Countdown. Vorzeitiges Loslassen bricht den Vorgang ab. Bei zweireihigen Decks ersetzt der Shutdown-Countdown vorübergehend **Quit Chromium**.

## 6. HDMI-Kioskmodus

Falls Sie die Einrichtung bei der Installation übersprungen haben, öffnen Sie **Home → evs-cue** im Dateimanager. Doppelklicken Sie auf `setup-kiosk.sh` und wählen Sie **Im Terminal ausführen**. Das Skript aktiviert die automatische Desktop-Anmeldung, deaktiviert die Bildschirmabschaltung und richtet Chromium für die HDMI-Anzeige im Vollbild ein. Starten Sie den Pi über das Desktop-Menü neu und prüfen Sie, ob der Kiosk ohne manuelle Anmeldung startet.

Für die laufende Sitzung doppelklicken Sie im selben Ordner auf `kiosk.sh` und wählen **Im Terminal ausführen**. Mit **Quit Chromium** auf der Seite **Setup** des Stream Decks gelangen Sie zurück zum Desktop. Starten Sie nach einem Update den Kiosk einmal neu, damit diese Taste funktioniert.

## 7. Abnahme vor dem Produktionseinsatz

- [ ] Nach einem Kaltstart sind beide systemd-Dienste aktiv.
- [ ] Bei der vorgesehenen Auflösung sind die gesamte Kopfzeile und sieben Cue-Zeilen auf dem HDMI-Bildschirm sichtbar.
- [ ] Drei verschiedene Farbtasten erzeugen die erwarteten Cues in der richtigen Reihenfolge.
- [ ] **NEXT** entfernt den ältesten Cue und **CLEAR** leert die Warteschlange.
- [ ] Auch bei mehr als sieben Cues stimmen Gesamtzahl und Reihenfolge.
- [ ] Browser und HDMI zeigen dieselbe Warteschlange.
- [ ] Gespeicherte Farben und ein hochgeladenes PNG- oder JPEG-Logo bleiben nach einem Neustart erhalten.
- [ ] Nach dem Austausch der PNG-Datei erscheint das neue Logo auch auf bereits geöffneten Anzeigen.
- [ ] Nach einem Kaltstart und nach erneutem USB-Anschluss erscheint **Setup**. Prüfen Sie die IP-Adresse und den Wechsel zwischen **Setup** und **Cue**.
- [ ] Verschieben Sie die **Setup**-Taste in Webconfig und speichern Sie die Änderung. Prüfen Sie die Position am Deck.
- [ ] Testen Sie **Restart** und **Shutdown** auf einem Pi außerhalb des Produktionsbetriebs. Lassen Sie zunächst vorzeitig los, um abzubrechen. Halten Sie dann die jeweilige Taste drei Sekunden lang gedrückt und prüfen Sie die Funktion.
- [ ] Der Kiosk startet nach einem Neustart automatisch. **Quit Chromium** unter **Setup** öffnet den Desktop.
- [ ] Prüfen Sie das Verhalten bei Netzwerkausfall und nach Wiederherstellung der Verbindung.
- [ ] Latenz und Stabilität erfüllen unter realistischer Last die Anforderungen.

**Beim Neustart des Backends gehen alle Cues verloren.** Die Warteschlange liegt im Arbeitsspeicher. Der Monitor fragt den Zustand alle 250 ms ab.

## 8. Sicherheit und Betrieb

Webconfig und schreibende API-Zugriffe erfordern HTTP-Basisauthentifizierung mit `admin` und dem bei der Installation festgelegten Passwort. Monitor und lesende API-Zugriffe sind ohne Anmeldung erreichbar. Der lokale Stream-Deck-Dienst kann die Warteschlange ohne Passwort bedienen. HTTP überträgt die Daten unverschlüsselt. Verwenden Sie ein isoliertes Produktions-VLAN und beschränken Sie den Zugriff auf Port 8080 per Firewall oder Zugriffsliste (ACL).

Der erste Befehl zeigt die letzten 100 Protokolleinträge beider Dienste. Der zweite zeigt fortlaufend die Meldungen des Stream-Deck-Dienstes.

```bash
journalctl -u evs-cue -u evs-streamdeck -n 100 --no-pager
journalctl -u evs-streamdeck -f
```

- **Stream Deck fehlt** – Prüfen Sie USB-Kabel, Stromversorgung, udev-Regeln und mit `id` die Gruppenzugehörigkeit.
- **Webconfig nicht erreichbar** – Prüfen Sie Dienststatus, IP-Adresse und Port 8080.
- **HDMI-Anzeige gestört** – Testen Sie Chromium in der lokalen Desktop-Sitzung.

## 9. Datensicherung und Updates

Sichern Sie vor jedem Update `$HOME/evs-cue/data/`. Der Ordner enthält Farben, Positionen der Setup-Taste, das hochgeladene Logo und die vom Installationsprogramm verwaltete Passwortdatei. Schützen Sie die Sicherung vor unbefugtem Zugriff. Planen Sie ein Wartungsfenster mit leerer Warteschlange ein.

### Update über den Desktop

Kopieren Sie die neue ZIP-Datei nach **Downloads** und wiederholen Sie die Schritte aus Abschnitt 3 und 4. Entpacken Sie das Archiv wieder nach **Home**, damit der Inhalt in den vorhandenen Ordner `evs-cue` gelangt. Erlauben Sie das Ersetzen gleichnamiger Programmdateien. Behalten Sie den Ordner `data` bei und starten Sie die neu entpackte Datei `install.sh` im Dateimanager. Einstellungen und Passwort bleiben in `data/` erhalten. Abweichende Passworteinstellungen in systemd bleiben wirksam. Laden Sie den Kiosk anschließend neu.

### In Webconfig vorbereitetes Update installieren

Stellen Sie unter **About → Version update** die neue ZIP-Datei bereit. Vergleichen Sie Version und Prüfsumme in Webconfig mit Ihrer vertrauenswürdigen Kopie. Ersetzen Sie im folgenden Befehl `TRUSTED_SHA256` durch die SHA-256-Prüfsumme dieser Kopie und führen Sie die Befehle auf dem Pi aus.

```bash
cd "$HOME/evs-cue"
python3 update_package.py TRUSTED_SHA256
```

Das lokale Installationsprogramm übernimmt das Update und startet beide Dienste neu.

Für die Rückkehr zur vorherigen Version verwenden Sie die zuvor geprüfte ZIP-Datei und stellen die dazugehörige Datensicherung wieder her. Starten Sie das Installationsprogramm und wiederholen Sie die Abnahmetests.

### Updates direkt von GitHub herunterladen

Für veröffentlichte Versionen aus dem öffentlichen Repository benötigen Sie kein Token. Bei einem privaten Repository erstellen Sie ein [GitHub-Token mit gezielten Berechtigungen](https://github.com/settings/personal-access-tokens/new). Wählen Sie als **Resource owner** den Eintrag **Sajlor** und unter **Only select repositories** das Repository **evs-cue**. Vergeben Sie für **Contents** die Berechtigung **Read-only**.

Melden Sie sich auf dem Pi mit dem Konto an, das EVS Cue installiert hat. Legen Sie die private Tokendatei mit den folgenden Befehlen an und speichern Sie das Token im Editor. Der Befehl `install` leert eine bereits vorhandene Datei.

```bash
cd "$HOME/evs-cue"
install -m 600 /dev/null data/github-release-token
nano data/github-release-token
```

Wählen Sie unter **About → Version update** die Option **Download from GitHub**. Lassen Sie das Tag-Feld für die neueste veröffentlichte Version leer oder geben Sie das genaue Tag einer bestimmten Version oder Vorabversion ein. Das Release muss eine Datei namens `evs-cue-<tag>.zip` enthalten. Webconfig prüft vor der Bereitstellung die von GitHub angegebene Prüfsumme. Installieren Sie das Update wie oben beschrieben im Terminal des Pi. Schützen Sie Sicherungen von `data/`, da sie das Token enthalten können.

## Webconfig-Passwort überschreiben

Führen Sie `sudo systemctl edit evs-cue` aus. Fügen Sie die folgenden Zeilen ein und ersetzen Sie den Platzhalter durch ein starkes Passwort.

```ini
[Service]
Environment="EVS_CONFIG_PASSWORD=REPLACE_WITH_STRONG_PASSWORD"
```

Übernehmen Sie die Änderung bei leerer Warteschlange.

```bash
sudo systemctl daemon-reload
sudo systemctl restart evs-cue evs-streamdeck
```

Zurück zur [Projektübersicht](../README.md).
