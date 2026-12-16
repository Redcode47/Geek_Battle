GEEK BATTLE — installation

Architecture :
- desktop.py : application Windows (interface graphique)
- server.py : API en ligne
- Supabase : base de données partagée
- Render : hébergement de l'API

IMPORTANT :
Les deux joueurs peuvent uniquement ajouter des points à leur propre compte.
Le serveur limite chaque score à 1 000 000 000 points.
Les PIN sont privés : ne les partagez pas publiquement.

ÉTAPE 1 — Créer la base Supabase
1. Crée un projet sur https://supabase.com
2. Ouvre SQL Editor.
3. Copie-colle tout le contenu de database.sql puis clique Run.
4. Dans Project Settings > API, récupère Project URL et service_role key.
   La service_role key est secrète : ne la donne à personne et ne la mets jamais dans desktop.py.

ÉTAPE 2 — Héberger l'API
1. Mets server.py, requirements.txt et render.yaml dans un dépôt GitHub privé.
2. Sur https://render.com, crée un nouveau Blueprint depuis ce dépôt.
3. Renseigne les variables :
   SUPABASE_URL = Project URL Supabase
   SUPABASE_SERVICE_ROLE_KEY = service_role key
   PLAYER1_PIN = code secret du joueur 1
   PLAYER2_PIN = code secret du joueur 2
   SECRET_KEY = une longue valeur aléatoire privée
4. Déploie. Render fournit une URL du type https://geek-battle-api.onrender.com
5. Ouvre cette URL : tu dois voir {"app":"GEEK BATTLE API","status":"online"}.

ÉTAPE 3 — Configurer l'application Windows
1. Ouvre desktop.py avec le Bloc-notes.
2. Remplace https://REMPLACE-MOI.onrender.com par l'URL Render réelle.
3. Installe Python 3 sur Windows si nécessaire.
4. Ouvre PowerShell dans le dossier du projet et exécute :
   py -m pip install -r requirements.txt
   py desktop.py

ÉTAPE 4 — Créer un .exe (facultatif)
Dans PowerShell :
   py -m pip install pyinstaller
   py -m PyInstaller --onefile --windowed --name GeekBattle desktop.py
Le fichier sera dans dist\GeekBattle.exe.

Chaque joueur installe l'application et choisit son numéro de joueur avec son propre PIN.
Les scores sont synchronisés par le serveur en ligne.

Dépannage :
- Si Render met le service en veille, le premier chargement peut prendre un peu de temps.
- Vérifie que l'URL dans desktop.py se termine sans /.
- Ne publie jamais la clé service_role ni les PIN.
