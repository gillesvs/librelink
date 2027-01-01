/*
 * Dashboard cards for the LibreLink integration.
 * The integration serves this file itself: no dashboard resource is needed.
 */

const TEXT = {
  en: {
    trends: ["Falling fast", "Falling", "Stable", "Rising", "Rising fast"],
    ranges: ["Very low", "Low", "In range", "High", "Very high"],
    tabs: { day: "Day", weeks: "Weeks", report: "14 days" },
    change: "{0} in 15 min",
    measured: "{0}, measured {1} min ago",
    measuredLong: "{0}, measured {1} h ago",
    stale: "Reading too old",
    noReading: "No recent reading",
    tir24: "Time in range, 24 h",
    vsYesterday: "{0} pt vs previous day",
    mean: "Average",
    min: "Minimum",
    max: "Maximum",
    over24: "over 24 h",
    sensorDay: "Sensor day {0} of {1}",
    sensorAge: "Sensor day {0}",
    sensorEnd: "Expected end {0}",
    more: "{0} more per day in range",
    less: "{0} less per day in range",
    same: "Same time in range",
    vsWeek: "compared with the previous 7 days",
    cv: "CV",
    avg: "avg",
    medianDay: "Median day, hour by hour",
    last7: "Last 7 days",
    prev7: "Previous 7 days",
    title14: "14-day profile",
    gmi: "GMI (estimated HbA1c)",
    lab: "Laboratory HbA1c",
    labDate: "measured {0}",
    labMissing: "enter it on the patient device",
    vs14: "{0} vs previous 14 days",
    meanGlucose: "Average glucose",
    variability: "Variability (CV)",
    cvTarget: "target ≤ 36 %",
    coverage: "Data captured",
    coverageTarget: "at least 70 % advised",
    median: "Median",
    half: "Half of days (25–75 %)",
    most: "Nine days in ten (5–95 %)",
    high: "High, total",
    low: "Low, total",
    met: "Met",
    goal: "Target",
    daily: "Day by day, with time in range",
    note: "GMI is an estimate from the sensor. It does not replace a laboratory HbA1c.",
    collecting: "Only {0} of this period was measured. Results become reliable from 70 %.",
    unavailable: "available from 70 % of data",
    noHistory: "No history yet. It fills in as readings arrive.",
    noEntity: "Choose the glucose entity of a LibreLink patient.",
    notFound: "Entity not found: {0}",
    error: "Could not load the report: {0}",
    curve: "Glucose over the last {0} hours",
    dayUnit: "day",
    form: { entity: "Glucose entity", title: "Title", view: "First tab", hours: "Hours shown", show_sensor: "Show sensor age" },
    cards: {
      full: ["LibreLink", "Current glucose with Day, Weeks and 14-day tabs"],
      compact: ["LibreLink compact", "Current glucose, trend and recent curve"],
      day: ["LibreLink day", "Last 24 hours and time in range"],
      weeks: ["LibreLink weeks", "Four weeks compared"],
      report: ["LibreLink 14-day report", "Glucose profile, targets and estimated HbA1c"],
    },
  },
  fr: {
    trends: ["En forte baisse", "En baisse", "Stable", "En hausse", "En forte hausse"],
    ranges: ["Très bas", "Bas", "Dans la cible", "Haut", "Très haut"],
    tabs: { day: "Jour", weeks: "Semaines", report: "14 jours" },
    change: "{0} en 15 min",
    measured: "{0}, mesuré il y a {1} min",
    measuredLong: "{0}, mesuré il y a {1} h",
    stale: "Mesure trop ancienne",
    noReading: "Pas de mesure récente",
    tir24: "Temps dans la cible, 24 h",
    vsYesterday: "{0} pt / veille",
    mean: "Moyenne",
    min: "Minimum",
    max: "Maximum",
    over24: "sur 24 h",
    sensorDay: "Capteur jour {0} sur {1}",
    sensorAge: "Capteur jour {0}",
    sensorEnd: "Fin prévue {0}",
    more: "{0} de plus par jour dans la cible",
    less: "{0} de moins par jour dans la cible",
    same: "Autant de temps dans la cible",
    vsWeek: "par rapport aux 7 jours précédents",
    cv: "CV",
    avg: "moy.",
    medianDay: "Journée médiane, heure par heure",
    last7: "7 derniers jours",
    prev7: "7 jours précédents",
    title14: "Profil sur 14 jours",
    gmi: "GMI (HbA1c estimée)",
    lab: "HbA1c de laboratoire",
    labDate: "mesurée le {0}",
    labMissing: "à saisir sur l’appareil du patient",
    vs14: "{0} / 14 j précédents",
    meanGlucose: "Glycémie moyenne",
    variability: "Variabilité (CV)",
    cvTarget: "objectif ≤ 36 %",
    coverage: "Données captées",
    coverageTarget: "minimum conseillé 70 %",
    median: "Médiane",
    half: "Un jour sur deux (25–75 %)",
    most: "Neuf jours sur dix (5–95 %)",
    high: "Haut, total",
    low: "Bas, total",
    met: "Atteint",
    goal: "Objectif",
    daily: "Jour par jour, avec le temps dans la cible",
    note: "Le GMI est une estimation tirée du capteur. Il ne remplace pas une HbA1c de laboratoire.",
    collecting: "Seulement {0} de cette période a été mesurée. Les résultats deviennent fiables à partir de 70 %.",
    unavailable: "disponible à partir de 70 % de données",
    noHistory: "Pas encore d’historique. Il se remplit au fil des mesures.",
    noEntity: "Choisissez l’entité de glycémie d’un patient LibreLink.",
    notFound: "Entité introuvable : {0}",
    error: "Impossible de charger le rapport : {0}",
    curve: "Glycémie des {0} dernières heures",
    dayUnit: "jour",
    form: { entity: "Entité de glycémie", title: "Titre", view: "Premier onglet", hours: "Heures affichées", show_sensor: "Afficher l’âge du capteur" },
    cards: {
      full: ["LibreLink", "Glycémie actuelle avec onglets Jour, Semaines et 14 jours"],
      compact: ["LibreLink compacte", "Glycémie actuelle, tendance et courbe récente"],
      day: ["LibreLink jour", "Dernières 24 heures et temps dans la cible"],
      weeks: ["LibreLink semaines", "Quatre semaines comparées"],
      report: ["LibreLink rapport 14 jours", "Profil glycémique, objectifs et HbA1c estimée"],
    },
  },
  de: {
    trends: ["Schnell fallend", "Fallend", "Stabil", "Steigend", "Schnell steigend"],
    ranges: ["Sehr niedrig", "Niedrig", "Im Zielbereich", "Hoch", "Sehr hoch"],
    tabs: { day: "Tag", weeks: "Wochen", report: "14 Tage" },
    change: "{0} in 15 Min.",
    measured: "{0}, vor {1} Min. gemessen",
    measuredLong: "{0}, vor {1} Std. gemessen",
    stale: "Messung zu alt",
    noReading: "Keine aktuelle Messung",
    tir24: "Zeit im Zielbereich, 24 h",
    vsYesterday: "{0} Pp. zum Vortag",
    mean: "Mittelwert",
    min: "Minimum",
    max: "Maximum",
    over24: "in 24 h",
    sensorDay: "Sensor Tag {0} von {1}",
    sensorAge: "Sensor Tag {0}",
    sensorEnd: "Ende erwartet {0}",
    more: "{0} mehr pro Tag im Zielbereich",
    less: "{0} weniger pro Tag im Zielbereich",
    same: "Gleich viel Zeit im Zielbereich",
    vsWeek: "im Vergleich zu den 7 Tagen davor",
    cv: "VK",
    avg: "Ø",
    medianDay: "Mittlerer Tag, Stunde für Stunde",
    last7: "Letzte 7 Tage",
    prev7: "7 Tage davor",
    title14: "14-Tage-Profil",
    gmi: "GMI (geschätzter HbA1c)",
    lab: "Labor-HbA1c",
    labDate: "gemessen am {0}",
    labMissing: "am Patientengerät eintragen",
    vs14: "{0} zu den 14 Tagen davor",
    meanGlucose: "Mittlere Glukose",
    variability: "Variabilität (VK)",
    cvTarget: "Ziel ≤ 36 %",
    coverage: "Erfasste Daten",
    coverageTarget: "mindestens 70 % empfohlen",
    median: "Median",
    half: "Jeder zweite Tag (25–75 %)",
    most: "Neun von zehn Tagen (5–95 %)",
    high: "Hoch, gesamt",
    low: "Niedrig, gesamt",
    met: "Erreicht",
    goal: "Ziel",
    daily: "Tag für Tag, mit Zeit im Zielbereich",
    note: "Der GMI ist eine Schätzung aus Sensordaten. Er ersetzt keinen Labor-HbA1c.",
    collecting: "Nur {0} dieses Zeitraums wurden gemessen. Ab 70 % sind die Ergebnisse verlässlich.",
    unavailable: "verfügbar ab 70 % der Daten",
    noHistory: "Noch kein Verlauf. Er füllt sich mit neuen Messungen.",
    noEntity: "Wählen Sie die Glukose-Entität eines LibreLink-Patienten.",
    notFound: "Entität nicht gefunden: {0}",
    error: "Bericht konnte nicht geladen werden: {0}",
    curve: "Glukose der letzten {0} Stunden",
    dayUnit: "Tag",
    form: { entity: "Glukose-Entität", title: "Titel", view: "Erster Reiter", hours: "Angezeigte Stunden", show_sensor: "Sensoralter anzeigen" },
    cards: {
      full: ["LibreLink", "Aktuelle Glukose mit Reitern Tag, Wochen und 14 Tage"],
      compact: ["LibreLink kompakt", "Aktuelle Glukose, Trend und letzter Verlauf"],
      day: ["LibreLink Tag", "Letzte 24 Stunden und Zeit im Zielbereich"],
      weeks: ["LibreLink Wochen", "Vier Wochen im Vergleich"],
      report: ["LibreLink 14-Tage-Bericht", "Glukoseprofil, Ziele und geschätzter HbA1c"],
    },
  },
};

/* Texts of the cards for intakes, ratios, activity and temperature. */
const MORE_TEXT = {
  en: {
    rapid: "Rapid insulin", basal: "Long-acting insulin", insulin: "Insulin", carbs: "Carbohydrates", basalShort: "long-acting",
    perDay: "{0} per logged day", perLoggedDay: "per logged day", and: "{0} and {1}",
    sleep: "Sleep", perNight: "average per night", sleepTitle: "Sleep and glucose the next day",
    sleepLead: "{0} in range after a short night, {1} otherwise", sleepNote: "{0} nights under 6 h 30 out of {1}. An observed link, not a proven cause.",
    nightShort: "Under 6 h 30", nightLong: "6 h 30 or more", tirPercent: "Time in range (%)", sleepChart: "Sleep and time in range over 14 days",
    lanes: "Insulin and carbohydrates",
    entry: {
      title: "Add an intake", time: "Time of intake", now: "Now", rapid: "Rapid", basal: "Long-acting", type: "Insulin type",
      computed: "Calculated, editable", fixed: "Corrected by hand", redo: "Recalculate", ratio: "1 U for {0} g", range: "Range {0} – {1}, intake at {2}", yesterday: " (yesterday)",
      plain: "Plain conversion: neither current glucose nor insulin still active is taken into account.",
      basalNote: "Long-acting insulin is recorded on its own, without conversion.",
      noRatio: "No ratio set for {0}. Enter carbohydrates and insulin separately, or set ratios with the LibreLink ratios card.",
      save: "Save intake", saved: "Saved: {0} at {1}", recent: "Latest intakes", none: "No intake yet.", remove: "Delete", confirm: "Confirm", failed: "Not saved: {0}", readOnly: "Your account can view intakes but not add any.",
    },
    ratio: {
      title: "Carbohydrate-to-insulin ratios", person: "Patient", to: "to {0}", unit: "g per U", start: "Start of range {0}", grams: "Grams per unit, range {0}", remove: "Delete range {0}", add: "Add a range", step: "Insulin rounding",
      help: "Each range ends when the next one starts: the 24 hours are always covered, without overlap.",
      empty: "No ratio for {0}. Add a range with the value set by the care team.", twice: "Two ranges start at the same time. Change one of them.", missing: "Enter between 1 and 150 grams for each range.", save: "Save ratios", saved: "Ratios saved for {0}.",
    },
    connect: "No health data for this patient yet. Open Settings → Devices & services → LibreLink → Configure, then choose the patient’s phone.",
    activity: {
      lead: "Usually {0} {1} two hours after an effort starts", count: "median of {0} efforts over 30 days", wait: "{0} of {1} efforts recorded. The usual effect appears once there are enough.",
      chart: "Glucose and heart rate, 24 h", chartOnly: "Glucose and efforts, 24 h", effort: "Effort", heart: "Heart rate (bpm)", in2h: "{0} in 2 h", pending: "not known yet", none: "No effort recognised over 24 h.",
      calories: "Active calories", steps: "Steps", exercise: "Exercise", resting: "Resting heart rate", today: "today", usual: "usual: {0}",
      around: "Before and after an effort", gap: "Difference from glucose at the start, in {0}", median: "Median", half: "Every other effort", start: "start",
    },
    temperature: {
      unusual: "Unusual temperature", usual: "Usual temperature", others: "Unusual values", fine: "Usual values", ago: "measured {0} h ago", days: "measured {0} days ago", compared: "{0} compared with usual",
      none: "No temperature recorded over 14 days.", notice: "Outside the usual values: {0}.", illness: "An illness may be the reason. Follow your care team’s instructions for such days.",
      chart: "Temperature, 14 days", personal: "Usual values over 28 days", general: "General reference: {0} – {1}", signs: "Other signs", base: "usual: {0}", learning: "{0} of 7 days needed to know the usual value", note: "This card compares with the person’s own values. It makes no diagnosis.", today: "today",
      names: { temperature: "Temperature", resting_heart_rate: "Resting heart rate", respiratory_rate: "Respiratory rate", heart_rate_variability: "Heart rate variability", oxygen_saturation: "Blood oxygen", glucose: "Average glucose, 24 h", rapid: "Rapid insulin, 24 h" },
    },
    cards: {
      entry: ["LibreLink intake", "Record carbohydrates and insulin, converted with your ratio"],
      ratio: ["LibreLink ratios", "Carbohydrate ratios by time of day, for each patient"],
      activity: ["LibreLink activity", "Efforts, heart rate and their effect on glucose"],
      temperature: ["LibreLink temperature", "Unusual temperature and the signs that go with it"],
    },
  },
  fr: {
    rapid: "Insuline rapide", basal: "Insuline lente", insulin: "Insuline", carbs: "Glucides", basalShort: "lente",
    perDay: "{0} par jour noté", perLoggedDay: "par jour noté", and: "{0} et {1}",
    sleep: "Sommeil", perNight: "par nuit en moyenne", sleepTitle: "Sommeil et glycémie du lendemain",
    sleepLead: "{0} dans la cible après une nuit courte, {1} sinon", sleepNote: "{0} nuits de moins de 6 h 30 sur {1}. Un lien observé, pas une cause démontrée.",
    nightShort: "Moins de 6 h 30", nightLong: "6 h 30 ou plus", tirPercent: "Temps dans la cible (%)", sleepChart: "Sommeil et temps dans la cible sur 14 jours",
    lanes: "Insuline et glucides",
    entry: {
      title: "Ajouter une prise", time: "Heure de la prise", now: "Maintenant", rapid: "Rapide", basal: "Lente", type: "Type d’insuline",
      computed: "Calculé, modifiable", fixed: "Corrigé à la main", redo: "Recalculer", ratio: "1 U pour {0} g", range: "Plage {0} – {1}, prise à {2}", yesterday: " (hier)",
      plain: "Simple conversion : ni la glycémie actuelle, ni l’insuline encore active ne sont prises en compte.",
      basalNote: "L’insuline lente est enregistrée seule, sans conversion.",
      noRatio: "Aucun ratio réglé pour {0}. Saisissez glucides et insuline séparément, ou réglez les ratios avec la carte LibreLink ratios.",
      save: "Enregistrer la prise", saved: "Enregistré : {0} à {1}", recent: "Dernières prises", none: "Aucune prise pour l’instant.", remove: "Supprimer", confirm: "Confirmer", failed: "Non enregistré : {0}", readOnly: "Votre compte peut voir les prises, mais pas en ajouter.",
    },
    ratio: {
      title: "Ratios glucides / insuline", person: "Patient", to: "à {0}", unit: "g par U", start: "Début de la plage {0}", grams: "Grammes pour une unité, plage {0}", remove: "Supprimer la plage {0}", add: "Ajouter une plage", step: "Arrondi de l’insuline",
      help: "Chaque plage se termine quand la suivante commence : les 24 heures sont toujours couvertes, sans chevauchement.",
      empty: "Aucun ratio pour {0}. Ajoutez une plage avec la valeur fixée par l’équipe soignante.", twice: "Deux plages commencent à la même heure. Modifiez l’une des deux.", missing: "Indiquez entre 1 et 150 grammes pour chaque plage.", save: "Enregistrer les ratios", saved: "Ratios enregistrés pour {0}.",
    },
    connect: "Pas encore de données santé pour ce patient. Ouvrez Paramètres → Appareils et services → LibreLink → Configurer, puis choisissez le téléphone du patient.",
    activity: {
      lead: "En général, {0} {1} deux heures après le début d’un effort", count: "médiane de {0} efforts sur 30 jours", wait: "{0} efforts enregistrés sur les {1} nécessaires pour montrer l’effet habituel.",
      chart: "Glycémie et fréquence cardiaque, 24 h", chartOnly: "Glycémie et efforts, 24 h", effort: "Effort", heart: "Fréquence cardiaque (bpm)", in2h: "{0} en 2 h", pending: "pas encore connu", none: "Aucun effort reconnu sur 24 h.",
      calories: "Calories actives", steps: "Pas", exercise: "Exercice", resting: "FC au repos", today: "aujourd’hui", usual: "habituelle : {0}",
      around: "Avant et après un effort", gap: "Écart avec la glycémie au début, en {0}", median: "Médiane", half: "Un effort sur deux", start: "début",
    },
    temperature: {
      unusual: "Température inhabituelle", usual: "Température habituelle", others: "Valeurs inhabituelles", fine: "Valeurs habituelles", ago: "mesurée il y a {0} h", days: "mesurée il y a {0} jours", compared: "{0} par rapport à d’habitude",
      none: "Aucune température enregistrée sur 14 jours.", notice: "En dehors des valeurs habituelles : {0}.", illness: "Une maladie peut en être la cause. Suivez les consignes de votre équipe soignante pour ces jours-là.",
      chart: "Température, 14 jours", personal: "Valeurs habituelles sur 28 jours", general: "Repère général : {0} – {1}", signs: "Autres signes", base: "habituelle : {0}", learning: "{0} jours sur les 7 nécessaires pour connaître la valeur habituelle", note: "La carte compare aux valeurs propres à la personne. Elle ne pose pas de diagnostic.", today: "aujourd’hui",
      names: { temperature: "Température", resting_heart_rate: "Fréquence cardiaque au repos", respiratory_rate: "Fréquence respiratoire", heart_rate_variability: "Variabilité cardiaque", oxygen_saturation: "Oxygène dans le sang", glucose: "Glycémie moyenne, 24 h", rapid: "Insuline rapide, 24 h" },
    },
    cards: {
      entry: ["LibreLink saisie", "Noter glucides et insuline, convertis avec votre ratio"],
      ratio: ["LibreLink ratios", "Ratios de glucides par plage horaire, pour chaque patient"],
      activity: ["LibreLink activité", "Efforts, fréquence cardiaque et effet sur la glycémie"],
      temperature: ["LibreLink température", "Température inhabituelle et signes associés"],
    },
  },
  de: {
    rapid: "Schnelles Insulin", basal: "Langzeitinsulin", insulin: "Insulin", carbs: "Kohlenhydrate", basalShort: "Langzeit",
    perDay: "{0} pro erfasstem Tag", perLoggedDay: "pro erfasstem Tag", and: "{0} und {1}",
    sleep: "Schlaf", perNight: "pro Nacht im Mittel", sleepTitle: "Schlaf und Glukose am nächsten Tag",
    sleepLead: "{0} im Zielbereich nach einer kurzen Nacht, sonst {1}", sleepNote: "{0} von {1} Nächten unter 6 h 30. Ein beobachteter Zusammenhang, keine bewiesene Ursache.",
    nightShort: "Unter 6 h 30", nightLong: "6 h 30 oder mehr", tirPercent: "Zeit im Zielbereich (%)", sleepChart: "Schlaf und Zeit im Zielbereich über 14 Tage",
    lanes: "Insulin und Kohlenhydrate",
    entry: {
      title: "Einnahme hinzufügen", time: "Uhrzeit der Einnahme", now: "Jetzt", rapid: "Schnell", basal: "Langzeit", type: "Insulinart",
      computed: "Berechnet, änderbar", fixed: "Von Hand korrigiert", redo: "Neu berechnen", ratio: "1 E für {0} g", range: "Zeitraum {0} – {1}, Einnahme um {2}", yesterday: " (gestern)",
      plain: "Reine Umrechnung: Aktuelle Glukose und noch wirkendes Insulin werden nicht berücksichtigt.",
      basalNote: "Langzeitinsulin wird allein und ohne Umrechnung erfasst.",
      noRatio: "Kein Verhältnis für {0} eingestellt. Geben Sie Kohlenhydrate und Insulin getrennt ein oder legen Sie die Verhältnisse mit der Karte „LibreLink Verhältnisse“ fest.",
      save: "Einnahme speichern", saved: "Gespeichert: {0} um {1}", recent: "Letzte Einnahmen", none: "Noch keine Einnahme.", remove: "Löschen", confirm: "Bestätigen", failed: "Nicht gespeichert: {0}", readOnly: "Ihr Konto darf Einnahmen sehen, aber keine hinzufügen.",
    },
    ratio: {
      title: "Verhältnis Kohlenhydrate / Insulin", person: "Patient", to: "bis {0}", unit: "g pro E", start: "Beginn von Zeitraum {0}", grams: "Gramm pro Einheit, Zeitraum {0}", remove: "Zeitraum {0} löschen", add: "Zeitraum hinzufügen", step: "Insulin runden auf",
      help: "Jeder Zeitraum endet, wenn der nächste beginnt: Die 24 Stunden sind immer lückenlos und ohne Überschneidung abgedeckt.",
      empty: "Kein Verhältnis für {0}. Fügen Sie einen Zeitraum mit dem vom Behandlungsteam festgelegten Wert hinzu.", twice: "Zwei Zeiträume beginnen zur selben Zeit. Ändern Sie einen davon.", missing: "Geben Sie für jeden Zeitraum 1 bis 150 Gramm ein.", save: "Verhältnisse speichern", saved: "Verhältnisse für {0} gespeichert.",
    },
    connect: "Noch keine Gesundheitsdaten für diesen Patienten. Öffnen Sie Einstellungen → Geräte & Dienste → LibreLink → Konfigurieren und wählen Sie das Telefon des Patienten.",
    activity: {
      lead: "Meist {0} {1} zwei Stunden nach Beginn einer Belastung", count: "Median aus {0} Belastungen in 30 Tagen", wait: "{0} von {1} Belastungen erfasst, die für die übliche Wirkung nötig sind.",
      chart: "Glukose und Herzfrequenz, 24 h", chartOnly: "Glukose und Belastungen, 24 h", effort: "Belastung", heart: "Herzfrequenz (bpm)", in2h: "{0} in 2 h", pending: "noch nicht bekannt", none: "Keine Belastung in 24 h erkannt.",
      calories: "Aktive Kalorien", steps: "Schritte", exercise: "Training", resting: "Ruhepuls", today: "heute", usual: "üblich: {0}",
      around: "Vor und nach einer Belastung", gap: "Abweichung von der Glukose zu Beginn, in {0}", median: "Median", half: "Jede zweite Belastung", start: "Beginn",
    },
    temperature: {
      unusual: "Ungewöhnliche Temperatur", usual: "Übliche Temperatur", others: "Ungewöhnliche Werte", fine: "Übliche Werte", ago: "vor {0} Std. gemessen", days: "vor {0} Tagen gemessen", compared: "{0} gegenüber sonst",
      none: "Keine Temperatur in 14 Tagen erfasst.", notice: "Außerhalb der üblichen Werte: {0}.", illness: "Eine Erkrankung kann der Grund sein. Befolgen Sie die Anweisungen Ihres Behandlungsteams für solche Tage.",
      chart: "Temperatur, 14 Tage", personal: "Übliche Werte aus 28 Tagen", general: "Allgemeiner Richtwert: {0} – {1}", signs: "Weitere Anzeichen", base: "üblich: {0}", learning: "{0} von 7 Tagen, die für den üblichen Wert nötig sind", note: "Die Karte vergleicht mit den eigenen Werten der Person. Sie stellt keine Diagnose.", today: "heute",
      names: { temperature: "Temperatur", resting_heart_rate: "Ruheherzfrequenz", respiratory_rate: "Atemfrequenz", heart_rate_variability: "Herzfrequenzvariabilität", oxygen_saturation: "Blutsauerstoff", glucose: "Mittlere Glukose, 24 h", rapid: "Schnelles Insulin, 24 h" },
    },
    cards: {
      entry: ["LibreLink Einnahme", "Kohlenhydrate und Insulin erfassen, mit Ihrem Verhältnis umgerechnet"],
      ratio: ["LibreLink Verhältnisse", "Kohlenhydratverhältnisse nach Tageszeit, für jeden Patienten"],
      activity: ["LibreLink Aktivität", "Belastungen, Herzfrequenz und Wirkung auf die Glukose"],
      temperature: ["LibreLink Temperatur", "Ungewöhnliche Temperatur und begleitende Anzeichen"],
    },
  },
};
for (const [code, more] of Object.entries(MORE_TEXT)) TEXT[code] = { ...TEXT[code], ...more, cards: { ...TEXT[code].cards, ...more.cards } };

const NBSP = "\u00a0";
const REFRESH_MS = 60000;
const RANGE_VARS = ["--ll-very-low", "--ll-low", "--ll-in-range", "--ll-high", "--ll-very-high"];

const language = (hass) => {
  const code = String(hass?.locale?.language || hass?.language || navigator.language || "en").slice(0, 2);
  return TEXT[code] ? code : "en";
};
const fill = (text, ...values) => text.replace(/\{(\d)\}/g, (_, index) => values[index]);
const escapeHtml = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const rangeOf = (g) => (g < 54 ? 0 : g < 70 ? 1 : g <= 180 ? 2 : g <= 250 ? 3 : 4);

/** Round percentages so that they add up to 100. */
const wholePercents = (shares) => {
  const whole = shares.map(Math.floor);
  const missing = Math.round(shares.reduce((a, b) => a + b, 0)) - whole.reduce((a, b) => a + b, 0);
  shares
    .map((share, index) => [share - whole[index], index])
    .sort((a, b) => b[0] - a[0])
    .slice(0, Math.max(0, missing))
    .forEach(([, index]) => (whole[index] += 1));
  return whole;
};

const STYLE = `
  :host { display: block; }
  ha-card {
    --ll-ink: var(--primary-text-color, #141414);
    --ll-muted: var(--secondary-text-color, #5a5f66);
    --ll-line: var(--divider-color, #dfe1e5);
    --ll-surface: var(--ha-card-background, var(--card-background-color, #fff));
    --ll-very-low: var(--librelink-very-low-color, #7a1230);
    --ll-low: var(--librelink-low-color, #c93a4f);
    --ll-in-range: var(--librelink-in-range-color, #1f8f78);
    --ll-high: var(--librelink-high-color, #e6a21a);
    --ll-very-high: var(--librelink-very-high-color, #b5500b);
    --ll-band: color-mix(in srgb, var(--ll-in-range) 13%, transparent);
    --ll-wide: color-mix(in srgb, var(--ll-in-range) 26%, transparent);
    --ll-narrow: color-mix(in srgb, var(--ll-in-range) 40%, transparent);
    --ll-good: #17705e;
    --ll-insulin: #6247c2; --ll-carbs: #5a5f66; --ll-sleep: #54698f; --ll-warm: #b5500b;
    --ll-effort: #0b7fa6; --ll-effort-soft: color-mix(in srgb, var(--ll-effort) 18%, transparent);
    display: block; box-sizing: border-box; padding: 20px; color: var(--ll-ink);
    font-variant-numeric: tabular-nums; container-type: inline-size;
  }
  ha-card.dark {
    --ll-very-low: var(--librelink-very-low-color, #b8325c);
    --ll-low: var(--librelink-low-color, #ee6b7d);
    --ll-in-range: var(--librelink-in-range-color, #3fb89c);
    --ll-high: var(--librelink-high-color, #f0b740);
    --ll-very-high: var(--librelink-very-high-color, #e07a2c);
    --ll-good: #62cfb5;
    --ll-insulin: #a892f5; --ll-carbs: #b4b9c0; --ll-sleep: #93a9d1; --ll-warm: #f0935a; --ll-effort: #4fb9dc;
  }
  .stack { display: flex; flex-direction: column; gap: 16px; }
  .tight { display: flex; flex-direction: column; gap: 8px; }
  .row { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
  .name { font-size: 15px; font-weight: 500; overflow-wrap: anywhere; }
  .now { display: flex; align-items: center; gap: 10px; }
  .value { font-size: 52px; font-weight: 500; line-height: 1; letter-spacing: -0.02em; }
  .stale .value { color: var(--ll-muted); }
  .side { text-align: right; min-width: 0; }
  .strong { font-size: 15px; font-weight: 500; line-height: 1.35; }
  .muted { font-size: 13px; color: var(--ll-muted); line-height: 1.35; }
  .small { font-size: 12px; color: var(--ll-muted); line-height: 1.35; }
  .lead { font-size: 17px; font-weight: 500; line-height: 1.35; }
  .rule { border-top: 1px solid var(--ll-line); padding-top: 12px; }
  .tabs { display: flex; gap: 4px; border-bottom: 1px solid var(--ll-line); }
  .tabs button {
    font: inherit; font-size: 14px; min-height: 44px; padding: 0 12px; margin-bottom: -1px;
    background: none; border: 0; border-bottom: 2px solid transparent; color: var(--ll-muted); cursor: pointer;
  }
  .tabs button[aria-selected="true"] { color: var(--ll-ink); font-weight: 500; border-bottom-color: var(--primary-color, #0b7fa6); }
  .tabs button:focus-visible, .chart:focus-visible { outline: 2px solid var(--primary-color, #0b7fa6); outline-offset: 2px; border-radius: 4px; }
  .bar { display: flex; gap: 2px; height: 14px; border-radius: 4px; overflow: hidden; }
  .bar.thin { height: 10px; }
  .bar i, .column i { display: block; min-width: 3px; min-height: 3px; }
  .legend { display: grid; grid-template-columns: repeat(5, auto); justify-content: space-between; gap: 6px; }
  .legend i { display: block; width: 16px; height: 4px; border-radius: 2px; margin-bottom: 5px; }
  .three { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
  .figure { font-size: 20px; font-weight: 500; line-height: 1.35; }
  .week { display: grid; grid-template-columns: minmax(0, 1fr) auto 68px 52px; gap: 10px; align-items: baseline; margin-bottom: 6px; }
  .week > :not(:first-child) { text-align: right; }
  .key { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 16px; }
  .key span { display: inline-flex; align-items: center; gap: 8px; }
  .key i { display: inline-block; width: 20px; height: 3px; background: var(--ll-in-range); }
  .key i.dots { height: 0; background: none; border-top: 2px dotted var(--ll-muted); }
  .key i.box { width: 14px; height: 14px; border-radius: 2px; }
  svg { display: block; width: 100%; }
  svg text { font-family: inherit; font-size: 12px; fill: var(--ll-muted); }
  .chart { position: relative; touch-action: pan-y; }
  .tip {
    position: absolute; top: 0; pointer-events: none; white-space: nowrap; font-size: 13px; font-weight: 500;
    padding: 4px 8px; border-radius: 6px; border: 1px solid var(--ll-line); background: var(--ll-surface); color: var(--ll-ink);
  }
  .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 16px 20px; }
  .metrics .figure { font-size: 26px; line-height: 1.2; }
  .body { display: flex; flex-direction: column; gap: 24px; border-top: 1px solid var(--ll-line); padding-top: 20px; }
  .goals { display: flex; gap: 14px; height: 300px; }
  .column { width: 34px; flex-shrink: 0; display: flex; flex-direction: column; gap: 2px; border-radius: 6px; overflow: hidden; }
  .goals ul { flex: 1; min-width: 0; margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; justify-content: space-between; }
  .goals li { display: flex; justify-content: space-between; gap: 8px; }
  .goals .label { display: flex; align-items: center; gap: 6px; font-size: 14px; font-weight: 500; }
  .goals .label i { width: 10px; height: 10px; border-radius: 2px; flex-shrink: 0; }
  .goals .result { text-align: right; }
  .goals .result b { display: block; font-size: 18px; font-weight: 500; }
  .met { font-size: 12px; color: var(--ll-good); }
  .miss { font-size: 12px; font-weight: 500; color: var(--ll-low); }
  .days { display: grid; grid-template-columns: repeat(auto-fill, minmax(88px, 1fr)); gap: 12px; }
  .notice { font-size: 14px; line-height: 1.45; color: var(--ll-ink); background: var(--ll-band); border-radius: 8px; padding: 10px 12px; }
  svg .units { fill: var(--ll-insulin); font-weight: 500; }
  .key i.sample { width: 8px; height: 14px; border-radius: 2px; box-sizing: border-box; }
  .wrap { flex-wrap: wrap; align-items: flex-end; }
  .inline { display: flex; gap: 4px; }
  .field { display: flex; flex-direction: column; gap: 6px; min-width: 0; }
  .field label { font-size: 13px; color: var(--ll-muted); }
  input, select, .button, .choice button { font: inherit; color: var(--ll-ink); box-sizing: border-box; min-height: 44px; }
  input, select { min-width: 0; padding: 0 10px; font-size: 16px; background: var(--ll-surface); border: 1px solid var(--ll-line); border-radius: 8px; color-scheme: light; }
  .dark input, .dark select { color-scheme: dark; }
  input:focus-visible, select:focus-visible, .button:focus-visible, .choice button:focus-visible { outline: 2px solid var(--primary-color, #0b7fa6); outline-offset: 2px; }
  .pair { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
  .amount { display: flex; align-items: baseline; gap: 6px; padding: 8px 12px; border: 1px solid var(--ll-line); border-radius: 10px; }
  .amount:focus-within { border-color: var(--primary-color, #0b7fa6); box-shadow: 0 0 0 1px var(--primary-color, #0b7fa6); }
  .amount.computed { border-style: dashed; }
  .amount input { width: 100%; padding: 0; border: 0; background: none; font-size: 34px; font-weight: 500; letter-spacing: -0.02em; outline: 0; }
  .amount input::placeholder { color: var(--ll-muted); opacity: 0.55; }
  .amount span { font-size: 16px; color: var(--ll-muted); }
  .state { min-height: 17px; }
  .button { padding: 0 16px; font-size: 15px; font-weight: 500; background: none; border: 1px solid var(--ll-line); border-radius: 8px; cursor: pointer; }
  .button.main { background: var(--primary-color, #0b7fa6); border-color: transparent; color: var(--text-primary-color, #fff); }
  .button:disabled { background: var(--ll-line); color: var(--ll-muted); cursor: default; }
  .button.plain { min-width: 44px; padding: 0 8px; border: 0; background: none; color: var(--ll-effort); }
  .choice { display: inline-flex; align-self: flex-start; flex-wrap: wrap; border: 1px solid var(--ll-line); border-radius: 8px; overflow: hidden; }
  .choice button { padding: 0 14px; font-size: 14px; border: 0; background: none; color: var(--ll-muted); cursor: pointer; }
  .choice button[aria-pressed="true"] { background: var(--ll-effort-soft); color: var(--ll-ink); font-weight: 500; }
  [role="status"]:empty { display: none; }
  .problem { font-size: 14px; color: var(--ll-low); }
  .notice .row + .small { margin-top: 6px; }
  .notice.warm { background: color-mix(in srgb, var(--ll-warm) 14%, transparent); }
  .list { margin: 0; padding: 0; list-style: none; }
  .list li { display: grid; grid-template-columns: minmax(52px, auto) 1fr auto; align-items: center; gap: 8px; min-height: 44px; border-top: 1px solid var(--ll-line); font-size: 14px; }
  .clock { display: flex; gap: 2px; height: 46px; border-radius: 8px; overflow: hidden; }
  .clock i { display: flex; align-items: center; justify-content: center; min-width: 2px; overflow: hidden; font-size: 13px; font-style: normal; font-weight: 500; white-space: nowrap; background: var(--ll-effort-soft); }
  .clock i.active { background: var(--ll-effort); color: var(--ll-surface); }
  .range { display: grid; grid-template-columns: minmax(92px, 1fr) auto minmax(56px, 0.8fr) auto 44px; align-items: center; gap: 8px; padding: 8px 0; border-top: 1px solid var(--ll-line); font-size: 14px; }
  .range input[type="time"] { padding: 0 6px; text-align: center; }
  .range input[type="time"]::-webkit-calendar-picker-indicator { display: none; }
  .sign { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 4px 12px; align-items: baseline; }
  .sign.stale { opacity: 0.6; }
  .track { grid-column: 1 / -1; position: relative; height: 12px; border-radius: 6px; background: color-mix(in srgb, var(--ll-line) 55%, transparent); }
  .track u { position: absolute; inset: 0 33.3%; border-radius: 3px; background: var(--ll-wide); }
  .track b { position: absolute; top: -2px; width: 16px; height: 16px; margin-left: -8px; box-sizing: border-box; border-radius: 50%; border: 2px solid var(--ll-surface); background: var(--ll-in-range); }
  .track b.outside { background: var(--ll-warm); }
  @container (min-width: 700px) {
    .body { flex-direction: row; gap: 32px; }
    .body > :first-child { flex: 0 0 280px; }
    .body > :last-child { flex: 1; min-width: 0; }
    .days { grid-template-columns: repeat(7, minmax(0, 1fr)); }
  }
`;

class LibreLinkCard extends HTMLElement {
  static view = "full";
  static command = "librelink/report";

  static getStubConfig(hass) {
    const entity = Object.values(hass?.entities || {}).find(
      (entry) => entry.platform === "librelink" && entry.translation_key === "glucose"
    );
    return { entity: entity?.entity_id || "" };
  }

  static getConfigForm() {
    const schema = [
      {
        name: "entity",
        required: true,
        selector: {
          entity: { filter: { integration: "librelink", domain: "sensor", device_class: "blood_glucose_concentration" } },
        },
      },
      { name: "title", selector: { text: {} } },
    ];
    const t = TEXT[language(document.querySelector("home-assistant")?.hass)];
    if (this.view === "full")
      schema.push({
        name: "view",
        selector: { select: { mode: "dropdown", options: Object.entries(t.tabs).map(([value, label]) => ({ value, label })) } },
      });
    if (this.view === "compact")
      schema.push({ name: "hours", selector: { number: { min: 1, max: 24, mode: "box", unit_of_measurement: "h" } } });
    if (this.view === "full" || this.view === "day") schema.push({ name: "show_sensor", selector: { boolean: {} } });
    return { schema, computeLabel: (item) => t.form[item.name] || item.name };
  }

  setConfig(config) {
    if (config.entity && typeof config.entity !== "string") throw new Error("entity must be an entity ID");
    if (config.view && !TEXT.en.tabs[config.view]) throw new Error("view must be day, weeks or report");
    this._config = { hours: 4, show_sensor: true, ...config };
    this._tab = config.view || "day";
    this._report = undefined;
    this._error = undefined;
    this._requested = undefined;
    if (this._hass) this._update();
  }

  set hass(hass) {
    const previous = this._hass;
    this._hass = hass;
    if (!this._config) return;
    const entity = this._config.entity;
    const state = hass.states[entity];
    const changed =
      !previous ||
      previous.states[entity] !== state ||
      previous.themes !== hass.themes ||
      previous.locale !== hass.locale;
    if (changed || Date.now() - (this._requested || 0) > REFRESH_MS) this._update();
  }

  getCardSize() {
    return { compact: 3, day: 10, weeks: 11, report: 14, full: 11, entry: 9, ratio: 10, activity: 13, temperature: 12 }[this.constructor.view];
  }

  getGridOptions() {
    return this.constructor.view === "report" ? { columns: "full", min_columns: 6 } : { columns: 12, min_columns: 6 };
  }

  connectedCallback() {
    this._timer = setInterval(() => this._hass && this._update(), REFRESH_MS);
    this._observer = new ResizeObserver(() => {
      const width = Math.round(this._card?.clientWidth || 0);
      if (width && width !== this._width) this._render();
    });
    this._observer.observe(this);
    this._refresh = () => this._hass && this._config && this._update();
    window.addEventListener("librelink-changed", this._refresh);
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    this._observer?.disconnect();
    window.removeEventListener("librelink-changed", this._refresh);
  }

  async _update() {
    const entity = this._config.entity;
    if (!entity || !this._hass.states[entity]) return this._render();
    const request = (this._requested = Date.now());
    if (!this._report) this._render();
    try {
      const report = await this._hass.callWS({ type: this.constructor.command, entity_id: entity });
      if (entity !== this._config.entity || request < this._requested) return;
      this._report = report;
      this._error = undefined;
    } catch (error) {
      this._error = error?.message || String(error);
    }
    this._render();
  }

  // --- formatting -------------------------------------------------------

  get _t() {
    return TEXT[language(this._hass)];
  }
  _number(value, digits = 0) {
    return new Intl.NumberFormat(this._hass?.locale?.language || "en", {
      minimumFractionDigits: digits,
      maximumFractionDigits: digits,
      useGrouping: false,
    }).format(value + 0); // + 0 turns a negative zero into zero
  }
  get _mmol() {
    return this._hass.states[this._config.entity]?.attributes.unit_of_measurement === "mmol/L";
  }
  get _unit() {
    return this._mmol ? "mmol/L" : "mg/dL";
  }
  _glucose(value) {
    return this._mmol ? this._number(value / 18.0182, 1) : this._number(Math.round(value));
  }
  _signed(value, format) {
    const text = format(Math.abs(value));
    return Number(text.replace(",", ".")) === 0 ? `±${text}` : `${value > 0 ? "+" : "−"}${text}`;
  }
  _percent(value) {
    return `${this._number(value)}${NBSP}%`;
  }
  _date(value, options) {
    return new Intl.DateTimeFormat(this._hass?.locale?.language || "en", {
      timeZone: this._hass?.config?.time_zone,
      ...options,
    }).format(value);
  }
  _time(seconds) {
    const format = this._hass?.locale?.time_format;
    return this._date(new Date(seconds * 1000), {
      hour: "2-digit",
      minute: "2-digit",
      ...(format === "12" ? { hour12: true } : format === "24" ? { hourCycle: "h23" } : {}),
    });
  }

  // --- drawing ----------------------------------------------------------

  _curve(values, { height, from = 40, to = 260, left = 0, right = 0, top = 6, bottom = 18, axis = true, ticks = [], stroke = 2.4, tip = true, width, label = "", bands = [] }) {
    const span = width - left - right;
    const X = (index) => left + (span * index) / Math.max(1, values.length - 1);
    const Y = (g) => top + (height - top - bottom) * (1 - (Math.min(to, Math.max(from, g)) - from) / (to - from));
    let out = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${escapeHtml(label)}">`;
    out += `<rect x="${left}" y="${Y(180)}" width="${span}" height="${Y(70) - Y(180)}" fill="var(--ll-band)"/>`;
    for (const [a, b] of bands) out += `<rect x="${X(a)}" y="${top}" width="${Math.max(3, X(b) - X(a))}" height="${height - top - bottom}" fill="var(--ll-effort-soft)"/>`;
    if (axis) for (const g of [70, 180]) out += `<text x="${left - 6}" y="${Y(g) + 4}" text-anchor="end">${this._glucose(g)}</text>`;
    for (const [index, text, anchor = "middle"] of ticks) out += `<text x="${X(index)}" y="${height - 3}" text-anchor="${anchor}">${text}</text>`;
    let points = [];
    let zone = -1;
    const flush = () => {
      if (points.length > 1)
        out += `<polyline points="${points.join(" ")}" fill="none" stroke="var(${RANGE_VARS[zone]})" stroke-width="${stroke}" stroke-linejoin="round" stroke-linecap="round"/>`;
    };
    let last = -1;
    values.forEach((g, index) => {
      if (g == null) {
        flush();
        points = [];
        zone = -1;
        return;
      }
      last = index;
      const point = `${X(index).toFixed(1)},${Y(g).toFixed(1)}`;
      points.push(point);
      if (zone < 0) zone = rangeOf(g);
      else if (rangeOf(g) !== zone) {
        flush();
        points = [point];
        zone = rangeOf(g);
      }
    });
    flush();
    if (tip && last >= 0)
      out += `<circle cx="${X(last)}" cy="${Y(values[last])}" r="5" fill="var(${RANGE_VARS[rangeOf(values[last])]})" stroke="var(--ll-surface)" stroke-width="2"/>`;
    return `${out}<line class="cursor" y1="${top}" y2="${height - bottom}" stroke="var(--ll-muted)" stroke-width="1" visibility="hidden"/></svg>`;
  }

  _hourTicks(end, slots, step) {
    const ticks = [];
    for (let index = 0; index < slots; index += 1) {
      const date = new Date((end - (slots - index) * 300) * 1000);
      const [hour, minute] = this._date(date, { hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).split(":").map((part) => parseInt(part, 10));
      if (minute < 5 && hour % step === 0) ticks.push([index, `${hour}${NBSP}h`, index < 12 ? "start" : index > slots - 12 ? "end" : "middle"]);
    }
    return ticks;
  }

  _bar(ranges, thin = false) {
    const parts = ranges.map((share, index) => (share > 0 ? `<i style="flex: ${share} 1 0; background: var(${RANGE_VARS[index]})"></i>` : ""));
    return `<div class="bar${thin ? " thin" : ""}" aria-hidden="true">${parts.join("")}</div>`;
  }

  _arrow(trend) {
    if (!trend) return "";
    const angle = [90, 45, 0, -45, -90][trend - 1];
    return `<svg viewBox="0 0 24 24" style="width: 32px; height: 32px; flex-shrink: 0" role="img" aria-label="${this._t.trends[trend - 1]}"><g transform="rotate(${angle} 12 12)" stroke="currentColor" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h17M14 6l6 6-6 6"/></g></svg>`;
  }

  // --- views ------------------------------------------------------------

  _head() {
    const t = this._t;
    const { reading } = this._report;
    const state = this._hass.states[this._config.entity];
    const usable = state && !["unavailable", "unknown"].includes(state.state);
    if (!reading) return `<div class="row stale"><div class="value">–</div><div class="side muted">${t.noReading}</div></div>`;
    const minutes = reading.timestamp ? Math.max(0, Math.floor((Date.now() / 1000 - reading.timestamp) / 60)) : null;
    const age =
      minutes == null ? this._unit : minutes < 120 ? fill(t.measured, this._unit, minutes) : fill(t.measuredLong, this._unit, Math.floor(minutes / 60));
    const parts = [];
    if (usable && reading.trend) parts.push(t.trends[reading.trend - 1]);
    if (usable && reading.change != null) parts.push(fill(t.change, this._signed(reading.change, (v) => this._glucose(v))));
    return `<div class="row${usable ? "" : " stale"}">
      <div class="now"><span class="value">${this._glucose(reading.glucose)}</span>${usable ? this._arrow(reading.trend) : ""}</div>
      <div class="side"><div class="strong">${usable ? parts.join(", ") : t.stale}</div><div class="muted">${age}</div></div>
    </div>`;
  }

  _compact(width) {
    const slots = Math.min(24, Math.max(1, Number(this._config.hours) || 4)) * 12;
    const values = this._report.day.slice(-slots);
    return this._head() + this._chart(values, { height: 72, width, bottom: 4, right: 6, axis: false, label: fill(this._t.curve, slots / 12), ...this._withIntakes(slots, { width, left: 0, right: 6, ticks: [] }) });
  }

  _chart(values, options) {
    this._scrub = { values, left: options.left || 0, right: options.right || 0, extra: options.extra };
    return `<div class="chart" tabindex="0">${this._curve(values, options)}${options.below || ""}<div class="tip" hidden></div></div>`;
  }

  _day(width) {
    const t = this._t;
    const { day, end, last_24h: now, previous_24h: before, sensor } = this._report;
    if (!now) return `<div class="notice">${t.noHistory}</div>`;
    const left = this._mmol ? 34 : 28;
    const shares = wholePercents(now.ranges);
    const limits = [54, 70, 180, 250].map((g) => this._glucose(g));
    const bounds = [`< ${limits[0]}`, `${limits[0]}–${limits[1]}`, `${limits[1]}–${limits[2]}`, `${limits[2]}–${limits[3]}`, `> ${limits[3]}`];
    const compare = before?.reliable && now.reliable;
    const legend = t.ranges
      .map((name, index) => `<div><i style="background: var(${RANGE_VARS[index]})"></i><div class="strong">${this._percent(shares[index])}</div><div class="small">${name}</div><div class="small">${bounds[index]}</div></div>`)
      .join("");
    const figure = (label, value, detail) => `<div><div class="muted">${label}</div><div class="figure">${value}</div><div class="small">${detail}</div></div>`;
    const [intakeKey, intakeFigures] = this._intakeSummary(figure);
    let footer = "";
    if (sensor && this._config.show_sensor !== false) {
      const age = Math.floor((Date.now() / 1000 - sensor.activation) / 86400) + 1;
      const until = sensor.lifetime && new Date((sensor.activation + sensor.lifetime * 86400) * 1000);
      footer = `<div class="row rule muted"><span>${sensor.lifetime ? fill(t.sensorDay, age, sensor.lifetime) : fill(t.sensorAge, age)}</span>${
        until ? `<span class="side">${fill(t.sensorEnd, this._date(until, { weekday: "short", day: "numeric", month: "short" }))}</span>` : ""
      }</div>`;
    }
    return `${this._chart(day, { height: 190, width, left, right: 8, to: Math.max(260, now.max + 10), label: fill(t.curve, 24), ...this._withIntakes(day.length, { width, left, right: 8, ticks: this._hourTicks(end, day.length, 6) }) })}${intakeKey}
      ${now.reliable ? "" : `<div class="notice">${fill(t.collecting, this._percent(now.coverage))}</div>`}
      <div class="tight"><div class="row"><span class="strong">${t.tir24}</span>${
        compare ? `<span class="muted">${fill(t.vsYesterday, this._signed(shares[2] - wholePercents(before.ranges)[2], (v) => this._number(v)))}</span>` : ""
      }</div>${this._bar(shares)}<div class="legend">${legend}</div></div>
      <div class="three">${figure(t.mean, this._glucose(now.mean), compare ? `${this._signed(now.mean - before.mean, (v) => this._glucose(v))}` : t.over24)}${figure(t.min, this._glucose(now.min), t.over24)}${figure(t.max, this._glucose(now.max), t.over24)}</div>${intakeFigures}${footer}`;
  }

  _weeks(width) {
    const t = this._t;
    const { weeks, end, median_week: current, median_previous_week: previous } = this._report;
    if (!weeks[0]) return `<div class="notice">${t.noHistory}</div>`;
    let lead = "";
    if (weeks[0].reliable && weeks[1]?.reliable) {
      const minutes = Math.round(((weeks[0].ranges[2] - weeks[1].ranges[2]) * 14.4) / 5) * 5;
      const size = Math.abs(minutes);
      const length = size >= 60 ? `${Math.floor(size / 60)}${NBSP}h${size % 60 ? `${NBSP}${String(size % 60).padStart(2, "0")}` : ""}` : `${size}${NBSP}min`;
      lead = `<div><div class="lead">${minutes ? fill(minutes > 0 ? t.more : t.less, length) : t.same}</div><div class="muted">${t.vsWeek}</div></div>`;
    } else lead = `<div class="notice">${fill(t.collecting, this._percent(weeks[0].coverage))}</div>`;
    const short = (seconds) => this._date(new Date(seconds * 1000), { day: "numeric", month: "short" });
    const rows = weeks
      .map((week, index) => {
        if (!week) return "";
        const stop = end - index * 604800;
        const shares = wholePercents(week.ranges);
        const perDay = this._perDay(this._report.intakes?.weeks[index]);
        return `<div><div class="week"><span class="${index ? "muted" : "strong"}">${short(stop - 604800 + 86400)} – ${short(stop - 300)}</span><span class="muted">${t.avg} ${this._glucose(week.mean)}</span><span class="muted">${t.cv} ${this._percent(week.cv)}</span><span class="strong">${this._percent(shares[2])}</span></div>${this._bar(shares, index > 0)}${perDay ? `<div class="small" style="margin-top: 5px">${fill(t.perDay, perDay)}</div>` : ""}</div>`;
      })
      .join("");
    const height = 170;
    const left = this._mmol ? 34 : 28;
    const top = Math.max(240, ...current.filter((g) => g != null), ...previous.filter((g) => g != null));
    const X = (index) => left + ((width - left - 8) * index) / 48;
    const Y = (g) => 6 + 146 * (1 - (Math.min(top, Math.max(50, g)) - 50) / (top - 50));
    let svg = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${t.medianDay}"><rect x="${left}" y="${Y(180)}" width="${width - left - 8}" height="${Y(70) - Y(180)}" fill="var(--ll-band)"/>`;
    for (const g of [70, 180]) svg += `<text x="${left - 6}" y="${Y(g) + 4}" text-anchor="end">${this._glucose(g)}</text>`;
    svg += this._hourAxis(X, height, 12);
    if (previous.some((g) => g != null)) svg += this._line(previous, X, Y, 'stroke="var(--ll-muted)" stroke-width="2" stroke-dasharray="2 5"');
    svg += `${this._line(current, X, Y, 'stroke="var(--ll-in-range)" stroke-width="3"')}</svg>`;
    return `${lead}<div class="stack" style="gap: 14px">${rows}</div><div class="tight"><div class="strong">${t.medianDay}</div>${svg}<div class="key muted"><span><i></i>${t.last7}</span><span><i class="dots"></i>${t.prev7}</span></div></div>`;
  }

  _hourAxis(X, height, step) {
    let out = "";
    for (let half = 0; half <= 48; half += step)
      out += `<text x="${X(half)}" y="${height - 3}" text-anchor="${half === 0 ? "start" : half === 48 ? "end" : "middle"}">${half / 2}${NBSP}h</text>`;
    return out;
  }

  /** Smooth across midnight and leave gaps where nothing was measured. */
  _smooth(values) {
    const out = values.map((value, index) => {
      if (value == null) return null;
      const before = values[(index + 47) % 48] ?? value;
      const after = values[(index + 1) % 48] ?? value;
      return (before + 2 * value + after) / 4;
    });
    return [...out, out[0]];
  }
  _line(values, X, Y, style) {
    const runs = [[]];
    this._smooth(values).forEach((g, index) => (g == null ? runs.push([]) : runs[runs.length - 1].push(`${X(index).toFixed(1)},${Y(g).toFixed(1)}`)));
    return runs
      .filter((run) => run.length > 1)
      .map((run) => `<polyline points="${run.join(" ")}" fill="none" ${style} stroke-linejoin="round" stroke-linecap="round"/>`)
      .join("");
  }
  _area(low, high, X, Y, color) {
    const lows = this._smooth(low);
    const highs = this._smooth(high);
    let out = "";
    let run = [];
    const flush = () => {
      if (run.length > 1)
        out += `<polygon points="${run.map((i) => `${X(i).toFixed(1)},${Y(highs[i]).toFixed(1)}`).join(" ")} ${run
          .slice()
          .reverse()
          .map((i) => `${X(i).toFixed(1)},${Y(lows[i]).toFixed(1)}`)
          .join(" ")}" fill="${color}"/>`;
      run = [];
    };
    for (let index = 0; index <= 48; index += 1) lows[index] == null ? flush() : run.push(index);
    flush();
    return out;
  }

  _reportView(width) {
    const t = this._t;
    const { last_14d: now, previous_14d: before, profile, days, lab, end } = this._report;
    if (!now) return `<div class="notice">${t.noHistory}</div>`;
    const compare = now.reliable && before?.reliable;
    const metric = (label, value, detail) => `<div><div class="muted">${label}</div><div class="figure">${value}</div><div class="small">${detail}</div></div>`;
    const labDate = lab?.date && this._date(new Date(`${lab.date}T12:00:00Z`), { day: "numeric", month: "short", year: "numeric" });
    const metrics = [
      metric(t.gmi, now.reliable ? `${this._number(now.gmi, 1)}${NBSP}%` : "–", !now.reliable ? t.unavailable : compare ? fill(t.vs14, this._signed(now.gmi - before.gmi, (v) => this._number(v, 1))) : ""),
      metric(t.lab, lab ? `${this._number(lab.value, 1)}${NBSP}%` : "–", lab ? (labDate ? fill(t.labDate, labDate) : "") : t.labMissing),
      metric(t.meanGlucose, this._glucose(now.mean), compare ? fill(t.vs14, this._signed(now.mean - before.mean, (v) => this._glucose(v))) : this._unit),
      metric(t.variability, this._percent(now.cv), t.cvTarget),
      metric(t.coverage, this._percent(now.coverage), t.coverageTarget),
      ...this._extraMetrics(metric),
    ].join("");

    const raw = now.ranges;
    const shares = wholePercents(raw);
    const goals = [
      [t.ranges[4], `> ${this._glucose(250)}`, shares[4], raw[4] < 5, "< 5 %", 4],
      [t.high, `> ${this._glucose(180)}`, shares[3] + shares[4], raw[3] + raw[4] < 25, "< 25 %", 3],
      [t.ranges[2], `${this._glucose(70)}–${this._glucose(180)}`, shares[2], raw[2] > 70, "> 70 %", 2],
      [t.low, `< ${this._glucose(70)}`, shares[0] + shares[1], raw[0] + raw[1] < 4, "< 4 %", 1],
      [t.ranges[0], `< ${this._glucose(54)}`, shares[0], raw[0] < 1, "< 1 %", 0],
    ]
      .map(([name, bound, share, met, goal, index]) => `<li><div><div class="label"><i style="background: var(${RANGE_VARS[index]})"></i>${name}</div><div class="small">${bound} ${this._unit}</div></div><div class="result"><b>${this._percent(share)}</b><span class="${now.reliable ? (met ? "met" : "miss") : "small"}">${now.reliable && met ? t.met : t.goal} ${goal}</span></div></li>`)
      .join("");
    const column = [4, 3, 2, 1, 0].map((index) => (shares[index] ? `<i style="flex: ${shares[index]} 1 0; background: var(${RANGE_VARS[index]})"></i>` : "")).join("");

    const chartWidth = width >= 700 ? width - 312 : width;
    const height = 300;
    const left = 34;
    const X = (index) => left + ((chartWidth - left - 8) * index) / 48;
    const top = Math.max(300, ...profile[4].filter((g) => g != null));
    const Y = (g) => 8 + 266 * (1 - (Math.min(top, Math.max(40, g)) - 40) / (top - 40));
    let svg = `<svg viewBox="0 0 ${chartWidth} ${height}" height="${height}" role="img" aria-label="${t.title14}">${this._area(profile[0], profile[4], X, Y, "var(--ll-wide)")}${this._area(profile[1], profile[3], X, Y, "var(--ll-narrow)")}`;
    for (const g of [70, 180]) svg += `<line x1="${left}" x2="${chartWidth - 8}" y1="${Y(g)}" y2="${Y(g)}" stroke="var(--ll-good)" stroke-width="1.5"/>`;
    for (const g of [54, 70, 180, 250]) svg += `<text x="${left - 6}" y="${Y(g) + 4}" text-anchor="end">${this._glucose(g)}</text>`;
    svg += `${this._line(profile[2], X, Y, 'stroke="var(--ll-ink)" stroke-width="3"')}${this._hourAxis(X, height, chartWidth > 420 ? 6 : 12)}</svg>`;

    const columns = width >= 700 ? 7 : Math.floor((width + 12) / 100);
    const dayWidth = Math.floor((width - 12 * (columns - 1)) / columns);
    const daily = days
      .map((day, index) => [day, this._report.intakes?.days[index]])
      .filter(([day]) => day.in_range != null)
      .map(([day, total]) => {
        const date = this._date(new Date(`${day.date}T12:00:00Z`), { weekday: "short", day: "numeric", timeZone: "UTC" });
        return `<div><div class="row small" style="gap: 4px"><span>${date}</span><b style="color: var(--ll-ink); font-weight: 500">${this._percent(day.in_range)}</b></div>${this._curve(day.values, { width: dayWidth, height: 44, to: 300, top: 2, bottom: 2, stroke: 1.8, axis: false, tip: false, label: date })}${total ? `<div class="small">${this._join([total.carbs ? `${this._number(total.carbs)}${NBSP}g` : "", total.rapid + total.basal ? `${this._short(total.rapid + total.basal)}${NBSP}${this._units}` : ""])}</div>` : ""}</div>`;
      })
      .join("");
    const range = `${this._date(new Date((end - 1209600) * 1000), { day: "numeric", month: "short" })} – ${this._date(new Date(end * 1000), { day: "numeric", month: "short", year: "numeric" })}`;
    return `<div class="row"><span class="lead">${t.title14}</span><span class="muted side">${range}, ${this._unit}</span></div>
      ${now.reliable ? "" : `<div class="notice">${fill(t.collecting, this._percent(now.coverage))}</div>`}
      <div class="metrics">${metrics}</div>
      <div class="body"><div class="goals"><div class="column" aria-hidden="true">${column}</div><ul>${goals}</ul></div>
      <div class="tight">${svg}<div class="key muted"><span><i style="background: var(--ll-ink)"></i>${t.median}</span><span><i class="box" style="background: var(--ll-narrow)"></i>${t.half}</span><span><i class="box" style="background: var(--ll-wide)"></i>${t.most}</span></div></div></div>
      ${daily ? `<div class="tight rule"><div class="strong">${t.daily}</div><div class="days">${daily}</div></div>` : ""}${this._sleepView(width)}
      <div class="muted">${t.note}</div>`;
  }

  // --- intakes and sleep, drawn only when the report contains them -------

  _duration(minutes) {
    const whole = Math.round(minutes);
    return `${Math.floor(whole / 60)}${NBSP}h${NBSP}${String(whole % 60).padStart(2, "0")}`;
  }
  /** Show a decimal only when there is one. */
  _short(value) {
    const rounded = Math.round(value * 10) / 10;
    return this._number(rounded, rounded % 1 ? 1 : 0);
  }
  get _units() {
    return language(this._hass) === "de" ? "E" : "U";
  }
  _join(parts) {
    const list = parts.filter(Boolean);
    return list.length === 2 ? fill(this._t.and, ...list) : list[0] || "";
  }
  _amounts(intake) {
    return this._join([
      intake.carbs ? `${this._short(intake.carbs)}${NBSP}g` : "",
      intake.insulin ? `${this._short(intake.insulin)}${NBSP}${this._units}${intake.kind === "basal" ? ` ${this._t.basalShort}` : ""}` : "",
    ]);
  }
  _perDay(total) {
    if (!total) return "";
    const insulin = (total.rapid + total.basal) / total.days;
    return this._join([insulin ? `${this._short(insulin)}${NBSP}${this._units}` : "", total.carbs ? `${this._number(total.carbs / total.days)}${NBSP}g` : ""]);
  }

  /** Return the chart options that add the intakes, or the plain hour axis. */
  _withIntakes(slots, { width, left, right, ticks }) {
    const end = this._report.end;
    const from = end - slots * 300;
    const events = (this._report.intakes?.events || []).filter((item) => item.t > from);
    if (!events.length) return { ticks };
    const span = width - left - right;
    const mid = 40;
    const height = ticks.length ? 98 : 78;
    let out = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${this._t.lanes}"><line x1="${left}" x2="${width - right}" y1="${mid}" y2="${mid}" stroke="var(--ll-line)"/>`;
    if (left) out += `<text x="${left - 6}" y="${mid - 8}" text-anchor="end">${this._units}</text><text x="${left - 6}" y="${mid + 17}" text-anchor="end">g</text>`;
    const last = { insulin: -99, carbs: -99 };
    const label = (key, value, x, y) => {
      if (x - last[key] < 24) return "";
      last[key] = x;
      return `<text${key === "insulin" ? ' class="units"' : ""} x="${Math.min(width - 14, Math.max(left + 10, x))}" y="${y}" text-anchor="middle">${this._short(value)}</text>`;
    };
    for (const item of events) {
      const x = left + (span * (item.t - from)) / (slots * 300);
      if (item.insulin) {
        const size = Math.max(4, Math.min(24, item.insulin * 2.4));
        out +=
          item.kind === "basal"
            ? `<rect x="${x - 3.25}" y="${mid - size}" width="6.5" height="${size - 1}" rx="2" fill="none" stroke="var(--ll-insulin)" stroke-width="1.5"/>`
            : `<rect x="${x - 4}" y="${mid - size - 1}" width="8" height="${size}" rx="2" fill="var(--ll-insulin)"/>`;
        out += label("insulin", item.insulin, x, mid - size - 5);
      }
      if (item.carbs) {
        const size = Math.max(4, Math.min(24, item.carbs * 0.3));
        out += `<rect x="${x - 4}" y="${mid + 1}" width="8" height="${size}" rx="2" fill="var(--ll-carbs)"/>${label("carbs", item.carbs, x, mid + size + 13)}`;
      }
    }
    for (const [index, text, anchor = "middle"] of ticks) out += `<text x="${left + (span * index) / (slots - 1)}" y="${height - 3}" text-anchor="${anchor}">${text}</text>`;
    const near = (index) => {
      const at = from + index * 300;
      const found = events.filter((item) => Math.abs(item.t - at) <= 900).map((item) => this._amounts(item));
      return found.length ? `  ${found.join(", ")}` : "";
    };
    return { ticks: [], bottom: 4, below: `${out}</svg>`, extra: near };
  }

  _intakeSummary(figure) {
    const { intakes } = this._report;
    const total = intakes?.last_24h;
    if (!intakes?.events.length || !total) return ["", ""];
    const t = this._t;
    const swatch = (name, style) => `<span><i class="sample" style="${style}"></i>${name}</span>`;
    const parts = [
      [t.rapid, total.rapid, this._units, "background: var(--ll-insulin)"],
      [t.basal, total.basal, this._units, "background: none; border: 1.5px solid var(--ll-insulin)"],
      [t.carbs, total.carbs, "g", "background: var(--ll-carbs)"],
    ].filter(([, value]) => value);
    return [
      `<div class="key small">${parts.map(([name, , , style]) => swatch(name, style)).join("")}</div>`,
      `<div class="three">${parts.map(([name, value, unit]) => figure(name, `${this._short(value)}${NBSP}${unit}`, t.over24)).join("")}</div>`,
    ];
  }

  _extraMetrics(metric) {
    const t = this._t;
    const total = this._report.intakes?.last_14d;
    const nights = (this._report.sleep || []).filter(Boolean);
    const insulin = total ? total.rapid + total.basal : 0;
    return [
      insulin ? metric(t.insulin, `${this._short(insulin / total.days)}${NBSP}${this._units}`, t.perLoggedDay) : "",
      total?.carbs ? metric(t.carbs, `${this._number(total.carbs / total.days)}${NBSP}g`, t.perLoggedDay) : "",
      nights.length ? metric(t.sleep, this._duration(nights.reduce((a, b) => a + b, 0) / nights.length), t.perNight) : "",
    ];
  }

  _sleepView(width) {
    const t = this._t;
    const { sleep, days } = this._report;
    if (!sleep) return "";
    const limit = 390;
    const nights = days.map((day, index) => ({ ...day, minutes: sleep[index] }));
    const known = nights.filter((night) => night.minutes && night.in_range != null);
    const short = known.filter((night) => night.minutes < limit);
    const long = known.filter((night) => night.minutes >= limit);
    const mean = (list) => this._percent(list.reduce((sum, night) => sum + night.in_range, 0) / list.length);
    const lead =
      short.length >= 3 && long.length >= 3
        ? `<div><div class="lead">${fill(t.sleepLead, mean(short), mean(long))}</div><div class="muted">${fill(t.sleepNote, short.length, known.length)}</div></div>`
        : "";
    const height = 190;
    const left = 34;
    const step = (width - left - 8) / nights.length;
    const bar = Math.min(30, step * 0.62);
    const wide = width > 560;
    const top = Math.max(600, ...sleep.map((minutes) => minutes || 0));
    const Y = (minutes) => 62 + 104 * (1 - minutes / top);
    const P = (share) => 8 + 40 * (1 - (Math.max(50, share) - 50) / 50);
    let svg = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${t.sleepChart}">`;
    for (const hours of [4, 8]) svg += `<line x1="${left}" x2="${width - 8}" y1="${Y(hours * 60)}" y2="${Y(hours * 60)}" stroke="var(--ll-line)"/><text x="${left - 6}" y="${Y(hours * 60) + 4}" text-anchor="end">${hours}${NBSP}h</text>`;
    svg += `<text x="${left - 6}" y="${P(70) + 4}" text-anchor="end">70</text><line x1="${left}" x2="${width - 8}" y1="${P(70)}" y2="${P(70)}" stroke="var(--ll-good)" stroke-dasharray="2 4"/>`;
    const runs = [[]];
    let dots = "";
    nights.forEach((night, index) => {
      const x = left + step * (index + 0.5);
      if (night.minutes) {
        svg += `<rect x="${x - bar / 2}" y="${Y(night.minutes)}" width="${bar}" height="${Y(0) - Y(night.minutes)}" rx="3" fill="var(--ll-sleep)" opacity="${night.minutes < limit ? 1 : 0.42}"/>`;
        if (wide) svg += `<text x="${x}" y="${Y(night.minutes) - 5}" text-anchor="middle">${this._duration(night.minutes)}</text>`;
      }
      if (wide || index % 2 === 0) svg += `<text x="${x}" y="${height - 4}" text-anchor="middle">${this._date(new Date(`${night.date}T12:00:00Z`), { ...(wide ? { weekday: "short" } : {}), day: "numeric", timeZone: "UTC" })}</text>`;
      if (night.in_range == null) runs.push([]);
      else {
        runs[runs.length - 1].push(`${x},${P(night.in_range)}`);
        dots += `<circle cx="${x}" cy="${P(night.in_range)}" r="4" fill="var(${night.in_range >= 70 ? "--ll-in-range" : "--ll-high"})"/>`;
      }
    });
    svg += `${runs.filter((run) => run.length > 1).map((run) => `<polyline points="${run.join(" ")}" fill="none" stroke="var(--ll-in-range)" stroke-width="1.5"/>`).join("")}${dots}</svg>`;
    return `<div class="stack rule"><div class="strong">${t.sleepTitle}</div>${lead}${svg}<div class="key small"><span><i class="box" style="background: var(--ll-sleep)"></i>${t.nightShort}</span><span><i class="box" style="background: var(--ll-sleep); opacity: 0.42"></i>${t.nightLong}</span><span><i></i>${t.tirPercent}</span></div></div>`;
  }

  // --- rendering --------------------------------------------------------

  _render() {
    if (!this._hass || !this._config) return;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: "open" });
      this.shadowRoot.innerHTML = `<style>${STYLE}</style><ha-card><div class="stack"></div></ha-card>`;
      this._card = this.shadowRoot.querySelector("ha-card");
      this._content = this._card.firstElementChild;
      this._content.addEventListener("click", (event) => {
        const tab = event.target.closest("[data-tab]");
        if (tab) this._select(tab.dataset.tab);
      });
      this._content.addEventListener("keydown", (event) => this._keys(event));
      this._content.addEventListener("pointermove", (event) => this._point(event));
      this._content.addEventListener("pointerleave", () => this._hideTip());
      this._content.addEventListener("focusout", () => this._hideTip());
    }
    this._card.classList.toggle("dark", Boolean(this._hass.themes?.darkMode));
    this._width = Math.round(this._card.clientWidth);
    const width = Math.max(240, (this._width || 400) - 40);
    this._content.innerHTML = this._markup(width);
    this._cursor = undefined;
  }

  _markup(width) {
    const t = this._t;
    const { entity, title } = this._config;
    if (!entity) return `<div class="notice">${t.noEntity}</div>`;
    if (!this._hass.states[entity]) return `<div class="notice">${fill(t.notFound, escapeHtml(entity))}</div>`;
    if (!this._report) return this._error ? `<div class="notice">${fill(t.error, escapeHtml(this._error))}</div>` : "";
    const view = this.constructor.view;
    const heading = title ? `<div class="name">${escapeHtml(title)}</div>` : "";
    const views = { day: () => this._day(width), weeks: () => this._weeks(width), report: () => this._reportView(width) };
    if (view === "compact") return heading + this._compact(width);
    if (view === "report") return heading + this._reportView(width);
    if (view !== "full") return heading + this._head() + views[view]();
    const tabs = Object.entries(t.tabs)
      .map(([key, label]) => `<button type="button" role="tab" data-tab="${key}" aria-selected="${key === this._tab}" tabindex="${key === this._tab ? 0 : -1}">${label}</button>`)
      .join("");
    return `${heading}${this._head()}<div class="tabs" role="tablist">${tabs}</div><div class="stack" role="tabpanel">${views[this._tab]()}</div>`;
  }

  _select(tab) {
    this._tab = tab;
    this._render();
    this._content.querySelector(`[data-tab="${tab}"]`)?.focus();
  }

  _keys(event) {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step) return;
    if (event.target.closest("[data-tab]")) {
      const tabs = Object.keys(TEXT.en.tabs);
      this._select(tabs[(tabs.indexOf(this._tab) + step + tabs.length) % tabs.length]);
    } else if (event.target.closest(".chart")) {
      event.preventDefault();
      const size = this._scrub.values.length;
      this._show(Math.min(size - 1, Math.max(0, (this._cursor ?? size - 1) + step)));
    }
  }

  _point(event) {
    const chart = event.target.closest?.(".chart");
    if (!chart) return this._hideTip();
    const box = chart.getBoundingClientRect();
    const { values, left, right } = this._scrub;
    const share = (event.clientX - box.left - left) / (box.width - left - right);
    this._show(Math.min(values.length - 1, Math.max(0, Math.round(share * (values.length - 1)))));
  }

  _show(index) {
    const chart = this._content.querySelector(".chart");
    if (!chart) return;
    this._cursor = index;
    const { values, left, right } = this._scrub;
    const width = chart.clientWidth;
    const x = left + ((width - left - right) * index) / (values.length - 1);
    const line = chart.querySelector(".cursor");
    line.setAttribute("x1", x);
    line.setAttribute("x2", x);
    line.setAttribute("visibility", "visible");
    const tip = chart.querySelector(".tip");
    const time = this._time(this._report.end - (values.length - index) * 300);
    tip.textContent = `${time}  ${values[index] == null ? "–" : `${this._glucose(values[index])} ${this._unit}`}${this._scrub.extra?.(index) || ""}`;
    tip.hidden = false;
    tip.style.left = `${Math.min(width - tip.offsetWidth, Math.max(0, x - tip.offsetWidth / 2))}px`;
  }

  _hideTip() {
    this._cursor = undefined;
    const chart = this._content?.querySelector(".chart");
    if (!chart) return;
    chart.querySelector(".cursor")?.setAttribute("visibility", "hidden");
    chart.querySelector(".tip").hidden = true;
  }
}

// --- cards added in 1.7 ---------------------------------------------------

const parseAmount = (text) => {
  const value = Number(String(text).trim().replace(",", "."));
  return Number.isFinite(value) && value > 0 ? value : null;
};
const clockText = (minute) => `${String(Math.floor(minute / 60) % 24).padStart(2, "0")}:${String(minute % 60).padStart(2, "0")}`;
const clockMinute = (text) => {
  const [hour, minute] = text.split(":").map(Number);
  return hour * 60 + minute;
};
/** Find the range that contains a minute; the last one runs past midnight. */
const ratioAt = (ranges, minute) => {
  if (!ranges?.length) return null;
  const sorted = [...ranges].sort((a, b) => a.start - b.start);
  const found = sorted.findLastIndex((range) => range.start <= minute);
  const index = found < 0 ? sorted.length - 1 : found;
  return { ...sorted[index], end: sorted[(index + 1) % sorted.length].start };
};
/** Let the other cards of the dashboard show a change at once. */
const announce = () => window.dispatchEvent(new Event("librelink-changed"));

/** A card with fields: a background refresh must not disturb typing. */
class LibreLinkForm extends LibreLinkCard {
  static command = "librelink/journal";

  _render(force = false) {
    if (!force && this.shadowRoot?.activeElement?.matches("input, select")) return;
    super._render();
    if (!this._bound && this._content) {
      this._bound = true;
      this._content.addEventListener("input", (event) => this._typed(event));
      this._content.addEventListener("change", (event) => this._changed(event));
      this._content.addEventListener("click", (event) => {
        const button = event.target.closest("button");
        if (button) this._pressed(button);
      });
    }
    this._sync();
  }
  _changed() {}
  _sync() {}
  _call(type, data) {
    return this._hass.callWS({ type: `librelink/${type}`, entity_id: this._config.entity, ...data });
  }
  get _minuteNow() {
    const [hour, minute] = this._date(new Date(), { hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).split(":").map((part) => parseInt(part, 10));
    return hour * 60 + minute;
  }
}

class EntryCard extends LibreLinkForm {
  static view = "entry";

  setConfig(config) {
    this._reset();
    super.setConfig(config);
  }
  _reset() {
    this._draft = { time: null, kind: "rapid", carbs: "", insulin: "", driver: null, fixed: false };
  }
  get _minute() {
    return this._draft.time ?? this._minuteNow;
  }
  get _ratio() {
    return ratioAt(this._report?.ratios, this._minute);
  }

  /** Convert the field typed first into the other one. */
  _convert() {
    const draft = this._draft;
    const ratio = this._ratio;
    if (draft.kind === "basal" || draft.fixed || !draft.driver || !ratio) return;
    const value = parseAmount(draft[draft.driver]);
    if (draft.driver === "carbs") {
      const step = this._report.step;
      const units = value && Math.round(value / ratio.grams / step) * step;
      draft.insulin = units ? this._short(units) : "";
    } else draft.carbs = value ? this._number(Math.round(value * ratio.grams)) : "";
  }

  _markup() {
    const t = this._t;
    const e = t.entry;
    const { entity, title } = this._config;
    if (!entity) return `<div class="notice">${t.noEntity}</div>`;
    if (!this._hass.states[entity]) return `<div class="notice">${fill(t.notFound, escapeHtml(entity))}</div>`;
    if (!this._report) return this._error ? `<div class="notice">${fill(t.error, escapeHtml(this._error))}</div>` : "";
    const draft = this._draft;
    const basal = draft.kind === "basal";
    const { reading, recent, can_edit: editable } = this._report;
    const usable = reading && !["unavailable", "unknown"].includes(this._hass.states[entity].state);
    const field = (key, label, unit) =>
      `<div class="field"><label for="${key}">${label}</label><div class="amount" data-box="${key}"><input id="${key}" data-amount="${key}" inputmode="decimal" autocomplete="off" placeholder="0" value="${escapeHtml(draft[key])}"><span>${unit}</span></div><div class="small state" data-state="${key}"></div></div>`;
    const kind = (key) => `<button type="button" data-kind="${key}" aria-pressed="${draft.kind === key}">${e[key]}</button>`;
    const rows = recent
      .slice()
      .reverse()
      .map((item) => `<li><span class="muted">${this._time(item.t)}</span><span>${this._amounts(item)}</span>${editable ? `<button type="button" class="button plain" data-remove="${escapeHtml(item.id)}">${this._removing === item.id ? e.confirm : e.remove}</button>` : ""}</li>`)
      .join("");
    const form = editable
      ? `<div class="row wrap"><div class="field"><label for="time">${e.time}</label><div class="inline"><input id="time" type="time" value="${clockText(this._minute)}"><button type="button" class="button plain" data-now ${draft.time == null ? "hidden" : ""}>${e.now}</button></div></div>
        <div class="field"><span class="muted">${e.type}</span><div class="choice" role="group" aria-label="${e.type}">${kind("rapid")}${kind("basal")}</div></div></div>
      ${basal ? field("insulin", t.basal, this._units) : `<div class="pair">${field("carbs", t.carbs, "g")}${field("insulin", t.rapid, this._units)}</div>`}
      <div class="notice" data-ratio></div>
      <button type="button" class="button main" data-save>${e.save}</button>`
      : `<div class="notice">${e.readOnly}</div>`;
    return `<div class="row"><span class="lead">${e.title}</span><span class="muted side">${title ? `${escapeHtml(title)}<br>` : ""}${usable ? `${this._glucose(reading.glucose)} ${this._unit}${reading.trend ? `, ${t.trends[reading.trend - 1]}` : ""}` : ""}</span></div>
      ${form}<div class="${this._failed ? "problem" : "muted"}" role="status">${escapeHtml(this._message || "")}</div>
      <div class="tight"><div class="strong">${e.recent}</div>${rows ? `<ul class="list">${rows}</ul>` : `<div class="muted">${e.none}</div>`}</div>`;
  }

  /** Update the calculated field and the ratio without rebuilding the form. */
  _sync(active) {
    const find = (selector) => this._content?.querySelector(selector);
    if (!this._report || !find("[data-save]")) return;
    const e = this._t.entry;
    const draft = this._draft;
    if (!active) this._convert();
    const ratio = this._ratio;
    for (const key of ["carbs", "insulin"]) {
      const input = find(`[data-amount="${key}"]`);
      if (!input) continue;
      if (input !== active) input.value = draft[key];
      const follows = draft.kind === "rapid" && ratio && draft.driver && draft.driver !== key;
      find(`[data-box="${key}"]`).classList.toggle("computed", Boolean(follows && !draft.fixed && draft[key]));
      find(`[data-state="${key}"]`).textContent = follows ? (draft.fixed ? e.fixed : draft[key] ? e.computed : "") : "";
    }
    const day = this._minute > this._minuteNow ? e.yesterday : "";
    find("[data-ratio]").innerHTML =
      draft.kind === "basal"
        ? e.basalNote
        : ratio
          ? `<div class="row"><div><div class="strong">${fill(e.ratio, this._short(ratio.grams))}</div><div class="small">${fill(e.range, clockText(ratio.start), clockText(ratio.end), clockText(this._minute))}${day}</div></div>${draft.fixed ? `<button type="button" class="button plain" data-redo>${e.redo}</button>` : ""}</div><div class="small">${e.plain}</div>`
          : fill(e.noRatio, escapeHtml(this._report.name));
    const valid = ["carbs", "insulin"].every((key) => !draft[key].trim() || parseAmount(draft[key]));
    find("[data-save]").disabled = this._busy || !valid || (!parseAmount(draft.carbs) && !parseAmount(draft.insulin));
  }

  _typed(event) {
    const draft = this._draft;
    const key = event.target.dataset.amount;
    this._message = "";
    if (event.target.id === "time") {
      if (!event.target.value) return;
      draft.time = clockMinute(event.target.value);
      this._convert();
      this._content.querySelector("[data-now]").hidden = false;
      this._sync(event.target);
    } else if (key) {
      draft[key] = event.target.value;
      if (!draft.carbs && !draft.insulin) {
        draft.driver = null;
        draft.fixed = false;
      } else if (!draft.driver) draft.driver = key;
      else if (draft.driver !== key) draft.fixed = true;
      if (draft.driver === key) this._convert();
      this._sync(event.target);
    }
  }

  async _pressed(button) {
    const draft = this._draft;
    const { kind, remove } = button.dataset;
    if (kind) {
      if (kind === draft.kind) return;
      this._reset();
      this._draft.kind = kind;
      this._draft.time = draft.time;
    } else if ("now" in button.dataset) draft.time = null;
    else if ("redo" in button.dataset) draft.fixed = false;
    else if (remove) {
      if (this._removing !== remove) this._removing = remove;
      else return this._send("journal/delete", { intake_id: remove });
    } else if ("save" in button.dataset) {
      const data = { kind: draft.kind };
      if (draft.time != null) data.time = clockText(draft.time);
      for (const key of ["carbs", "insulin"]) if (parseAmount(draft[key])) data[key] = parseAmount(draft[key]);
      return this._send("journal/add", data);
    } else return;
    this._render(true);
  }

  async _send(type, data) {
    if (this._busy) return;
    this._busy = true;
    this._removing = undefined;
    this._sync();
    try {
      const saved = await this._call(type, data);
      this._failed = false;
      this._message = saved ? fill(this._t.entry.saved, this._amounts(saved), this._time(saved.t)) : "";
      if (saved) this._reset();
      announce();
    } catch (error) {
      // Keep what was typed: the user can try again.
      this._failed = true;
      this._message = fill(this._t.entry.failed, error?.message || String(error));
    }
    this._busy = false;
    this._render(true);
  }
}

class RatioCard extends LibreLinkForm {
  static view = "ratio";

  setConfig(config) {
    this._draft = undefined;
    super.setConfig(config);
  }
  _load() {
    this._draft = { step: this._report.step, ranges: this._report.ratios.map((range) => ({ start: range.start, grams: this._short(range.grams) })) };
    this._dirty = false;
  }
  get _sorted() {
    return this._draft.ranges.sort((a, b) => a.start - b.start);
  }

  _clock() {
    const list = this._sorted;
    const active = ratioAt(list, this._minuteNow).start;
    const parts = list.map((range, index) => [range.start, list[index + 1]?.start ?? 1440, range]);
    if (list[0].start > 0) parts.unshift([0, list[0].start, list[list.length - 1]]);
    return `<div class="clock" aria-hidden="true">${parts
      .filter(([from, to]) => to > from)
      .map(([from, to, range]) => `<i class="${range.start === active ? "active" : ""}" style="flex: ${to - from} 1 0">${to - from >= 130 && range.grams ? `${escapeHtml(range.grams)}${NBSP}g` : ""}</i>`)
      .join("")}</div><div class="row small"><span>0${NBSP}h</span><span>6${NBSP}h</span><span>12${NBSP}h</span><span>18${NBSP}h</span><span>24${NBSP}h</span></div>`;
  }

  _markup() {
    const t = this._t;
    const r = t.ratio;
    const { entity } = this._config;
    if (!entity) return `<div class="notice">${t.noEntity}</div>`;
    if (!this._hass.states[entity]) return `<div class="notice">${fill(t.notFound, escapeHtml(entity))}</div>`;
    if (!this._report) return this._error ? `<div class="notice">${fill(t.error, escapeHtml(this._error))}</div>` : "";
    if (!this._draft || !this._dirty) this._load();
    const { patients, name, can_edit: editable } = this._report;
    const lock = editable ? "" : "disabled";
    const list = this._sorted;
    const rows = list
      .map(
        (range, index) =>
          `<div class="range"><input type="time" ${lock} aria-label="${fill(r.start, index + 1)}" data-start="${index}" value="${clockText(range.start)}"><span class="muted">${fill(r.to, clockText(list[(index + 1) % list.length].start))}</span><input ${lock} inputmode="decimal" autocomplete="off" aria-label="${fill(r.grams, index + 1)}" data-grams="${index}" value="${escapeHtml(range.grams)}"><span class="muted">${r.unit}</span><button type="button" class="button plain" ${lock} data-drop="${index}" aria-label="${fill(r.remove, index + 1)}">✕</button></div>`
      )
      .join("");
    const people =
      patients.length > 1
        ? `<div class="choice" role="group" aria-label="${r.person}">${patients.map((patient) => `<button type="button" data-person="${escapeHtml(patient.entity_id)}" aria-pressed="${patient.entity_id === entity}">${escapeHtml(patient.name)}</button>`).join("")}</div>`
        : `<div class="name">${escapeHtml(this._config.title || name)}</div>`;
    return `<div class="lead">${r.title}</div>${people}
      ${list.length ? `<div class="tight" data-clock>${this._clock()}</div><div>${rows}</div>` : `<div class="notice">${fill(r.empty, escapeHtml(name))}</div>`}
      <div class="row wrap"><button type="button" class="button" ${lock} data-add>${r.add}</button><div class="field"><label for="step">${r.step}</label><select id="step" ${lock}>${[0.1, 0.5, 1].map((step) => `<option value="${step}" ${step === this._draft.step ? "selected" : ""}>${this._short(step)} ${this._units}</option>`).join("")}</select></div></div>
      <div class="small">${r.help}</div>
      <div class="${this._failed ? "problem" : "muted"}" role="status">${escapeHtml(this._message || "")}</div>
      <button type="button" class="button main" ${lock} data-save>${r.save}</button>`;
  }

  _typed(event) {
    const index = event.target.dataset.grams;
    if (index == null) return;
    this._dirty = true;
    this._draft.ranges[index].grams = event.target.value;
    this._content.querySelector("[data-clock]").innerHTML = this._clock();
  }
  _changed(event) {
    const { start } = event.target.dataset;
    if (event.target.id === "step") this._draft.step = Number(event.target.value);
    else if (start != null && event.target.value) this._draft.ranges[start].start = clockMinute(event.target.value);
    else return;
    this._dirty = true;
    this._message = "";
    this._render(true);
  }

  async _pressed(button) {
    const r = this._t.ratio;
    const { person, drop } = button.dataset;
    const ranges = this._draft?.ranges;
    this._message = "";
    this._failed = false;
    if (person) {
      if (person === this._config.entity) return;
      return this.setConfig({ ...this._config, entity: person });
    }
    if (drop) ranges.splice(drop, 1);
    else if ("add" in button.dataset) {
      // Split the longest range in two.
      const list = this._sorted;
      let start = 0;
      let longest = -1;
      list.forEach((range, index) => {
        const length = (list[index + 1]?.start ?? list[0].start + 1440) - range.start;
        if (length > longest) {
          longest = length;
          start = (range.start + (length >= 120 ? Math.round(length / 60) * 30 : Math.floor(length / 2))) % 1440;
        }
      });
      ranges.push({ start, grams: "" });
    } else if ("save" in button.dataset) return this._save();
    else return;
    this._dirty = true;
    this._render(true);
  }

  async _save() {
    const r = this._t.ratio;
    const ranges = this._draft.ranges.map((range) => ({ start: range.start, grams: parseAmount(range.grams) }));
    this._failed = true;
    if (new Set(ranges.map((range) => range.start)).size < ranges.length) this._message = r.twice;
    else if (ranges.some(({ grams }) => !grams || grams < 1 || grams > 150)) this._message = r.missing;
    else
      try {
        await this._call("ratios/save", { ranges, step: this._draft.step });
        this._failed = false;
        this._dirty = false;
        this._report = { ...this._report, ratios: ranges, step: this._draft.step };
        this._message = fill(r.saved, this._report.name);
        announce();
      } catch (error) {
        this._message = fill(this._t.entry.failed, error?.message || String(error));
      }
    this._render(true);
  }
}

class HealthCard extends LibreLinkCard {
  static command = "librelink/health";

  _markup(width) {
    const t = this._t;
    const { entity, title } = this._config;
    if (!entity) return `<div class="notice">${t.noEntity}</div>`;
    if (!this._hass.states[entity]) return `<div class="notice">${fill(t.notFound, escapeHtml(entity))}</div>`;
    if (!this._report) return this._error ? `<div class="notice">${fill(t.error, escapeHtml(this._error))}</div>` : "";
    return (title ? `<div class="name">${escapeHtml(title)}</div>` : "") + (this._report.connected ? this._body(width) : `<div class="notice">${t.connect}</div>`);
  }
}

class ActivityCard extends HealthCard {
  static view = "activity";

  _body(width) {
    const t = this._t;
    const a = t.activity;
    const { end, glucose, activity } = this._report;
    const { heart_rate: heart, efforts, effect, today, resting } = activity;
    const left = 34;
    const right = 8;
    const size = glucose.length;
    const X = (index) => left + ((width - left - right) * index) / (size - 1);
    const bands = efforts.map((effort) => {
      const from = (effort.start - end) / 300 + size;
      return [from, from + effort.minutes / 5].map((index) => Math.min(size - 1, Math.max(0, index)));
    });
    const ticks = this._hourTicks(end, size, 6);
    const peak = Math.max(260, ...glucose.filter((g) => g != null).map((g) => g + 10));
    const options = { height: heart ? 150 : 170, width, left, right, to: peak, bands, label: heart ? a.chart : a.chartOnly };
    if (heart) {
      const fastest = Math.max(160, ...heart.filter((beat) => beat != null));
      const Y = (beat) => 4 + 62 * (1 - (Math.max(40, beat) - 40) / (fastest - 40));
      let svg = `<svg viewBox="0 0 ${width} 88" height="88" role="img" aria-label="${a.heart}">`;
      for (const [from, to] of bands) svg += `<rect x="${X(from)}" y="0" width="${Math.max(3, X(to) - X(from))}" height="68" fill="var(--ll-effort-soft)"/>`;
      for (const beat of [60, 120]) svg += `<line x1="${left}" x2="${width - right}" y1="${Y(beat)}" y2="${Y(beat)}" stroke="var(--ll-line)"/><text x="${left - 6}" y="${Y(beat) + 4}" text-anchor="end">${beat}</text>`;
      svg += this._path(heart, X, Y, 1.6);
      for (const [index, text, anchor = "middle"] of ticks) svg += `<text x="${X(index)}" y="85" text-anchor="${anchor}">${text}</text>`;
      Object.assign(options, { bottom: 6, below: `${svg}</svg>`, extra: (index) => (heart[index] == null ? "" : `  ${heart[index]} bpm`) });
    } else options.ticks = ticks;
    const change = (value) => this._signed(value, (v) => this._glucose(v));
    const typical = effect?.[1][36];
    const lead =
      typical != null
        ? `<div><div class="lead">${fill(a.lead, change(typical), this._unit)}</div><div class="muted">${fill(a.count, activity.count)}</div></div>`
        : `<div class="notice">${fill(a.wait, activity.count, activity.needed)}</div>`;
    const rows = efforts
      .slice()
      .reverse()
      .map((effort) => {
        const details = [`${effort.minutes}${NBSP}min`, effort.calories && `${effort.calories}${NBSP}kcal`, effort.heart_rate && `${effort.heart_rate}${NBSP}bpm`].filter(Boolean).join(", ");
        return `<li><span class="muted">${this._time(effort.start)}</span><span>${details}</span><span class="${effort.change == null ? "muted" : "strong"}">${effort.change == null ? a.pending : fill(a.in2h, change(effort.change))}</span></li>`;
      })
      .join("");
    const figure = (label, value, detail) => `<div><div class="muted">${label}</div><div class="figure">${value}</div><div class="small">${detail}</div></div>`;
    const figures = [
      today.active_calories != null && figure(a.calories, `${this._number(today.active_calories)}${NBSP}kcal`, a.today),
      today.steps != null && figure(a.steps, this._number(today.steps), a.today),
      today.exercise != null && figure(a.exercise, `${this._number(today.exercise)}${NBSP}min`, a.today),
      resting && figure(a.resting, `${this._number(resting.now)}${NBSP}bpm`, resting.usual == null ? "" : fill(a.usual, this._number(resting.usual))),
    ].filter(Boolean);
    return `${lead}<div class="tight"><div class="strong">${options.label}</div>${this._chart(glucose, options)}<div class="key small"><span><i class="box" style="background: var(--ll-effort-soft)"></i>${a.effort}</span>${heart ? `<span><i style="background: var(--ll-effort)"></i>${a.heart}</span>` : ""}</div></div>
      ${rows ? `<ul class="list">${rows}</ul>` : `<div class="muted">${a.none}</div>`}
      ${figures.length ? `<div class="metrics rule">${figures.join("")}</div>` : ""}${typical == null ? "" : this._effect(effect, width)}`;
  }

  _path(values, X, Y, stroke) {
    const runs = [[]];
    values.forEach((value, index) => (value == null ? runs.push([]) : runs[runs.length - 1].push(`${X(index).toFixed(1)},${Y(value).toFixed(1)}`)));
    return runs
      .filter((run) => run.length > 1)
      .map((run) => `<polyline points="${run.join(" ")}" fill="none" stroke="var(--ll-effort)" stroke-width="${stroke}" stroke-linejoin="round" stroke-linecap="round"/>`)
      .join("");
  }

  _effect([low, middle, high], width) {
    const a = this._t.activity;
    const left = 40;
    const right = 8;
    const height = 168;
    const all = [...low, ...high].filter((value) => value != null);
    const bottom = Math.min(-60, ...all) - 5;
    const top = Math.max(20, ...all) + 5;
    const X = (index) => left + ((width - left - right) * index) / 48;
    const Y = (value) => 8 + 132 * ((top - value) / (top - bottom));
    const points = low.map((value, index) => (value == null ? null : index)).filter((index) => index != null);
    const edge = (values, list) => list.map((index) => `${X(index).toFixed(1)},${Y(values[index]).toFixed(1)}`).join(" ");
    let svg = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${a.around}"><line x1="${X(12)}" x2="${X(12)}" y1="4" y2="${height - 24}" stroke="var(--ll-effort)" stroke-width="1.5"/>`;
    for (let value = Math.ceil(bottom / 40) * 40; value <= top; value += 40) svg += `<line x1="${left}" x2="${width - right}" y1="${Y(value)}" y2="${Y(value)}" stroke="var(--ll-line)"/><text x="${left - 6}" y="${Y(value) + 4}" text-anchor="end">${value ? this._signed(value, (v) => this._glucose(v)) : "0"}</text>`;
    svg += `<polygon points="${edge(high, points)} ${edge(low, points.slice().reverse())}" fill="var(--ll-effort-soft)"/>${this._path(middle, X, Y, 3)}`;
    for (const [text, index, anchor] of [["−1", 0, "start"], [a.start, 12, "middle"], ["+1", 24, "middle"], ["+2", 36, "middle"], ["+3", 48, "end"]]) svg += `<text x="${X(index)}" y="${height - 5}" text-anchor="${anchor}">${index === 12 ? text : `${text}${NBSP}h`}</text>`;
    return `<div class="tight rule"><div class="strong">${a.around}</div><div class="muted">${fill(a.gap, this._unit)}</div>${svg}</svg><div class="key small"><span><i style="background: var(--ll-effort)"></i>${a.median}</span><span><i class="box" style="background: var(--ll-effort-soft)"></i>${a.half}</span></div></div>`;
  }
}

class TemperatureCard extends HealthCard {
  static view = "temperature";

  get _fahrenheit() {
    return this._hass.config?.unit_system?.temperature === "°F";
  }
  _degrees(value) {
    return this._number(this._fahrenheit ? value * 1.8 + 32 : value, 1);
  }
  _body(width) {
    const t = this._t.temperature;
    const { signs, temperatures: points, general_temperature: general } = this._report;
    const degree = `${NBSP}${this._fahrenheit ? "°F" : "°C"}`;
    const heat = signs.temperature;
    // Without enough personal measurements, fall back on the general reference.
    const band = heat?.usual != null ? [heat.usual - heat.spread, heat.usual + heat.spread] : general;
    const hot = Boolean(heat?.current && heat.now > band[1]);
    const cold = Boolean(heat?.current && heat.now < band[0]);
    const outside = (sign) => sign.current && sign.usual != null && Math.abs(sign.now - sign.usual) > sign.spread;
    const others = Object.entries(signs).filter(([name]) => name !== "temperature");
    const unusual = others.filter(([, sign]) => outside(sign)).map(([name]) => name);
    const above = (name) => unusual.includes(name) && signs[name].now > signs[name].usual;
    const names = [...(hot || cold ? ["temperature"] : []), ...unusual].map((name) => t.names[name]);
    const illness = hot || (above("resting_heart_rate") && above("glucose"));
    const notice = hot || cold || unusual.length > 1 ? `<div class="notice warm">${fill(t.notice, names.join(", "))}${illness ? ` ${t.illness}` : ""}</div>` : "";
    const hours = heat ? Math.max(0, Math.round((Date.now() / 1000 - heat.at) / 3600)) : 0;
    const age = heat ? (hours < 48 ? fill(t.ago, hours) : fill(t.days, Math.round(hours / 24))) : "";
    const shift = heat?.usual != null && this._signed((heat.now - heat.usual) * (this._fahrenheit ? 1.8 : 1), (v) => this._number(v, 1));
    const head = heat
      ? `<div class="row${heat.current ? "" : " stale"}"><div class="now"><span class="value">${this._degrees(heat.now)}</span><span class="muted">${degree}</span></div><div class="side"><div class="strong">${heat.current ? (hot || cold ? t.unusual : t.usual) : ""}</div><div class="muted">${age}</div>${shift && heat.current ? `<div class="muted">${fill(t.compared, `${shift}${degree}`)}</div>` : ""}</div></div>`
      : `<div><div class="lead">${unusual.length ? t.others : others.length ? t.fine : ""}</div><div class="muted">${t.none}</div></div>`;
    const formats = {
      resting_heart_rate: [0, "bpm"],
      respiratory_rate: [1, "/min"],
      heart_rate_variability: [0, "ms"],
      oxygen_saturation: [0, "%"],
      rapid: [1, this._units],
    };
    const rows = others
      .map(([name, sign]) => {
        const [digits, unit] = formats[name] || [0, this._unit];
        const show = name === "glucose" ? (value) => this._glucose(value) : (value) => this._number(value, digits);
        const place = sign.usual == null ? 50 : Math.min(97, Math.max(3, 50 + ((sign.now - sign.usual) / sign.spread) * 16.7));
        return `<div class="sign${sign.current ? "" : " stale"}"><span class="strong">${t.names[name]}</span><span class="strong">${show(sign.now)}${NBSP}${unit}</span>${
          sign.usual == null
            ? `<span class="small">${fill(t.learning, sign.days)}</span>`
            : `<div class="track" aria-hidden="true"><u></u><b class="${outside(sign) ? "outside" : ""}" style="left: ${place}%"></b></div><span class="small">${fill(t.base, `${show(sign.usual)}${NBSP}${unit}`)}</span><span class="small">${this._signed(sign.now - sign.usual, show)}</span>`
        }</div>`;
      })
      .join("");
    const key = heat?.usual != null ? t.personal : fill(t.general, `${this._degrees(general[0])}`, `${this._degrees(general[1])}${degree}`);
    return `${head}${notice}${points.length ? `<div class="tight"><div class="strong">${t.chart}</div>${this._temperatures(points, band, width, degree)}<div class="key small"><span><i class="box" style="background: var(--ll-wide)"></i>${key}</span></div></div>` : ""}
      ${rows ? `<div class="stack rule"><div class="strong">${t.signs}</div>${rows}<div class="key small"><span><i class="box" style="background: var(--ll-wide)"></i>${t.personal}</span></div></div>` : ""}
      <div class="muted">${t.note}</div>`;
  }

  _temperatures(points, band, width, degree) {
    const left = 54;
    const right = 10;
    const height = 170;
    const now = Date.now() / 1000;
    const values = points.map((point) => point[1]);
    const low = Math.min(36, ...values) - 0.2;
    const high = Math.max(38.5, ...values) + 0.3;
    const X = (when) => left + (width - left - right) * (1 - Math.min(1, (now - when) / 1209600));
    const Y = (value) => 8 + 132 * (1 - (Math.min(high, Math.max(low, value)) - low) / (high - low));
    let svg = `<svg viewBox="0 0 ${width} ${height}" height="${height}" role="img" aria-label="${this._t.temperature.chart}"><rect x="${left}" width="${width - left - right}" y="${Y(band[1])}" height="${Y(band[0]) - Y(band[1])}" fill="var(--ll-wide)"/>`;
    for (let value = Math.ceil(low); value <= high; value += 1) svg += `<line x1="${left}" x2="${width - right}" y1="${Y(value)}" y2="${Y(value)}" stroke="var(--ll-line)"/><text x="${left - 6}" y="${Y(value) + 4}" text-anchor="end">${this._fahrenheit ? this._degrees(value) : value}${degree}</text>`;
    svg += `<polyline points="${points.map(([when, value]) => `${X(when).toFixed(1)},${Y(value).toFixed(1)}`).join(" ")}" fill="none" stroke="var(--ll-muted)" stroke-width="1.5"/>`;
    svg += points.map(([when, value], index) => `<circle cx="${X(when).toFixed(1)}" cy="${Y(value).toFixed(1)}" r="${index === points.length - 1 ? 6 : 3.5}" fill="var(${value > band[1] || value < band[0] ? "--ll-warm" : "--ll-in-range"})" stroke="var(--ll-surface)" stroke-width="1.5"/>`).join("");
    for (const [ago, anchor] of [[14, "start"], [7, "middle"], [0, "end"]]) svg += `<text x="${X(now - ago * 86400)}" y="${height - 4}" text-anchor="${anchor}">${ago ? this._date(new Date((now - ago * 86400) * 1000), { day: "numeric", month: "short" }) : this._t.temperature.today}</text>`;
    return `${svg}</svg>`;
  }
}

const CARDS = { full: "librelink-card", compact: "librelink-compact-card", day: "librelink-day-card", weeks: "librelink-weeks-card", report: "librelink-report-card", entry: "librelink-entry-card", ratio: "librelink-ratio-card", activity: "librelink-activity-card", temperature: "librelink-temperature-card" };
const CLASSES = { entry: EntryCard, ratio: RatioCard, activity: ActivityCard, temperature: TemperatureCard };
window.customCards = window.customCards || [];
for (const [view, tag] of Object.entries(CARDS)) {
  if (customElements.get(tag)) continue;
  customElements.define(tag, class extends (CLASSES[view] || LibreLinkCard) { static view = view; });
  const [name, description] = TEXT[language()].cards[view];
  window.customCards.push({
    type: tag,
    name,
    description,
    preview: true,
    documentationURL: "https://github.com/gillesvs/librelink#dashboard-cards",
  });
}
