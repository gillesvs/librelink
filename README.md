[![Maintenance](https://img.shields.io/badge/Maintained%3F-yes-green.svg)](https://github.com/gillesvs/librelink/commits/main)
[![hacs_badge](https://img.shields.io/badge/HACS-Integration-41BDF5.svg)](https://github.com/hacs/integration)
[![Validate with Hassfest](https://github.com/gillesvs/librelink/actions/workflows/hassfest.yaml/badge.svg?branch=main)](https://github.com/gillesvs/librelink/actions/workflows/hassfest.yaml)
[![Validate with HACS](https://github.com/gillesvs/librelink/actions/workflows/validate.yaml/badge.svg)](https://github.com/gillesvs/librelink/actions/workflows/validate.yaml)

# LibrelinkUp Integration for Home Assistant 


[integration_librelink]: https://github.com/gillesvs/librelink.git
[buymecoffee]: https://www.buymeacoffee.com/gillesvs

## Stable release 1.4.0

Update LibreLink in HACS and restart Home Assistant. Existing entries keep their patient and glucose entity IDs. Home Assistant 2026.6.0 or later is required.

- Use the **Reading stale** binary sensor in automations when a patient's last reading exceeds your configured age limit (15 minutes by default). The ApexCharts example below leaves gaps in the glucose curve. A stale reading alone cannot confirm sensor expiry. [Issue #69](https://github.com/gillesvs/librelink/issues/69)
- Look in **Settings → System → Repairs** if a connected account has no shared patients. When a patient is shared, their entities appear automatically. [Issue #40](https://github.com/gillesvs/librelink/issues/40)
- Setup distinguishes a rejected password, an unknown redirect region, and denied access to readings after login. For denied access, check whether the shared readings are visible in LibreLinkUp. [Issue #70](https://github.com/gillesvs/librelink/issues/70)

Tests use real Home Assistant instances and a local LibreLinkUp simulation with synthetic patients and sensors. Live Abbott service compatibility and physical sensor behavior were not verified. [Release notes](https://github.com/gillesvs/librelink/releases/tag/v1.4.0)

**This integration will set up the following platforms for each patient linked to the librelinkUp account.**

Platform | Description
-- | --

`sensor` | Show info from LibrelinkUp API.
- Active Sensor (in days) : All information about your sensor. State is number of days since activation.
- Glucose Measurement in mg/dL or mmol/L. Home Assistant polls LibreLinkUp every minute when the service is available.
- Glucose Trend : in plain text + icon.
- Minutes since update and Last measurement show the age and timestamp of the last reading.

`binary_sensor` | to measure high and low.
- Is High | True of False.
- Is Low  | True of False.

## Illustration with a custom:mini-graph-card

See the [example mini-graph-card configuration](custom_components/librelink/mini-graph-glucose.yml).

For a graph with explicit gaps, install apexcharts-card and paste this into a manual dashboard card. Replace the entity ID with your glucose entity.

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

The **Reading stale** binary sensor turns on when the timestamp exceeds the configured age. An absent timestamp gives an unknown state. A service outage makes the entity unavailable. LibreLinkUp connection data used here does not confirm the end of a sensor session. The integration therefore reports age without assuming a 14- or 15-day lifetime for Libre 2 Plus or Libre 3 Plus.

## Installation

Requires Home Assistant **2026.6.0** or newer.

1. Find **LibreLink** in HACS and download it.
2. Restart Home Assistant.
3. In Home Assistant, go to **Settings → Devices & services → Add integration** and search for **LibreLink**.

## Configuration is done in the UI

Use a LibreLinkUp account with the patients shared to it. Complete any email verification or agreements in the LibreLinkUp app before adding the integration.

- Use username (mail) and password of the librelinkUp account.
- Home Assistant renews the LibreLinkUp session when needed. If prompted to reconnect, enter your current LibreLinkUp password in **Settings → Devices & services**.


Glucose, trend, and high/low flags become unavailable when the reading exceeds the configured age limit (15 minutes by default). For alerts based on these entities, handle the unavailable state and use the LibreLinkUp app for alerts that need fresh readings.

Use **Reconfigure** on the integration to change the region, glucose unit, or age limit. A new patient appears automatically when LibreLinkUp shares the connection. When multiple configured accounts follow the same patient, the first active account to discover that patient owns its entities. If that entry unloads, another loaded account following the same patient can take over.

The sample dashboard uses a placeholder entity ID. Replace it with your entity and adjust its example thresholds to the chosen unit.

## Contributions are welcome!

If you want to contribute to this please read the [Contribution guidelines](CONTRIBUTING.md)

***

<a href="https://www.buymeacoffee.com/roan7dxbbb" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me A Coffee" height="41" width="174"></a>
