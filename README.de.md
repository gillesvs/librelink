# LibreLink für Home Assistant

[English](README.md) · [Français](README.fr.md) · **Deutsch**

<img src="docs/images/freestyle-librelink.png" alt="Symbol der FreeStyle LibreLink App" width="88" height="88">

LibreLink zeigt die mit Ihrem LibreLinkUp-Konto geteilten Glukosewerte in Home Assistant an. Die Integration legt pro Patient ein Gerät an, speichert 90 Tage Verlauf für Statistiken und bringt neun Dashboard-Karten mit.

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
| Einnahme | `custom:librelink-entry-card` | Kohlenhydrate und Insulin erfassen, mit Ihrem Verhältnis umgerechnet |
| Verhältnisse | `custom:librelink-ratio-card` | Kohlenhydratverhältnisse nach Tageszeit, für jeden Patienten |
| Aktivität | `custom:librelink-activity-card` | Belastungen, Herzfrequenz und übliche Wirkung auf die Glukose |
| Temperatur | `custom:librelink-temperature-card` | Ungewöhnliche Temperatur und begleitende Anzeichen |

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

## Kohlenhydrate, Insulin und Verhältnisse

<img src="docs/images/intake-de.png" alt="Karte Einnahme" width="300"> <img src="docs/images/ratios-de.png" alt="Karte Verhältnisse" width="300"> <img src="docs/images/history-de.png" alt="Reiter Tag mit Insulin und Kohlenhydraten" width="300">

1. Fügen Sie die Karte **LibreLink Verhältnisse** hinzu, zum Beispiel in einer Ansicht für Einstellungen. Legen Sie für jeden Patienten beliebig viele Zeiträume mit dem **vom Behandlungsteam festgelegten** Wert an. Jeder Zeitraum endet, wenn der nächste beginnt: Die 24 Stunden sind immer abgedeckt. LibreLink schlägt kein Verhältnis vor.
2. Fügen Sie die Karte **LibreLink Einnahme** hinzu. Vorgegeben ist die aktuelle Uhrzeit, die Sie ändern können. Eine spätere Uhrzeit als jetzt bedeutet gestern.
3. Geben Sie Kohlenhydrate oder Insulin ein: Der andere Wert wird mit dem Verhältnis dieser Uhrzeit berechnet. Sie können ihn von Hand korrigieren, der erste Wert ändert sich dann nicht mehr. Sie können auch nur ein Feld ausfüllen.

> [!WARNING]
> Das ist eine reine Umrechnung. Aktuelle Glukose und noch wirkendes Insulin werden nicht berücksichtigt, und es wird keine Dosis empfohlen.

Langzeitinsulin wird allein erfasst. Die Einnahmen erscheinen danach unter der Kurve der Karten Tag und Kompakt sowie als Tageswerte in den Karten Wochen und 14 Tage. Sie werden 90 Tage aufbewahrt.

<a id="health-data"></a>
## Gesundheitsdaten eines Telefons (optional)

LibreLink kann die Glukose mit den Gesundheitsdaten vergleichen, die das Telefon des Patienten an Home Assistant sendet. **Wenn Sie nichts verbinden, bleiben die bisherigen Karten genau wie vorher.**

<img src="docs/images/activity-de.png" alt="Karte Aktivität" width="300"> <img src="docs/images/temperature-de.png" alt="Karte Temperatur" width="300">

**Schritt 1. Daten auf dem Telefon sammeln.** Eine Uhr, ein Armband, ein Thermometer oder eine Gesundheits-App muss die Daten in Apple Health (iPhone) oder Health Connect (Android) schreiben. Prüfen Sie dort, ob Puls oder Schlaf wirklich vorhanden sind.

**Schritt 2. Sensoren in der Home-Assistant-App einschalten**, die auf dem Telefon **des Patienten** mit diesem Home Assistant verbunden ist.

*iPhone*

1. Aktualisieren Sie die Home-Assistant-App und öffnen Sie **Einstellungen → Companion-App → Sensoren → Apple-Health-Sensoren** (*Apple Health Sensors*).
2. Schalten Sie die Sensoren aus der Tabelle unten ein und erlauben Sie den Zugriff, wenn Apple Health danach fragt.
3. Bleibt ein Sensor nicht verfügbar, prüfen Sie in iOS **Einstellungen → Datenschutz & Sicherheit → Health → Home Assistant**.

*Android*

1. Installieren Sie unter Android 13 oder älter zuerst **Health Connect**. Ab Android 14 ist es enthalten.
2. Schalten Sie in Ihrer Gesundheits-App (Samsung Health, Fitbit, Garmin usw.) die Freigabe für Health Connect ein.
3. Öffnen Sie in der Home-Assistant-App **Einstellungen → Companion-App → Sensoren verwalten → Health-Connect-Sensoren** (*Health Connect sensors*). Schalten Sie die Sensoren unten ein und erteilen Sie die Berechtigungen.

| Daten | iPhone-Sensor | Android-Sensor | Verwendung |
| --- | --- | --- | --- |
| Herzfrequenz | Heart Rate | Heart rate | Aktivität |
| Aktive Kalorien heute | Active Energy | **Total** active calories burned | Aktivität, Erkennen von Belastungen |
| Schritte heute | Steps (Apple Health) | Daily steps | Aktivität |
| Trainingsminuten | Exercise Time | nicht verfügbar | Aktivität, Erkennen von Belastungen |
| Schlaf | Sleep Duration | Sleep duration | 14-Tage-Bericht |
| Körpertemperatur | Body Temperature | Body temperature | Temperatur (Thermometer nötig) |
| Ruhepuls, Atemfrequenz, Variabilität, Blutsauerstoff | Resting Heart Rate, Respiratory Rate, Heart Rate Variability, Blood Oxygen | Resting heart rate, Respiratory rate, Heart rate variability, Oxygen saturation | Temperatur |

Die Namen der Sensoren können je nach Version und Sprache der App leicht abweichen.

**Schritt 3. Telefon mit LibreLink verbinden.**

1. Öffnen Sie **Einstellungen → Geräte & Dienste → LibreLink → Konfigurieren**.
2. Wählen Sie den Patienten und dann das Telefon. LibreLink findet die Sensoren.
3. Prüfen Sie die Liste und bestätigen Sie. Jeder Sensor lässt sich ersetzen, zum Beispiel durch ein vernetztes Thermometer.

Danach läuft die Erfassung automatisch und beginnt mit dem, was Home Assistant bereits aufgezeichnet hat (standardmäßig 10 Tage). Fügen Sie die Karten **LibreLink Aktivität** und **LibreLink Temperatur** zu Ihrem Dashboard hinzu. Der Schlaf erscheint von selbst im 14-Tage-Bericht.

<img src="docs/images/sleep-de.png" alt="14-Tage-Bericht mit Schlaf" width="780">

**Wie oft?** Ein Android-Telefon sendet seine Sensoren etwa alle 15 Minuten. Ein iPhone sendet sie, wenn Apple Health neue Daten erhält, kann sie aber im gesperrten Zustand nicht lesen. Werte können deshalb später eintreffen.

**Wie entstehen die Ergebnisse?**

- **Belastungen.** Die Home-Assistant-App sendet keine Trainingseinheiten. LibreLink erkennt eine Belastung von mindestens 20 Minuten ab 4 verbrauchten kcal pro Minute, an den Trainingsminuten von Apple Health oder an einem Puls 45 bpm über dem Ruhepuls. Auch kräftige Hausarbeit kann also zählen. Die übliche Wirkung erscheint nach 5 Belastungen.
- **Schlaf.** Eine Nacht zählt für den Tag des Aufwachens. Der Vergleich über 14 Tage braucht mindestens 3 Nächte unter 6 h 30 und 3 längere. Er zeigt einen Zusammenhang, keine Ursache.
- **Ungewöhnliche Werte.** Jedes Anzeichen wird nach 7 Tagen mit Daten mit dem eigenen Median aus 28 Tagen verglichen. Bis dahin gilt für die Temperatur ein allgemeiner Richtwert von 36,1 bis 37,2 °C. Die Karte stellt keine Diagnose.

**Zum Beenden** öffnen Sie erneut **Konfigurieren**, lassen das Telefon leer und leeren alle Felder. Die von LibreLink gesammelten Daten werden gelöscht.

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

E-Mail-Adresse, Passwort und die interne Patienten-ID bleiben im privaten Speicher von Home Assistant, weil die Verbindung sie benötigt. Messwerte und Statistiken verlassen Ihre Installation nie. Karten zeigen nur Patienten, deren Glukose-Entität der Benutzer lesen darf. **Diagnose herunterladen** enthält weder Namen noch Zugangsdaten oder Messwerte und kann daher einer Fehlermeldung beigefügt werden. Auch Einnahmen und Gesundheitsdaten verlassen Ihre Installation nicht. Gesundheitsdaten werden 42 Tage aufbewahrt, und nur für die Sensoren, die Sie gewählt haben.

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
| Kein Gesundheitssensor auf diesem Telefon | Schalten Sie die Sensoren zuerst in der Home-Assistant-App ein und prüfen Sie, ob sie in Home Assistant einen Wert haben |
| Gesundheitsdaten fehlen oder kommen spät | Öffnen Sie die Home-Assistant-App auf dem entsperrten Telefon des Patienten. Prüfen Sie, ob die Uhr synchronisiert ist |
| Statistiken unbekannt | **Erfasste Daten 14 T** prüfen: 70 % sind nötig |

[Problem melden](https://github.com/gillesvs/librelink/issues) · [Mitwirken](CONTRIBUTING.md)

<a href="https://www.buymeacoffee.com/roan7dxbbb"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me a Coffee" width="174" height="41"></a>

[Dieses Projekt unterstützen](https://www.buymeacoffee.com/roan7dxbbb)
