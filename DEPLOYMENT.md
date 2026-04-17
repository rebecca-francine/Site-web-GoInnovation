# GO INNOVATION - Deployment Production

## 1) Preparation locale

```bash
pip install -r requirements.txt
```

Copier `.env.example` vers `.env` et definir:

- `FLASK_SECRET_KEY` (obligatoire, valeur longue et unique)
- `SESSION_COOKIE_SECURE=1` (en production HTTPS)

## 2) Lancement production

### Option A (Linux / cloud standard): Gunicorn

```bash
gunicorn -w 3 -b 0.0.0.0:8000 wsgi:app
```

### Option B (Windows server): Waitress

```bash
waitress-serve --listen=0.0.0.0:8000 wsgi:app
```

## 3) Reverse proxy Nginx

Utiliser le fichier `nginx-site.conf` comme base.

### Activer HTTPS (Let's Encrypt)

```bash
sudo apt update
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d example.com -d www.example.com
```

## 4) Exposition publique (pour etre trouvable sur Google)

Le site doit etre accessible sur un domaine public:

- `https://votre-domaine/`
- `https://votre-domaine/robots.txt`
- `https://votre-domaine/sitemap.xml`

## 5) Indexation "GO INNOVATION inscription"

1. Creer un compte [Google Search Console](https://search.google.com/search-console)
2. Ajouter le domaine.
3. Soumettre `https://votre-domaine/sitemap.xml`.
4. Faire pareil sur [Bing Webmaster Tools](https://www.bing.com/webmasters).
5. Ajouter au moins quelques pages publiques (presentation, contact, inscription) qui contiennent l'expression:
   - `GO INNOVATION inscription`
6. Attendre l'indexation (quelques jours a semaines).

## 6) Checklist production

- [ ] `FLASK_SECRET_KEY` fort et prive
- [ ] HTTPS actif
- [ ] Sauvegarde reguliere de `training_manager.db`
- [ ] Logs serveur actifs
- [ ] Robots + sitemap accessibles
- [ ] Search Console et Bing soumis
