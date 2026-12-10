"""Small built-in translation layer for the platform shell (login page, hub,
top bar): Polish, English, German, French.

Deliberately not gettext: that needs compiled .mo files (msgfmt) in the
Azure build. A dict keeps translations next to the code and works anywhere.

The chosen language lives in the `rd_lang` cookie (set by core.views.set_language),
read by core.middleware.LanguageMiddleware into `request.LANG`.
"""

DEFAULT_LANG = 'pl'
LANG_COOKIE = 'rd_lang'
LANG_COOKIE_MAX_AGE = 60 * 60 * 24 * 365

# (code, short label, native name)
LANGUAGES = [
    ('pl', 'PL', 'Polski'),
    ('en', 'EN', 'English'),
    ('de', 'DE', 'Deutsch'),
    ('fr', 'FR', 'Français'),
]
LANG_CODES = [code for code, _short, _name in LANGUAGES]


def _s(pl, en, de, fr):
    return {'pl': pl, 'en': en, 'de': de, 'fr': fr}


STRINGS = {
    # ---- top bar -----------------------------------------------------------
    'nav.hub': _s('← Procesy', '← Processes', '← Prozesse', '← Processus'),
    'nav.users': _s('Użytkownicy', 'Users', 'Benutzer', 'Utilisateurs'),
    'nav.admin': _s('Admin', 'Admin', 'Admin', 'Admin'),
    'nav.logout': _s('Wyloguj', 'Log out', 'Abmelden', 'Déconnexion'),
    'nav.language': _s('Język', 'Language', 'Sprache', 'Langue'),

    # ---- login -------------------------------------------------------------
    'login.title': _s('Logowanie', 'Sign in', 'Anmeldung', 'Connexion'),
    'login.heading': _s('Logowanie chipem', 'Sign in with your chip', 'Anmeldung mit Chip', 'Connexion par puce'),
    'login.intro': _s(
        'Wpisz swój numer chip, aby zalogować się do platformy.',
        'Enter your chip number to sign in to the platform.',
        'Geben Sie Ihre Chipnummer ein, um sich bei der Plattform anzumelden.',
        'Saisissez votre numéro de puce pour vous connecter à la plateforme.',
    ),
    'login.chip_label': _s('Numer chip', 'Chip number', 'Chipnummer', 'Numéro de puce'),
    'login.submit': _s('Zaloguj', 'Sign in', 'Anmelden', 'Se connecter'),

    'login.err.unknown_chip': _s(
        'Nieznany lub nieaktywny numer chip. Sprawdź numer albo skontaktuj się z administratorem.',
        'Unknown or inactive chip number. Check the number or contact an administrator.',
        'Unbekannte oder inaktive Chipnummer. Prüfen Sie die Nummer oder wenden Sie sich an einen Administrator.',
        'Numéro de puce inconnu ou inactif. Vérifiez le numéro ou contactez un administrateur.',
    ),

    # ---- hub ---------------------------------------------------------------
    'hub.title': _s('Procesy R&D', 'R&D processes', 'F&E-Prozesse', 'Processus R&D'),
    'hub.heading': _s('Procesy', 'Processes', 'Prozesse', 'Processus'),
    'hub.intro': _s(
        'Wybierz proces, w którym chcesz pracować. Nowe procesy będą dodawane tutaj.',
        'Choose the process you want to work in. New processes will be added here.',
        'Wählen Sie den Prozess, in dem Sie arbeiten möchten. Neue Prozesse werden hier ergänzt.',
        'Choisissez le processus dans lequel vous souhaitez travailler. De nouveaux processus seront ajoutés ici.',
    ),
    'hub.none': _s(
        'Twoja rola nie ma dostępu do żadnego procesu. Skontaktuj się z administratorem.',
        'Your role has no access to any process. Contact an administrator.',
        'Ihre Rolle hat auf keinen Prozess Zugriff. Wenden Sie sich an einen Administrator.',
        "Votre rôle n'a accès à aucun processus. Contactez un administrateur.",
    ),
    'denied.title': _s('Brak dostępu', 'Access denied', 'Zugriff verweigert', 'Accès refusé'),
    'denied.text': _s(
        'Twoja rola nie ma dostępu do tej sekcji. Jeśli powinna, skontaktuj się z administratorem.',
        'Your role has no access to this section. If it should, contact an administrator.',
        'Ihre Rolle hat keinen Zugriff auf diesen Bereich. Falls doch, wenden Sie sich an einen Administrator.',
        "Votre rôle n'a pas accès à cette section. Si c'est une erreur, contactez un administrateur.",
    ),
    'hub.soon': _s('Wkrótce', 'Coming soon', 'Demnächst', 'Bientôt'),
}


def normalize_lang(code):
    return code if code in LANG_CODES else DEFAULT_LANG


def tr(lang, key, **params):
    """Translate `key` into `lang` (falls back to Polish, then to the key)."""
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(lang) or entry[DEFAULT_LANG]
    return text % params if params else text


def pick(value, lang):
    """Pick a language from a {'pl': ..., 'en': ...} dict (or return a plain string unchanged)."""
    if isinstance(value, dict):
        return value.get(lang) or value.get(DEFAULT_LANG) or ''
    return value
