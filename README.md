# LibreLink for Home Assistant

**English** · [Français](README.fr.md) · [Deutsch](README.de.md)

<img src="docs/images/freestyle-librelink.png" alt="FreeStyle LibreLink app icon" width="88" height="88">

LibreLink brings the glucose readings shared with your LibreLinkUp account into Home Assistant. It creates one device per patient, keeps 90 days of history for statistics, and includes nine dashboard cards.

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
| Intake | `custom:librelink-entry-card` | Record carbohydrates and insulin, converted with your ratio |
| Ratios | `custom:librelink-ratio-card` | Carbohydrate ratios by time of day, for each patient |
| Activity | `custom:librelink-activity-card` | Efforts, heart rate and their usual effect on glucose |
| Temperature | `custom:librelink-temperature-card` | Unusual temperature and the signs that go with it |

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

## Carbohydrates, insulin and ratios

<img src="docs/images/intake-en.png" alt="Intake card" width="300"> <img src="docs/images/ratios-en.png" alt="Ratios card" width="300"> <img src="docs/images/history-en.png" alt="Day tab with insulin and carbohydrates" width="300">

1. Add the **LibreLink ratios** card, on a settings view for example. For each patient, create as many time ranges as needed with the value **set by the care team**. Each range ends when the next one starts, so the 24 hours are always covered. LibreLink suggests no ratio.
2. Add the **LibreLink intake** card. The time is the current one; change it if needed. A time later than now means yesterday.
3. Type the carbohydrates or the insulin: the other value is calculated with the ratio for that time. Correct it by hand if you wish, the first value no longer moves. You can also fill in one field only.

> [!WARNING]
> This is a plain conversion. It takes neither current glucose nor insulin still active into account, and it does not recommend a dose.

Long-acting insulin is recorded on its own. Intakes then appear under the curve of the Day and compact cards, and as daily figures in the Weeks and 14-day cards. They are kept for 90 days.

<a id="health-data"></a>
## Health data from a phone (optional)

LibreLink can compare glucose with the health data that the patient's phone sends to Home Assistant. **If you connect nothing, the existing cards stay exactly as they were.**

<img src="docs/images/activity-en.png" alt="Activity card" width="300"> <img src="docs/images/temperature-en.png" alt="Temperature card" width="300">

**Step 1. Gather the data on the phone.** A watch, band, thermometer or health app must write its data to Apple Health (iPhone) or Health Connect (Android). Check in that app that the heart rate or sleep you expect is really there.

**Step 2. Turn on the sensors in the Home Assistant app**, signed in to this Home Assistant on the **patient's** phone.

*iPhone*

1. Update the Home Assistant app, then open **Settings → Companion app → Sensors → Apple Health Sensors**.
2. Turn on the sensors in the table below, and allow access when Apple Health asks.
3. If a sensor stays unavailable, check iOS **Settings → Privacy & Security → Health → Home Assistant**.

*Android*

1. On Android 13 or older, install **Health Connect** first. Android 14 and later include it.
2. In your health app (Samsung Health, Fitbit, Garmin and so on), turn on sharing with Health Connect.
3. In the Home Assistant app, open **Settings → Companion app → Manage sensors → Health Connect sensors**. Turn on the sensors below and grant the permissions.

| Data | iPhone sensor | Android sensor | Used for |
| --- | --- | --- | --- |
| Heart rate | Heart Rate | Heart rate | Activity |
| Active calories today | Active Energy | **Total** active calories burned | Activity, recognising efforts |
| Steps today | Steps (Apple Health) | Daily steps | Activity |
| Exercise minutes | Exercise Time | not available | Activity, recognising efforts |
| Sleep | Sleep Duration | Sleep duration | 14-day report |
| Body temperature | Body Temperature | Body temperature | Temperature (needs a thermometer) |
| Resting heart rate, respiratory rate, variability, blood oxygen | same names | same names | Temperature |

Sensor names can vary slightly with the app's version and language.

**Step 3. Connect the phone to LibreLink.**

1. Go to **Settings → Devices & services → LibreLink → Configure**.
2. Choose the patient, then the phone. LibreLink finds the sensors.
3. Check the list and submit. You can replace any of them, for example with a connected thermometer.

Collection is then automatic, and starts with what Home Assistant has already recorded (10 days by default). Add the **LibreLink activity** and **LibreLink temperature** cards to your dashboard. Sleep joins the 14-day report by itself.

<img src="docs/images/sleep-en.png" alt="14-day report with sleep" width="780">

**How often?** An Android phone sends its sensors about every 15 minutes. An iPhone sends them when Apple Health receives new data, but cannot read it while locked, so values may arrive later.

**How are results obtained?**

- **Efforts.** The Home Assistant app does not send workouts. LibreLink recognises an effort of at least 20 minutes from 4 kcal burned a minute, from Apple Health exercise minutes, or from a heart rate 45 bpm above resting. Brisk housework can therefore count. The usual effect appears after 5 efforts.
- **Sleep.** A night counts for the day you wake up. The 14-day comparison needs at least 3 nights under 6 h 30 and 3 longer ones. It shows a link, not a cause.
- **Unusual values.** Each sign is compared with the person's own median over 28 days, after 7 days of data. Until then, temperature uses a general reference of 36.1–37.2 °C. The card makes no diagnosis.

**To stop**, open **Configure** again, leave the phone empty and clear every field. The data collected by LibreLink is erased.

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

The email, password and LibreLinkUp's internal patient ID stay in Home Assistant's private storage because the connection needs them. Readings, intakes, health data and statistics never leave your installation. Health data is kept for 42 days, and only for the sensors you chose. Cards only show patients whose glucose entity the user may read. **Download diagnostics** contains no name, credential or reading, so you can attach it to an issue.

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
| No health sensor on this phone | Turn the sensors on in the Home Assistant app first, and check that they have a value in Home Assistant |
| Health data missing or late | Open the Home Assistant app on the patient's phone, unlocked. Check that the watch has synchronised |
| Statistics unknown | Check **Data captured 14 d**: 70 % is needed |

[Report a problem](https://github.com/gillesvs/librelink/issues) · [Contribute](CONTRIBUTING.md)

<a href="https://www.buymeacoffee.com/roan7dxbbb"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me a Coffee" width="174" height="41"></a>

[Support this project](https://www.buymeacoffee.com/roan7dxbbb)
