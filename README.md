 1. Type de site web créé
C’est un :
Site web dynamique / Application web de gestion
Pas un simple site vitrine.
Il permet :
Connexion utilisateurs
Création comptes
Gestion formations
Planification sessions
Validation inscriptions
Paiements
Export PDF
Dashboard statistiques
Donc on parle d’un logiciel web complet.
 2. Technologies utilisées
D’après le code :
Frontend :
 .HTML5
Structure du site :
 .HTML
<header>
<main>
<form>
<table>
<select>
. CSS3 personnalisé
Dans <style> :
CSS
:root {
 --primary-dark:#0b1220;
 --primary:#1d4ed8;
}
Utilisation :
couleurs modernes
gradients
cartes KPI
responsive design
. Bootstrap 5
Lien trouvé :
HTML
<link href="bootstrap.min.css">
Donc utilisé pour :
Grilles responsive
Boutons
Tableaux
Navbar
Forms propres
. JavaScript
Fonctions trouvées :
JavaScript
syncDescriptions()
syncLearnerDescriptions()
Permet :
changer automatiquement les options selon la formation choisie
Exemple :
Choix "formation digitales"
➡ affiche :
marketing digital
e-commerce
création site web
programmation
 3. Backend utilisé (presque sûr)
Le site tourne sur :
HTML
http://127.0.0.1:5000/
 Port 5000 = très souvent Flask (Python)
Donc backend probable :
 Python + Flask
Pourquoi :
Routes détectées :
HTML
/login
/logout
/password/reset
/admin/users/create
/admin/trainings/save
/admin/report/pdf
Ça ressemble exactement à Flask :
Python
@app.route('/login', methods=['POST'])
def login():
🗄️ 4. Base de données utilisée
Le site mentionne :
HTML
SQLite Persistante
Donc base utilisée :
 SQLite
Très courant avec Flask.
Stocke :
utilisateurs
formations
sessions
paiements
inscriptions
 5. Système multi-utilisateurs
Le site contient 3 rôles :
1. Admin
Peut :
gérer utilisateurs
créer formations
planifier sessions
valider inscriptions
voir dashboard
exporter PDF
2. Formateur
Probablement :
voir sessions
gérer apprenants
suivre formations
3. Apprenant
Peut :
s’inscrire
payer
suivre formations
  6. Système sécurité
Présent :
Connexion :
HTML
email + mot de passe
Changement mot de passe
Mot de passe oublié
Déconnexion
Donc niveau sécurité :
 Correct
Si backend bien codé :
sessions Flask
hash mot de passe
contrôle accès rôles
 7. Dashboard professionnel
Le site affiche KPI :
inscriptions totales
taux validation
taux paiement
nombre users
formations
sessions
 Niveau entreprise.
 8. Export PDF
Lien trouvé :
HTML
/admin/report/pdf
Donc backend utilise sûrement :
Python :
ReportLab ou
WeasyPrint ou
pdfkit
 9. Niveau Design UI
Style moderne :
dégradés bleu foncé
cards arrondies
dashboard clean
responsive mobile
EN BREF
