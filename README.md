# LibreLink for Home Assistant

**English** · [Français](README.fr.md) · [Deutsch](README.de.md)

<img src="docs/images/freestyle-librelink.png" alt="FreeStyle LibreLink app icon" width="88" height="88">

LibreLink brings the glucose readings shared with your LibreLinkUp account into Home Assistant. It creates one device per patient, keeps 90 days of history for statistics, and includes five dashboard cards.

<img src="docs/images/day-en.png" alt="LibreLink card, Day tab" width="380"> <img src="docs/images/weeks-en.png" alt="LibreLink weeks card" width="380">

> [!IMPORTANT]
> LibreLink is an independent project, not a medical device, and it uses an undocumented API that can change or stop. Do not make treatment decisions from it. Keep the alarms of the official app switched on.

## Connect your account

1. In the LibreLinkUp app, sign in with the account that **follows** the patient. Accept the invitation and any terms, and check that you can see readings.
2. On Home Assistant **2026.6.0 or later**, download **LibreLink** from HACS and restart.
3. Go to **Settings → Devices & services → Add integration → LibreLink**. Enter the email and password, and choose the region (**Global** if unsure), the unit and the maximum reading age.
4. To keep names out of Home Assistant, turn on **Hide patient identity** (see [Privacy](#privacy)).

Newly shared patients appear automatically. If two accounts follow the same patient, only one set of entities is created. Use **Reconfigure** on the integration to change any of these settings later.

## Dashboard cards

The cards come with the integration: there is nothing else to download and no resource to declare. After the restart, reload your browser, edit a dashboard, choose **Add card** and search for **LibreLink**.

| Card | Type | Shows |
| --- | --- | --- |
| LibreLink | `custom:librelink-card` | Current glucose with Day, Weeks and 14-day tabs |
| Compact | `custom:librelink-compact-card` | Current glucose, trend and the last hours |
| Day | `custom:librelink-day-card` | Last 24 hours, time in range, average, sensor age |
| Weeks | `custom:librelink-weeks-card` | Four weeks compared, and the median day against the week before |
| 14-day report | `custom:librelink-report-card` | Glucose profile, targets, estimated HbA1c and each day |

<img src="docs/images/report-en.png" alt="LibreLink 14-day report card" width="780">

Every card has a visual editor. In YAML:

```yaml
type: custom:librelink-card
entity: sensor.camille_glucose_measurement
title: Camille        # optional
view: day             # optional, full card only: day, weeks or report
show_sensor: true     # optional, full and day cards
```

The compact card also accepts `hours` (1 to 24, default 4). Move a finger or the mouse over the curve, or use the arrow keys, to read a value. Cards follow your theme, your unit and your language (English, French, German). A theme can change the colours with `librelink-very-low-color`, `librelink-low-color`, `librelink-in-range-color`, `librelink-high-color` and `librelink-very-high-color`.

The screenshots use invented data.

## Phone widgets

The Home Assistant app can show LibreLink entities on the home screen. Phones limit how often widgets refresh, so **always display the time of the reading** and never rely on a widget for an alert.

**Android**, [Template widget](https://companion.home-assistant.io/docs/integrations/android-widgets). Replace `camille`:

```jinja
{% set p = 'sensor.camille_' %}
{% set arrow = {'falling_fast': '↓', 'falling': '↘', 'stable': '→', 'rising': '↗', 'rising_fast': '↑'} %}
<b>{{ states(p ~ 'glucose_measurement', with_unit=True) if has_value(p ~ 'glucose_measurement') else '–' }}
{{ arrow.get(states(p ~ 'glucose_trend'), '') }}</b><br>
{{ as_timestamp(states(p ~ 'last_measurement'), 0) | timestamp_custom('%H:%M') }}
```

**iPhone and iPad**, [Details or Custom widget](https://companion.home-assistant.io/docs/integrations/ios-widgets): choose the glucose, trend and last measurement entities, or paste the template above without its `<b>` and `<br>` tags.

## Entities

Entity IDs follow the language of Home Assistant when they are created.

**Current reading**

| Entity | What it shows |
| --- | --- |
| Glucose Measurement | Latest glucose, in your unit |
| Glucose trend | Falling fast, falling, stable, rising or rising fast |
| Trend | The same as English text, kept for existing automations |
| Glucose range | Very low, low, in range, high or very high |
| Change over 15 minutes | Difference from the value 15 minutes earlier |
| Is High / Is Low | Flags supplied by LibreLinkUp |
| Alarm reported | LibreLinkUp reports an active glucose alarm |
| Reading stale | The reading is older than your limit |
| Last measurement / Minutes since update | Time and age of the reading |
| Last successful sync | Last successful contact with LibreLinkUp |

When a reading is too old, the glucose, trend, range and flags become unavailable. Handle `unavailable` and `unknown` in your automations.

**Statistics**: average and time in range over 24 hours; average, time in, below and above range, variability, estimated HbA1c (GMI) and data captured over 14 days.

**Settings from the patient's app**: target range, low and high alarm thresholds, urgent low threshold.

**Sensor**: age and expected end.

**You fill in**: sensor lifetime, laboratory HbA1c and its date.

**Disabled by default**: last logbook event and uploading app version.

## How statistics are calculated

| Figure | Method |
| --- | --- |
| Time in range | Share of measured time between 70 and 180 mg/dL (3.9–10.0 mmol/L) |
| Targets in the report | Over 70 % in range, under 4 % below 70, under 1 % below 54, under 25 % above 180, under 5 % above 250 mg/dL |
| Variability (CV) | Standard deviation divided by the average; target 36 % or less |
| Estimated HbA1c (GMI) | 3.31 + 0.02392 × average glucose in mg/dL, over 14 days |

Ranges and targets come from the [international consensus on time in range](https://pmc.ncbi.nlm.nih.gov/articles/PMC6973648). They suit most adults with diabetes, but not pregnancy, and your care team may set others. The GMI formula comes from [Bergenstal et al., 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6196826/). GMI can differ from a laboratory HbA1c, which it does not replace: enter your laboratory result on the patient device to see both in the report.

A period needs at least **70 % of its data** before its statistics are published. LibreLink starts with the readings Home Assistant has already recorded (10 days by default) and the last 12 hours supplied by LibreLinkUp, then keeps 90 days itself. The weekly comparison therefore fills in over the first weeks.

## Privacy

With **Hide patient identity** turned on, you choose a pseudonym for each patient. Home Assistant then shows it in device names, entities and cards, and the patient ID, name and sensor serial number leave the attributes. A patient shared later gets a neutral name such as *Patient 3F2A* until you choose one with **Reconfigure**.

On an existing installation, entity IDs may still contain the name. Tick **Rename entity IDs to match** when you reconfigure: Home Assistant keeps their history, but you must update dashboards and automations. Attributes already recorded disappear when the recorder purges them.

The email, password and LibreLinkUp's internal patient ID stay in Home Assistant's private storage because the connection needs them. Readings and statistics never leave your installation. Cards only show patients whose glucose entity the user may read. **Download diagnostics** contains no name, credential or reading, so you can attach it to an issue.

To erase a patient who no longer shares readings, delete their device. Removing the last LibreLink account erases the whole history kept by the integration.

## Sensor lifetime and replacement reminder

On the patient device, set **Expected sensor lifetime** to 14 days, 15 days or Custom. **Expected sensor end** is then calculated from the activation date.

To be reminded, import the [replacement reminder blueprint](https://github.com/gillesvs/librelink/blob/main/blueprints/automation/replacement-reminder.yaml) in **Settings → Automations & scenes → Blueprints**, create an automation, and choose the expected end entity, the lead time and your notification.

## LibreLinkUp version

LibreLink identifies itself as LibreLinkUp **5.0.1**. If the server refuses that version or sends an unreadable answer, it falls back to 4.17.0 by itself. The diagnostics show the version in use. Sessions, which now last about an hour, are renewed automatically. If Abbott asks you to accept new terms, open the LibreLinkUp app and accept them there: LibreLink never does so for you.

## Upgrade from 1.5

- Six entities had no name of their own in 1.5.0. They are now named. If their IDs still look like `sensor.jane_doe_2`, open the device, then **⋮ → Recreate entity IDs**.
- The existing **Trend** entity keeps its English states. Prefer **Glucose trend** for new automations.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No device appears | **Settings → System → Repairs**, then accept the patient's invitation in LibreLinkUp |
| Access denied or account step required | Open LibreLinkUp with the same account, accept any terms, check the shared readings |
| Region not recognised | Choose Global. If it still fails, report the region and the message |
| Sync advances but glucose does not change | Compare **Last measurement** and **Reading stale**: LibreLinkUp may still be sending an older reading |
| Temporarily locked | Too many sign-ins. LibreLink waits for the delay requested by LibreLinkUp, then tries again |
| Card missing or "Custom element doesn't exist" | Restart Home Assistant, then clear the browser or app cache |
| Statistics unknown | Check **Data captured 14 d**: 70 % is needed |

[Report a problem](https://github.com/gillesvs/librelink/issues) · [Contribute](CONTRIBUTING.md)

<a href="https://www.buymeacoffee.com/roan7dxbbb"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me a Coffee" width="174" height="41"></a>

[Support this project](https://www.buymeacoffee.com/roan7dxbbb)
