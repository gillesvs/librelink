# LibreLink pour Home Assistant

[English](README.md) · **Français** · [Deutsch](README.de.md)

<img src="docs/images/freestyle-librelink.png" alt="Icône de l’application FreeStyle LibreLink" width="88" height="88">

LibreLink affiche dans Home Assistant les glycémies partagées avec votre compte LibreLinkUp. L’intégration crée un appareil par patient, conserve 90 jours d’historique pour les statistiques et fournit cinq cartes de tableau de bord.

<img src="docs/images/day-fr.png" alt="Carte LibreLink, onglet Jour" width="380"> <img src="docs/images/weeks-fr.png" alt="Carte LibreLink semaines" width="380">

> [!IMPORTANT]
> LibreLink est un projet indépendant, pas un dispositif médical. Il utilise une API non documentée qui peut changer ou s’arrêter. Ne prenez aucune décision de traitement à partir de ces données et gardez actives les alarmes de l’application officielle.

## Connecter votre compte

1. Dans l’application LibreLinkUp, connectez-vous avec le compte qui **suit** le patient. Acceptez l’invitation et les éventuelles conditions, puis vérifiez que vous voyez les mesures.
2. Sur Home Assistant **2026.6.0 ou plus récent**, téléchargez **LibreLink** depuis HACS et redémarrez.
3. Allez dans **Paramètres → Appareils et services → Ajouter une intégration → LibreLink**. Saisissez l’e-mail et le mot de passe, puis choisissez la région (**Global** en cas de doute), l’unité et l’âge maximal d’une mesure.
4. Pour que les noms n’apparaissent pas dans Home Assistant, activez **Masquer l’identité des patients** (voir [Vie privée](#vie-privée)).

Les nouveaux patients partagés apparaissent automatiquement. Si deux comptes suivent le même patient, un seul jeu d’entités est créé. **Reconfigurer**, sur l’intégration, permet de modifier ces réglages plus tard.

## Cartes de tableau de bord

Les cartes sont livrées avec l’intégration : rien d’autre à télécharger, aucune ressource à déclarer. Après le redémarrage, rechargez votre navigateur, modifiez un tableau de bord, choisissez **Ajouter une carte** et cherchez **LibreLink**.

| Carte | Type | Contenu |
| --- | --- | --- |
| LibreLink | `custom:librelink-card` | Glycémie actuelle avec onglets Jour, Semaines et 14 jours |
| Compacte | `custom:librelink-compact-card` | Glycémie actuelle, tendance et dernières heures |
| Jour | `custom:librelink-day-card` | Dernières 24 heures, temps dans la cible, moyenne, âge du capteur |
| Semaines | `custom:librelink-weeks-card` | Quatre semaines comparées, et journée médiane face à la semaine précédente |
| Rapport 14 jours | `custom:librelink-report-card` | Profil glycémique, objectifs, HbA1c estimée et détail par jour |

<img src="docs/images/report-fr.png" alt="Carte LibreLink rapport 14 jours" width="780">

Chaque carte a un éditeur visuel. En YAML :

```yaml
type: custom:librelink-card
entity: sensor.camille_glycemie
title: Camille        # facultatif
view: day             # facultatif, carte complète : day, weeks ou report
show_sensor: true     # facultatif, cartes complète et jour
```

La carte compacte accepte aussi `hours` (de 1 à 24, 4 par défaut). Passez le doigt ou la souris sur la courbe, ou utilisez les flèches du clavier, pour lire une valeur. Les cartes suivent votre thème, votre unité et votre langue (anglais, français, allemand). Un thème peut changer les couleurs avec `librelink-very-low-color`, `librelink-low-color`, `librelink-in-range-color`, `librelink-high-color` et `librelink-very-high-color`.

Les captures utilisent des données inventées.

## Widgets sur téléphone

L’application Home Assistant peut afficher les entités LibreLink sur l’écran d’accueil. Les téléphones limitent l’actualisation des widgets : **affichez toujours l’heure de la mesure** et ne comptez jamais sur un widget pour une alerte.

**Android**, [widget Template](https://companion.home-assistant.io/docs/integrations/android-widgets). Remplacez `camille` :

```jinja
{% set p = 'sensor.camille_' %}
{% set fleche = {'falling_fast': '↓', 'falling': '↘', 'stable': '→', 'rising': '↗', 'rising_fast': '↑'} %}
<b>{{ states(p ~ 'glycemie', with_unit=True) if has_value(p ~ 'glycemie') else '–' }}
{{ fleche.get(states(p ~ 'tendance_de_la_glycemie'), '') }}</b><br>
{{ as_timestamp(states(p ~ 'derniere_mesure'), 0) | timestamp_custom('%H:%M') }}
```

**iPhone et iPad**, [widget Details ou Custom](https://companion.home-assistant.io/docs/integrations/ios-widgets) : choisissez les entités de glycémie, de tendance et de dernière mesure, ou collez le modèle ci-dessus sans les balises `<b>` et `<br>`.

## Entités

Les identifiants d’entités suivent la langue de Home Assistant au moment de leur création. Une installation antérieure à la 1.6 garde ses identifiants anglais, comme `sensor.camille_glucose_measurement`.

**Mesure actuelle**

| Entité | Contenu |
| --- | --- |
| Glycémie | Dernière glycémie, dans votre unité |
| Tendance de la glycémie | En forte baisse, en baisse, stable, en hausse ou en forte hausse |
| Trend | La même chose en anglais, conservée pour les automatisations existantes |
| Zone de glycémie | Très bas, bas, dans la cible, haut ou très haut |
| Variation sur 15 minutes | Écart avec la valeur d’il y a 15 minutes |
| Glycémie haute / basse | Indicateurs fournis par LibreLinkUp |
| Alarme signalée | LibreLinkUp signale une alarme de glycémie active |
| Mesure ancienne | La mesure dépasse votre limite d’âge |
| Dernière mesure / Minutes depuis la mesure | Heure et âge de la mesure |
| Dernière synchronisation réussie | Dernier contact réussi avec LibreLinkUp |

Quand une mesure est trop ancienne, la glycémie, la tendance, la zone et les indicateurs deviennent indisponibles. Prévoyez les états `unavailable` et `unknown` dans vos automatisations.

**Statistiques** : moyenne et temps dans la cible sur 24 heures ; moyenne, temps dans, sous et au-dessus de la cible, variabilité, HbA1c estimée (GMI) et données captées sur 14 jours.

**Réglages de l’application du patient** : cible, seuils d’alarme basse et haute, seuil d’hypoglycémie urgente.

**Capteur** : âge et fin prévue.

**À remplir par vous** : durée du capteur, HbA1c de laboratoire et sa date.

**Désactivées par défaut** : dernier événement du journal et version de l’application du patient.

## Calcul des statistiques

| Donnée | Méthode |
| --- | --- |
| Temps dans la cible | Part du temps mesuré entre 70 et 180 mg/dL (3,9–10,0 mmol/L) |
| Objectifs du rapport | Plus de 70 % dans la cible, moins de 4 % sous 70, moins de 1 % sous 54, moins de 25 % au-dessus de 180, moins de 5 % au-dessus de 250 mg/dL |
| Variabilité (CV) | Écart type divisé par la moyenne ; objectif : 36 % ou moins |
| HbA1c estimée (GMI) | 3,31 + 0,02392 × glycémie moyenne en mg/dL, sur 14 jours |

Les zones et objectifs viennent du [consensus international sur le temps dans la cible](https://pmc.ncbi.nlm.nih.gov/articles/PMC6973648). Ils conviennent à la plupart des adultes diabétiques, mais pas à la grossesse, et votre équipe soignante peut en fixer d’autres. La formule du GMI vient de [Bergenstal et al., 2018](https://pmc.ncbi.nlm.nih.gov/articles/PMC6196826/). Le GMI peut s’écarter d’une HbA1c de laboratoire et ne la remplace pas : saisissez votre résultat sur l’appareil du patient pour voir les deux dans le rapport.

Une période doit contenir au moins **70 % de ses données** pour que ses statistiques soient publiées. LibreLink démarre avec les mesures déjà enregistrées par Home Assistant (10 jours par défaut) et les 12 dernières heures fournies par LibreLinkUp, puis conserve lui-même 90 jours. La comparaison des semaines se remplit donc au fil des premières semaines.

## Vie privée

Avec **Masquer l’identité des patients**, vous choisissez un pseudonyme par patient. Home Assistant l’affiche dans les noms d’appareils, les entités et les cartes, et l’identifiant du patient, son nom et le numéro de série du capteur disparaissent des attributs. Un patient partagé plus tard reçoit un nom neutre, comme *Patient 3F2A*, jusqu’à ce que vous en choisissiez un avec **Reconfigurer**.

Sur une installation existante, les identifiants d’entités peuvent encore contenir le nom. Cochez **Renommer aussi les identifiants d’entités** en reconfigurant : Home Assistant garde leur historique, mais vous devrez mettre à jour vos tableaux de bord et automatisations. Les attributs déjà enregistrés disparaissent lors de la purge de l’enregistreur.

L’e-mail, le mot de passe et l’identifiant interne du patient restent dans le stockage privé de Home Assistant, car la connexion en a besoin. Les mesures et statistiques ne quittent jamais votre installation. Les cartes ne montrent que les patients dont l’utilisateur peut lire l’entité de glycémie. **Télécharger les diagnostics** ne contient ni nom, ni identifiant de connexion, ni mesure : vous pouvez joindre ce fichier à un signalement.

Pour effacer un patient qui ne partage plus ses mesures, supprimez son appareil. Supprimer le dernier compte LibreLink efface tout l’historique conservé par l’intégration.

## Durée du capteur et rappel de remplacement

Sur l’appareil du patient, réglez **Durée prévue du capteur** sur 14 jours, 15 jours ou Personnalisée. **Fin prévue du capteur** est alors calculée à partir de la date d’activation.

Pour recevoir un rappel, importez le [blueprint de rappel](https://github.com/gillesvs/librelink/blob/main/blueprints/automation/replacement-reminder.yaml) dans **Paramètres → Automatisations et scènes → Blueprints**, créez une automatisation, puis choisissez l’entité de fin prévue, le délai et votre notification.

## Version de LibreLinkUp

LibreLink se présente comme LibreLinkUp **5.0.1**. Si le serveur refuse cette version ou envoie une réponse illisible, il revient de lui-même à la 4.17.0. Les diagnostics indiquent la version utilisée. Les sessions, qui durent désormais environ une heure, sont renouvelées automatiquement. Si Abbott vous demande d’accepter de nouvelles conditions, faites-le dans l’application LibreLinkUp : LibreLink ne le fait jamais à votre place.

## Mise à jour depuis la 1.5

- Six entités n’avaient pas de nom propre en 1.5.0. Elles en ont un désormais. Si leurs identifiants ressemblent encore à `sensor.jeanne_doe_2`, ouvrez l’appareil, puis **⋮ → Recréer les identifiants d’entités**.
- L’entité **Trend** existante garde ses états en anglais. Préférez **Tendance de la glycémie** pour vos nouvelles automatisations.

## Dépannage

| Symptôme | À vérifier |
| --- | --- |
| Aucun appareil n’apparaît | **Paramètres → Système → Réparations**, puis acceptez l’invitation du patient dans LibreLinkUp |
| Accès refusé ou étape demandée | Ouvrez LibreLinkUp avec le même compte, acceptez les conditions, vérifiez les mesures partagées |
| Région non reconnue | Choisissez Global. Si l’échec persiste, signalez la région et le message |
| La synchronisation avance mais la glycémie ne change pas | Comparez **Dernière mesure** et **Mesure ancienne** : LibreLinkUp renvoie peut-être encore une ancienne mesure |
| Compte bloqué temporairement | Trop de connexions. LibreLink attend le délai demandé par LibreLinkUp, puis réessaie |
| Carte absente ou « Custom element doesn’t exist » | Redémarrez Home Assistant, puis videz le cache du navigateur ou de l’application |
| Statistiques inconnues | Regardez **Données captées 14 j** : il en faut 70 % |

[Signaler un problème](https://github.com/gillesvs/librelink/issues) · [Contribuer](CONTRIBUTING.md)

<a href="https://www.buymeacoffee.com/roan7dxbbb"><img src="https://cdn.buymeacoffee.com/buttons/default-orange.png" alt="Buy Me a Coffee" width="174" height="41"></a>

[Soutenir ce projet](https://www.buymeacoffee.com/roan7dxbbb)
