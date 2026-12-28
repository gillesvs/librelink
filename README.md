# LibreLink for Home Assistant

LibreLink creates a Home Assistant device for each patient shared with your LibreLinkUp account. Use it to display glucose readings, track their age, and schedule sensor replacement reminders.

## Connect your account

1. Open the LibreLinkUp app with the account that follows the patient. Accept the sharing invitation and complete any email verification or account agreements. Check that you can see the patient’s readings.
2. On Home Assistant **2026.6.0 or later**, download **LibreLink** from HACS and restart Home Assistant. For updates, use the same HACS entry and restart.
3. Go to **Settings → Devices & services → Add integration → LibreLink**. Enter your LibreLinkUp email and password, choose your region, glucose unit and maximum reading age. Use **Global** if you are unsure of the region.
4. Open the patient device under the integration to see its entities and configuration. Newly shared patients appear automatically. If two accounts follow the same patient, the integration shares one set of entities between them.

Use **Reconfigure** on the integration entry to change region, units or maximum reading age. Units can be **mg/dL** or **mmol/L**. The age limit is 2–120 minutes and defaults to 15. Home Assistant renews sessions automatically. If it prompts you to reauthenticate, enter your updated password on the existing entry to retain entity IDs and history.

## Read the patient dashboard

LibreLink normally checks for new data every minute. A successful check can return the same reading.

| Entity | What it shows |
| --- | --- |
| Glucose Measurement | The latest fresh glucose value in your selected unit. Home Assistant can record long-term statistics for this sensor. |
| Trend | Direction and rate of change as a label and arrow. |
| Is High / Is Low | The high and low flags supplied with the reading. |
| Last measurement / Minutes since update | The timestamp and age of the patient’s most recent reading. |
| Reading stale | Turns on when a reading exceeds your age limit. Without a usable timestamp its state is unknown. |
| Last successful sync | The time the account supplying this patient last fetched data successfully. Compare this with Last measurement when investigating a delay. |
| Active Sensor | Days since activation. Its attributes include activation date and serial number when supplied. |
| Expected sensor end | Estimated replacement time calculated from sensor activation and the lifetime you select below. |

When a reading ages out, glucose, trend and high/low flags become unavailable. A failed connection also makes current readings unavailable. For automations, handle unavailable and unknown states explicitly. Continue using the LibreLinkUp app for alerts that require fresh readings.

## Set a patient’s sensor lifetime

Open **Settings → Devices & services → LibreLink → Devices**, select the patient and find **Configuration**. Under **Expected sensor lifetime**, choose **14 days**, **15 days**, or **Custom** according to the sensor you use. For Custom, enter a whole number from 1 to 365 in **Custom lifetime**. The custom field starts at 14 days. Choose **Unspecified** (the default) to disable the estimate.

Each patient has a separate setting. For example, two people sharing the same account can use 14 and 15 days respectively. **Expected sensor end** stays unknown until both the lifetime and activation time are available. When LibreLinkUp reports a replacement’s activation time, the estimate moves automatically. Check the lifetime setting if the replacement has a different wear duration. Passing the estimate leaves fresh measurements visible.

## Schedule a replacement reminder

1. In **Settings → Automations & scenes → Blueprints → Import blueprint**, paste the [replacement reminder blueprint URL](https://github.com/gillesvs/librelink/blob/main/blueprints/automation/replacement-reminder.yaml).
2. Create an automation from the blueprint. Select the patient’s **Expected sensor end** entity, choose the lead time and configure a notification action with your destination and message.
3. Save and enable the automation before the reminder time. For a sensor expected to end on Friday at 09:00, a 24-hour reminder runs Thursday at 09:00. An unknown estimate cannot schedule a reminder. Create another automation for each additional patient.

To alert on interrupted readings instead, create a state-triggered automation for the patient’s **Reading stale** binary sensor turning on.

## Graph glucose readings

Install **apexcharts-card** through HACS. In your dashboard editor add a **Manual** card, paste the example, and replace the entity ID with the patient’s Glucose Measurement entity. The line leaves gaps where glucose was unavailable.

```yaml
type: custom:apexcharts-card
graph_span: 24h
series:
  - entity: sensor.example_patient_glucose_measurement
    type: line
    curve: straight
    fill_raw: 'null'
    extend_to: false
```

If you use **mini-graph-card**, copy the [alternative card example](custom_components/librelink/mini-graph-glucose.yml) into a manual dashboard card. Adjust its entity ID and example thresholds to match your glucose unit.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Account connects but no devices appear | Open **Settings → System → Repairs**. Accept the patient invitation in LibreLinkUp and check that the patient appears in the app. |
| Login succeeds but access to readings is denied | Sign in to LibreLinkUp with the same follower account and check its shared readings and pending account steps. |
| Region is unrecognised | Try Global. If the redirect remains unsupported, report your region and the error message. |
| Sync advances but glucose stays unchanged | Compare Last measurement and Reading stale. The upstream service may still be returning an older sample. |
| Expected end is unknown or a reminder is missing | Check the lifetime selection, Active Sensor’s activation date, the timestamp entity selected in the automation and whether the reminder time is still in the future. |

[Report a problem](https://github.com/gillesvs/librelink/issues) · [Contribution guidelines](CONTRIBUTING.md) · [Support the project](https://www.buymeacoffee.com/roan7dxbbb)
