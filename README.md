# HBO Stageportaal

> **Eindopdracht voor het vak Webtechnologie (Webtech) op het HBO.**
> Dit is een schoolproject. Namen, contactgegevens en juridische teksten in de app zijn verzonnen voorbeelddata.

Een eenvoudige webapplicatie waarmee stagegegevens worden vastgelegd, geraadpleegd en bewerkt.

## Inhoud
- [De casus](#de-casus)
- [Functionaliteit](#functionaliteit)
- [Technieken](#technieken)
- [Installatie](#installatie)
- [Inloggen](#inloggen)
- [Database](#database)
- [Projectstructuur](#projectstructuur)
- [Routes](#routes)
- [Beveiliging](#beveiliging)
- [Bekende beperkingen](#bekende-beperkingen)

## De casus
Binnen het HBO spelen stages een belangrijke rol, dus moeten de gegevens goed worden vastgelegd.
De opdracht (een duo-opdracht) vraagt om een sterk vereenvoudigde webapplicatie met:

- vier tabellen: studenten, instellingen (ICT of marketing), begeleiders en stages;
- **studenten** die de gegevens van hun stages kunnen inzien;
- **administratief medewerkers** die stagegegevens kunnen toevoegen, aanpassen en verwijderen;
- **niet-ingelogde bezoekers** die het stage-aanbod bekijken en hun interesse kenbaar maken.

## Functionaliteit
| Wie | Wat |
|---|---|
| Bezoeker | Aanbod bekijken, zoeken en filteren, interesse tonen, contactformulier |
| Student | Eigen stages met instelling, begeleider, periode en cijfer; interesses bekijken en intrekken; profiel wijzigen of account verwijderen |
| Administratief medewerker | Stages, instellingen (met logo), studenten en begeleiders beheren; interesses lezen, toewijzen en verwijderen; dashboard met kerncijfers |

Verder: tabellen filteren en sorteren, bevestiging bij verwijderen, meldingen, een mobiel menu,
eigen foutpagina's (403, 404, 500) en pagina's voor contact, privacy en algemene voorwaarden.

Validatie: cijfer tussen 1 en 10, geen twee stages voor één student in dezelfde periode,
uniek e-mailadres en unieke gebruikersnaam.

## Technieken
- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Migrate (Alembic), Flask-Login, Flask-WTF
- **Database:** SQLite met SQL-views
- **Frontend:** Jinja2-templates, Tailwind CSS (via CDN) en eigen JavaScript in `static/js/`

De opbouw volgt het lesmateriaal [Webtechnologie 1](https://hanze-hbo-ict.github.io/webtech1/):
een package met `__init__.py` en `models.py` (met `__init__` en `__repr__`) en een blueprint per onderdeel.

## Installatie
Nodig: Python 3 (getest met 3.14), Git en een internetverbinding (voor Tailwind).

```bash
git clone <url-van-deze-repository> stage_portal
cd stage_portal

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

flask --app app.py db upgrade     # database, tabellen en views aanmaken
flask --app app.py seed           # voorbeelddata toevoegen
python app.py
```

Open daarna <http://127.0.0.1:5000>.

`python app.py` start in debugmodus. Dat is alleen bedoeld voor lokaal ontwikkelen.

## Inloggen
Na `seed` zijn deze voorbeeldaccounts beschikbaar:

| Rol | E-mail | Wachtwoord |
|---|---|---|
| Administratief medewerker | `admin@stageportaal.nl` | `admin123` |
| Student | `jim@student.nl` | `student123` |
| Student | `milan@student.nl` | `student123` |

Zelf registreren kan ook. Voor de rol *Administratief medewerker* is de beheercode `stagebureau` nodig.

Instellingen via omgevingsvariabelen (zie `eindopdracht/__init__.py`): `SECRET_KEY`, `BEHEERCODE` en `DATABASE_URL`.

## Database
De vier tabellen uit de casus, plus `users` (inloggen) en `interesses`:

| Tabel | Kolommen |
|---|---|
| `studenten` | id, voornaam, achternaam |
| `instellingen` | id, naam, soort (ICT / marketing) |
| `begeleiders` | id, voornaam, achternaam |
| `stages` | id, student_id, instelling_id, begeleider_id, cijfer, periode |
| `users` | id, email, username, password_hash, role (student / admin), student_id |
| `interesses` | id, stage_id, student_id (optioneel), naam, email, motivatie, aangemaakt_op |

```mermaid
erDiagram
    studenten   |o--o{ stages     : loopt
    instellingen ||--o{ stages    : biedt
    begeleiders |o--o{ stages     : begeleidt
    studenten   |o--o| users      : "logt in als"
    stages      ||--o{ interesses : ontvangt
    studenten   |o--o{ interesses : toont
```

**Views** (joins en aggregaties in de database):

| View | Levert |
|---|---|
| `v_stage_overzicht` | stage met instelling, student, begeleider en aantal interesses |
| `v_instelling_statistiek` | aantal stages, aantal open en gemiddeld cijfer per instelling |
| `v_begeleider_statistiek` | aantal stages en gemiddeld cijfer per begeleider |

Foreign keys worden afgedwongen: bij het verwijderen van een student komen de stages weer vrij
en verdwijnt het account.

Na een wijziging in `models.py`:
```bash
flask --app app.py db migrate -m "beschrijving"
flask --app app.py db upgrade
```
Een view wijzig je met de hand in een nieuwe migratie.

## Projectstructuur
De code is verdeeld in drie lagen: routering, logica en database.

```
├── app.py                 # startpunt
├── requirements.txt
├── migrations/            # tabellen, datamigratie en views
└── eindopdracht/
    ├── __init__.py        # app, configuratie, extensies en blueprints
    ├── models.py          # DATABASE: tabellen en view-modellen
    ├── services.py        # LOGICA: queries en bedrijfsregels
    ├── decorators.py      # admin_required en student_required
    ├── commands.py        # `flask seed`
    ├── main/              # ROUTERING: home, contact, privacy, voorwaarden, fouten
    ├── auth/              # ROUTERING: registreren, inloggen, profiel
    ├── stages/            # ROUTERING: aanbod, zoeken, detail, interesse, mijn stages
    ├── beheer/            # ROUTERING: dashboard en CRUD (alleen admin)
    ├── templates/         # base.html, _macros.html, foutpagina's
    └── static/            # css/, js/ en img/
```

Elke blueprint heeft eigen `views.py` en `templates/`, en waar nodig `forms.py`.
Templates erven van `base.html`; de beheerpagina's via `beheer/layout.html`.

## Routes
GET toont gegevens, POST wijzigt ze.

| Methode | Route | Toegang |
|---|---|---|
| GET | `/`, `/contact`, `/privacy`, `/algemene-voorwaarden` | iedereen |
| GET | `/stages/`, `/stages/zoeken`, `/stages/<id>` | iedereen |
| POST | `/contact`, `/stages/<id>/interesse` | iedereen |
| GET, POST | `/auth/login`, `/auth/register` | iedereen |
| GET, POST | `/auth/profiel` | ingelogd |
| POST | `/auth/logout`, `/auth/profiel/verwijderen` | ingelogd |
| GET | `/stages/mijn` | student |
| POST | `/stages/interesse/<id>/intrekken` | student |
| GET | `/beheer/`, `/beheer/<onderdeel>` | admin |
| GET, POST | `/beheer/<onderdeel>/nieuw`, `/beheer/<onderdeel>/<id>/bewerken` | admin |
| POST | `/beheer/<onderdeel>/<id>/verwijderen`, `/beheer/interesses/<id>/toewijzen` | admin |

`<onderdeel>` is `stages`, `instellingen`, `studenten` of `begeleiders`.
Interesses hebben alleen een overzicht, toewijzen en verwijderen.
Volledige lijst: `flask --app app.py routes`.

## Beveiliging
Wachtwoorden worden gehasht, formulieren zijn beveiligd met CSRF-tokens, uitloggen gaat via POST,
redirects na inloggen blijven binnen de site en afgeschermde pagina's controleren de rol.

## Bekende beperkingen
- Berichten uit het contactformulier worden gecontroleerd en bevestigd, maar niet opgeslagen of gemaild.
- De standaardwaarden voor `SECRET_KEY` en de beheercode staan in de code. Gebruik bij echt gebruik eigen waarden.
- De bewaartermijnen in de privacyverklaring worden niet automatisch uitgevoerd.
- Tailwind wordt via een CDN geladen en is niet geschikt voor productie.
