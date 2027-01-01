"""Constants for librelink."""

from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

NAME = "LibreLink"
DOMAIN = "librelink"
VERSION = "1.7.0"
ATTRIBUTION = "Data provided by https://libreview.com"
LOGIN_URL = "/llu/auth/login"
CONNECTION_URL = "/llu/connections"
COUNTRY = "Country"
COUNTRY_LIST = [
    "Global",
    "Arab Emirates",
    "Asia Pacific",
    "Australia",
    "Canada",
    "Germany",
    "Europe",
    "France",
    "Japan",
    "Russia",
    "United States",
]
BASE_URL_LIST = {
    "Global": "https://api.libreview.io",
    "Arab Emirates": "https://api-ae.libreview.io",
    "Asia Pacific": "https://api-ap.libreview.io",
    "Australia": "https://api-au.libreview.io",
    "Canada": "https://api-ca.libreview.io",
    "Germany": "https://api-de.libreview.io",
    "Europe": "https://api-eu.libreview.io",
    "France": "https://api-fr.libreview.io",
    "Japan": "https://api-jp.libreview.io",
    "Russia": "https://api.libreview.ru",
    "United States": "https://api-us.libreview.io",
}
PRODUCT = "llu.android"
# LibreLinkUp identities, most recent first. The older one is only used when the
# server refuses the newer one or answers in a format this client cannot read.
CLIENT_VERSIONS = ("5.0.1", "4.17.0")
REGIONAL_API_URLS = {
    "ae": BASE_URL_LIST["Arab Emirates"],
    "ap": BASE_URL_LIST["Asia Pacific"],
    "au": BASE_URL_LIST["Australia"],
    "ca": BASE_URL_LIST["Canada"],
    "de": BASE_URL_LIST["Germany"],
    "eu": BASE_URL_LIST["Europe"],
    "eu2": "https://api-eu2.libreview.io",
    "fr": BASE_URL_LIST["France"],
    "jp": BASE_URL_LIST["Japan"],
    "la": "https://api-la.libreview.io",
    "ru": BASE_URL_LIST["Russia"],
    "us": BASE_URL_LIST["United States"],
}
DOCUMENTATION_URL = "https://github.com/gillesvs/librelink"
GLUCOSE_VALUE_ICON = "mdi:diabetes"
GLUCOSE_TREND_ICON = [
    "mdi:arrow-down-bold-box",
    "mdi:arrow-bottom-right-bold-box",
    "mdi:arrow-right-bold-box",
    "mdi:arrow-top-right-bold-box",
    "mdi:arrow-up-bold-box",
]
GLUCOSE_TREND_MESSAGE = [
    "Decreasing fast",
    "Decreasing",
    "Stable",
    "Increasing",
    "Increasing fast",
]
MMOL_L = "mmol/L"
MG_DL = "mg/dL"
REFRESH_RATE_MIN = 1
API_TIME_OUT_SECONDS = 20
GRAPH_REFRESH_SECONDS = 900
LOGBOOK_REFRESH_SECONDS = 3600

CONF_MAX_READING_AGE = "max_reading_age"
DEFAULT_MAX_READING_AGE = 15
MIN_READING_AGE = 2
MAX_READING_AGE = 120

CONF_HIDE_IDENTITY = "hide_identity"
CONF_ALIASES = "aliases"
CONF_RENAME_ENTITIES = "rename_entities"

CARD_URL = "/librelink/librelink-cards.js"
