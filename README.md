# BlogSphere

Plateforme de blog multi-utilisateurs développée avec **Django** : chaque membre peut publier des articles illustrés (image ou vidéo), commenter ceux des autres et gérer son propre contenu et son profil.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2_LTS-092E20?logo=django&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5-7952B3?logo=bootstrap&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

## Fonctionnalités

- **Authentification** : inscription (nom, prénom, email), connexion et déconnexion, pages privées réservées aux utilisateurs connectés.
- **Fil d'actualité** : tous les articles publiés, avec auteur, date et média associé.
- **Publication d'articles** : titre, contenu et image ou vidéo jointe (formats contrôlés, 10 Mo maximum).
- **Gestion de ses articles** : un espace dédié pour modifier ou supprimer uniquement ses propres publications.
- **Commentaires** : chaque article dispose de son fil de commentaires.
- **Profil** : modification des informations personnelles et changement de mot de passe sans déconnexion.
- **Administration** : gestion des articles et commentaires via l'interface d'admin Django.

## Stack technique

| Couche | Technologies |
| --- | --- |
| Backend | Python 3.11, Django 5.2 LTS (vues génériques basées sur les classes) |
| Frontend | Templates Django, HTML/CSS, Bootstrap 5, Font Awesome |
| Base de données | SQLite (ORM Django, migrations) |
| Médias | Pillow, `FileField` avec validation d'extension et de taille |
| Configuration | Variables d'environnement via `python-dotenv` |

## Sécurité

Le projet applique les bonnes pratiques de sécurité, et chacune est couverte par des tests automatisés :

- **Contrôle d'accès par propriétaire (anti-IDOR)** : les vues de modification et de suppression filtrent les objets sur l'utilisateur connecté. Changer l'identifiant dans l'URL renvoie une 404 au lieu de donner accès à l'article ou au compte d'un autre.
- **Mots de passe** : hachage par Django (PBKDF2), validateurs de robustesse appliqués à l'inscription comme au changement de mot de passe.
- **CSRF** : tous les formulaires sont protégés, déconnexion comprise (en POST).
- **Uploads** : liste blanche d'extensions image/vidéo et taille maximale configurable.
- **Secrets** : aucune clé dans le code. `SECRET_KEY`, `DEBUG` et `ALLOWED_HOSTS` sont lus depuis l'environnement, et `DEBUG` vaut `False` par défaut.
- **Production** : quand `DEBUG=False`, l'application active la redirection HTTPS, HSTS, les cookies `Secure`, `X-Frame-Options: DENY` et `nosniff`. `python manage.py check --deploy` ne signale aucun problème.

## Installation

**Prérequis** : Python 3.11 ou plus récent.

```bash
git clone https://github.com/MMG262/blog_sphere.git
cd blog_sphere

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

Créez ensuite le fichier `Blog/.env` à partir du modèle :

```bash
cp Blog/.env.example Blog/.env
```

Puis générez une clé secrète et collez-la dans `DJANGO_SECRET_KEY` :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

| Variable | Rôle | Exemple |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | Clé secrète Django (obligatoire) | chaîne aléatoire générée ci-dessus |
| `DJANGO_DEBUG` | Mode développement | `True` en local, `False` en production |
| `DJANGO_ALLOWED_HOSTS` | Domaines autorisés, séparés par des virgules | `localhost,127.0.0.1` |

Initialisez la base de données et lancez le serveur :

```bash
cd Blog
python manage.py migrate
python manage.py createsuperuser   # optionnel, pour accéder à /admin/
python manage.py runserver
```

L'application est disponible sur <http://127.0.0.1:8000/>.

## Tests

```bash
cd Blog
python manage.py test gestion_blog
```

La suite couvre l'authentification, l'isolation des données entre utilisateurs (modification ou suppression d'articles et de profils d'autrui), la gestion des mots de passe, les commentaires et la validation des fichiers envoyés.

## Structure du projet

```
blog_sphere/
├── requirements.txt
└── Blog/
    ├── manage.py
    ├── .env.example          # modèle de configuration
    ├── Blog/                 # configuration du projet (settings, urls, wsgi/asgi)
    └── gestion_blog/         # application principale
        ├── models.py         # Articles, Comment (+ User de Django)
        ├── views.py          # vues génériques : CRUD articles, commentaires, profil
        ├── forms.py          # formulaires et règles de validation
        ├── tests.py          # tests fonctionnels et de sécurité
        ├── templates/        # pages HTML
        └── static/           # CSS et JavaScript
```

## Auteur

**Moustapha Gueye**, [@MMG262](https://github.com/MMG262)
