[app]

# (str) Titre de l'application
title = DEVOIR Mobile

# (str) Nom du package (sans espaces ni accents)
package.name = devoir30

# (str) Domaine du package (organisation inversée)
package.domain = org.crefopz

# (str) Code source (le dossier contenant main.py et devoir_core.py)
source.dir = .

# (list) Extensions incluses dans le paquet (inclut vos fichiers .dv1.json)
source.include_exts = py,png,jpg,kv,atlas,json,ttf

# (str) Version de l'application
version = 1.0

# (list) Dépendances Python nécessaires sur Android
requirements = python3,kivy
p4a.python_version = 3.11

# (str) Orientation de l'écran (portrait ou landscape ou all)
orientation = portrait

# (bool) Plein écran
fullscreen = 0

# (list) Permissions Android (lecture/écriture de fichiers si besoin)
android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE

# (int) Version cible Android API
android.api = 33

# (int) Version minimale Android supportée
android.minapi = 21

# (bool) Accepter automatiquement les licences SDK Android
android.accept_sdk_license = True

# (list) Architectures CPU cibles
android.archs = arm64-v8a, armeabi-v7a

# (bool) Copier les fichiers locaux dans le projet
android.copy_libs = 1

[buildozer]

# (int) Niveau de log (0 = minimal, 1 = normal, 2 = détaillé)
log_level = 2

# (int) Afficher l'avertissement si exécuté en root
warn_on_root = 1
