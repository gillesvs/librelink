# LibreLink für Home Assistant

[English](README.md) · [Français](README.fr.md) · **Deutsch**

<img src="docs/images/freestyle-librelink.png" alt="Symbol der FreeStyle LibreLink App" width="88" height="88">

LibreLink zeigt die mit Ihrem LibreLinkUp-Konto geteilten Glukosewerte in Home Assistant an. Die Integration legt pro Patient ein Gerät an, speichert 90 Tage Verlauf für Statistiken und bringt fünf Dashboard-Karten mit.

<img src="docs/images/day-de.png" alt="LibreLink-Karte, Reiter Tag" width="380"> <img src="docs/images/weeks-de.png" alt="LibreLink-Wochenkarte" width="380">

> [!IMPORTANT]
> LibreLink ist ein unabhängiges Projekt und kein Medizinprodukt. Es nutzt eine undokumentierte API, die sich ändern oder wegfallen kann. Treffen Sie keine Therapieentscheidungen anhand dieser Daten und lassen Sie die Alarme der offiziellen App eingeschaltet.

## Konto verbinden

1. Melden Sie sich in der LibreLinkUp-App mit dem Konto an, das dem Patienten **folgt**. Nehmen Sie die Einladung und gegebenenfalls neue Bedingungen an und prüfen Sie, ob Sie Messwerte sehen.
2. Laden Sie **LibreLink** unter Home Assistant **2026.6.0 oder neuer** über HACS herunter und starten Sie neu.
3. Öffnen Sie **Einstellungen → Geräte & Dienste → Integration hinzufügen → LibreLink**. Geben Sie E-Mail-Adresse und Passwort ein und wählen Sie Region (im Zweifel **Global**), Einheit und maximales Alter einer Messung.
4. Sollen keine Namen in Home Assistant erscheinen, aktivieren Sie **Identität der Patienten verbergen** (siehe [Datenschutz](#datenschutz)).

Neu geteilte Patienten erscheinen automatisch. Folgen zwei Konten demselben Patienten, wird nur ein Satz Entitäten angelegt. Über **Neu konfigurieren** an der Integration ändern Sie diese Einstellungen später.

## Dashboard-Karten

Die Karten gehören zur Integration: kein weiterer Download, keine Ressource einzutragen. Laden Sie nach dem Neustart den Browser neu, bearbeiten Sie ein Dashboard, wählen Sie **Karte hinzufügen** und suchen Sie nach **LibreLink**.

| Karte | Typ | Inhalt |
| --- | --- | --- |
| LibreLink | `custom:librelink-card` | Aktuelle Glukose mit den Reitern Tag, Wochen und 14 Tage |
| Kompakt | `custom:librelink-compact-card` | Aktuelle Glukose, Trend und die letzten Stunden |
| Tag | `custom:librelink-day-card` | Letzte 24 Stunden, Zeit im Zielbereich, Mittelwert, Sensoralter |
| Wochen | `custom:librelink-weeks-card` | Vier Wochen im Vergleich und der mittlere Tag gegenüber der Vorwoche |
| 14-Tage-Bericht | `custom:librelink-report-card` | Glukoseprofil, Ziele, geschätzter HbA1c und jeder einzelne Tag |

<img src="docs/images/report-de.png" alt="LibreLink-Karte 14-Tage-Bericht" width="780">

Jede Karte hat einen visuellen Editor. In YAML:

```yaml
type: custom:librelink-card
entity: sensor.camille_glukosewert
title: Camille        # optional
view: day             # optional, nur vollständige Karte: day, weeks oder report
show_sensor: true     # optional, vollständige Karte und Tageskarte
```

Die kompakte Karte kennt außerdem `hours` (1 bis 24, Standard 4). Fahren Sie mit dem Finger oder der Maus über die Kurve oder nutzen Sie die Pfeiltasten, um einen Wert abzulesen. Die Karten folgen Ihrem Theme, Ihrer Einheit und Ihrer Sprache (Englisch, Französisch, Deutsch). Ein Theme kann die Farben über `librelink-very-low-color`, `librelink-low-color`, `librelink-in-range-color`, `librelink-high-color` und `librelink-very-high-color` ändern.

Die Bildschirmfotos zeigen erfundene Daten.

## Widgets auf dem Smartphone

Die Home-Assistant-App kann LibreLink-Entitäten auf dem Startbildschirm anzeigen. Smartphones begrenzen, wie oft Widgets aktualisiert werden: **Zeigen Sie immer die Uhrzeit der Messung an** und verlassen Sie sich für Warnungen nie auf ein Widget.

**Android**, [Template-Widget](https://companion.home-assistant.io/docs/integrations/android-widgets). Ersetzen Sie `camille`:

```jinja
{% set p = 'sensor.camille_' %}
{% set pfeil = {'falling_fast': '↓', 'falling': '↘', 'stable': '→', 'rising': '↗', 'rising_fast': '↑'} %}
<b>{{ states(p ~ 'glukosewert', with_unit=True) if has_value(p ~ 'glukosewert') else '–' }}
{{ pfeil.get(states(p ~ 'glukosetrend'), '') }}</b><br>
{{ as_timestamp(states(p ~ 'letzte_messung'), 0) | timestamp_custom('%H:%M') }}
```

**iPhone und iPad**, [Details- oder Custom-Widget](https://companion.home-assistant.io/docs/integrations/ios-widgets): Wählen Sie die Entitäten für Glukose, Trend und letzte Messung oder fügen Sie die Vorlage oben ohne die Tags `<b>` und `<br>` ein.

## Entitäten

Entitäts-IDs richten sich nach der Sprache von Home Assistant zum Zeitpunkt der Erstellung. Installationen vor 1.6 behalten ihre englischen IDs, etwa `sensor.camille_glucose_measurement`.

**Aktuelle Messung**

| Entität | Inhalt |
| --- | --- |
| Glukosewert | Letzter Wert in Ihrer Einheit |
| Glukosetrend | Schnell fallend, fallend, stabil, steigend oder schnell steigend |
| Trend | Dasselbe als englischer Text, für bestehende Automatisierungen beibehalten |
| Glukosebereich | Sehr niedrig, niedrig, im Zielbereich, hoch oder sehr hoch |
| Änderung in 15 Minuten | Differenz zum Wert vor 15 Minuten |
| Glukose hoch / niedrig | Von LibreLinkUp gelieferte Kennzeichen |
| Alarm gemeldet | LibreLinkUp meldet einen aktiven Glukosealarm |
| Messung veraltet | Die Messung ist älter als Ihre Grenze |
| Letzte Messung / Minuten seit der Messung | Zeitpunkt und Alter der Messung |
| Letzte erfolgreiche Synchronisierung | Letzter erfolgreicher Kontakt zu LibreLinkUp |

Ist eine Messung zu alt, werden Glukose, Trend, Bereich und Kennzeichen nicht verfügbar. Berücksichtigen Sie `unavailable` und `unknown` in Ihren Automatisierungen.

**Statistiken**: Mittelwert und Zeit im Zielbereich über 24 Stunden; Mittelwert, Zeit im, unter und über dem Zielbereich, Variabilität, geschätzter HbA1c (GMI) und erfasste Daten über 14 Tage.

**Einstellungen aus der App des Patienten**: Zielbereich, Schwellen für Niedrig- und Hoch-Alarm, Schwelle für dringend niedrige Werte.

**Sensor**: Alter und voraussichtliches Ende.

**Von Ihnen einzutragen**: Tragedauer des Sensors, Labor-HbA1c und dessen Datum.

**Standardmäßig deaktiviert**: letztes Protokollereignis und App-Version des Patienten.

## So werden die Statistiken berechnet

| Wert | Methode |
| --- | --- |
| Zeit im Zielbereich | Anteil der gemessenen Zeit zwischen 70 und 180 mg/dL (3,9–10,0 mmol/L) |
| Ziele im Bericht | Über 70 % im Zielbereich, unter 4 % unter 70, unter 1 % unter 54, unter 25 % über 180, unter 5 % über 250 mg/dL |
| Variabilität (VK) | Standardabweichung geteilt durch Mittelwert; Ziel höchstens 36 % |
| Geschätzter HbA1c (GMI) | 3,31 + 0,02392 × mittlere Glukose in mg/dL, über 14 Tage |

Bereiche und Ziele stammen aus dem [internationalen Konsens zur Zeit im Zielbereich](https://pmc.ncbi.nlm.nih.gov/articles/PMC6973648). Sie gelten für die meisten Erwachsenen mit Diabetes, nicht aber in der Schwangerschaft, und Ihr Behandlungsteam kann andere festlegen. Die GMI-Formel stammt von [Bergenstal et al., 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6196826/). Der GMI kann vom Labor-HbA1c abweichen und ersetzt ihn nicht: Tragen Sie Ihren Laborwert am Patientengerät ein, um beide im Bericht zu sehen.

Statistiken erscheinen erst, wenn mindestens **70 % der Daten** eines Zeitraums vorliegen. LibreLink beginnt mit den Messwerten, die Home Assistant bereits aufgezeichnet hat (standardmäßig 10 Tage), und den letzten 12 Stunden von LibreLinkUp und speichert danach selbst 90 Tage. Der Wochenvergleich füllt sich daher in den ersten Wochen.

## Datenschutz

Ist **Identität der Patienten verbergen** aktiviert, wählen Sie für jeden Patienten ein Pseudonym. Home Assistant zeigt es in Gerätenamen, Entitäten und Karten an; Patienten-ID, Name und Seriennummer des Sensors verschwinden aus den Attributen. Ein später geteilter Patient erhält einen neutralen Namen wie *Patient 3F2A*, bis Sie unter **Neu konfigurieren** einen wählen.

Bei bestehenden Installationen können Entitäts-IDs noch den Namen enthalten. Aktivieren Sie beim Neukonfigurieren **Entitäts-IDs entsprechend umbenennen**: Home Assistant behält den Verlauf, Dashboards und Automatisierungen müssen Sie jedoch anpassen. Bereits aufgezeichnete Attribute verschwinden, wenn der Recorder sie bereinigt.

E-Mail-Adresse, Passwort und die interne Patienten-ID bleiben im privaten Speicher von Home Assistant, weil die Verbindung sie benötigt. Messwerte und Statistiken verlassen Ihre Installation nie. Karten zeigen nur Patienten, deren Glukose-Entität der Benutzer lesen darf. **Diagnose herunterladen** enthält weder Namen noch Zugangsdaten oder Messwerte und kann daher einer Fehlermeldung beigefügt werden.

Um einen Patienten zu löschen, der keine Messwerte mehr teilt, löschen Sie sein Gerät. Mit dem letzten LibreLink-Konto wird der gesamte von der Integration gespeicherte Verlauf gelöscht.

## Tragedauer und Erinnerung an den Wechsel

Stellen Sie am Patientengerät **Erwartete Tragedauer** auf 14 Tage, 15 Tage oder Benutzerdefiniert. **Voraussichtliches Sensorende** wird dann aus dem Aktivierungsdatum berechnet.

Für eine Erinnerung importieren Sie den [Blueprint](https://github.com/gillesvs/librelink/blob/main/blueprints/automation/replacement-reminder.yaml) unter **Einstellungen → Automatisierungen & Szenen → Blueprints**, erstellen eine Automatisierung und wählen die Entität für das voraussichtliche Ende, die Vorlaufzeit und Ihre Benachrichtigung.

## LibreLinkUp-Version

LibreLink meldet sich als LibreLinkUp **5.0.1** an. Lehnt der Server diese Version ab oder antwortet er unlesbar, wechselt LibreLink selbst zu 4.17.0. Die Diagnose zeigt die verwendete Version. Sitzungen, die nun etwa eine Stunde gelten, werden automatisch erneuert. Verlangt Abbott die Zustimmung zu neuen Bedingungen, erteilen Sie sie in der LibreLinkUp-App: LibreLink stimmt nie für Sie zu.

## Update von 1.5

- Sechs Entitäten hatten in 1.5.0 keinen eigenen Namen. Jetzt haben sie einen. Sehen ihre IDs noch aus wie `sensor.jane_doe_2`, öffnen Sie das Gerät und dann **⋮ → Entitäts-IDs neu erstellen**.
- Die bestehende Entität **Trend** behält ihre englischen Zustände. Nutzen Sie für neue Automatisierungen **Glukosetrend**.

## Fehlerbehebung

| Symptom | Was zu prüfen ist |
| --- | --- |
| Kein Gerät erscheint | **Einstellungen → System → Reparaturen**, dann die Einladung des Patienten in LibreLinkUp annehmen |
| Zugriff verweigert oder Kontoschritt nötig | LibreLinkUp mit demselben Konto öffnen, Bedingungen annehmen, geteilte Messwerte prüfen |
| Region nicht erkannt | Global wählen. Bleibt der Fehler, Region und Meldung melden |
| Synchronisierung läuft, Glukose ändert sich nicht | **Letzte Messung** und **Messung veraltet** vergleichen: LibreLinkUp liefert womöglich noch einen älteren Wert |
| Vorübergehend gesperrt | Zu viele Anmeldungen. LibreLink wartet die von LibreLinkUp verlangte Zeit ab und versucht es erneut |
| Karte fehlt oder „Custom element doesn’t exist“ | Home Assistant neu starten, dann den Cache von Browser oder App leeren |
| Statistiken unbekannt | **Erfasste Daten 14 T** prüfen: 70 % sind nötig |

[Problem melden](https://github.com/gillesvs/librelink/issues) · [Mitwirken](CONTRIBUTING.md)

<a href="https://www.buymeacoffee.com/roan7dxbbb"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me a Coffee" width="174" height="41"></a>

[Dieses Projekt unterstützen](https://www.buymeacoffee.com/roan7dxbbb)
