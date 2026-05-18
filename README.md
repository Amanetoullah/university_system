# Systeme de Gestion Universitaire (SGU)

**Universite de Nouakchott — Faculte des Sciences et Techniques**  
**Departement d'Informatique — M1 Intelligence Artificielle**  
**Projet : Traitement des Donnees · Annee 2025-2026**

---

## Table des Matieres

1. [Description du Projet](#1-description-du-projet)
2. [Architecture du Systeme](#2-architecture-du-systeme)
3. [Modele de Donnees et Relations](#3-modele-de-donnees-et-relations)
4. [Structure des Fichiers](#4-structure-des-fichiers)
5. [Fonctionnalites](#5-fonctionnalites)
6. [Guide d Installation et Lancement](#6-guide-dinstallation-et-lancement)
7. [Guide d Utilisation](#7-guide-dutilisation)
8. [Description Detaillee des Fichiers](#8-description-detaillee-des-fichiers)
9. [Regles Metier](#9-regles-metier)
10. [Technologies Utilisees](#10-technologies-utilisees)

---

## 1. Description du Projet

Le **Systeme de Gestion Universitaire** est une application Python complete qui permet de gerer les entites et processus academiques d'une universite : etudiants, enseignants, cours, inscriptions pédagogiques et notes.

### Points cles

- **Persistance JSON** : aucune base de donnees externe requise, toutes les donnees sont stockees dans des fichiers `.json`
- **Architecture en couches** : separation stricte entre les modeles, la logique metier et les interfaces
- **Double interface** : une interface web moderne (Flask) et une interface console interactive
- **Integrite referentielle** : verifications de contraintes lors des suppressions et insertions

### Deux modes d'execution

| Mode | Fichier | Acces |
|------|---------|-------|
| Interface Web | `ui.py` | Navigateur : http://127.0.0.1:5000 |
| Interface Console | `app.py` | Terminal : menus interactifs |
| Demonstration | `main.py` | Terminal : scenario automatique |

---

## 2. Architecture du Systeme

Le systeme est organise en **quatre couches** strictement separees :

```
+-------------------------------------------------------------+
|                     COUCHES APPLICATIVES                    |
+-------------------------------------------------------------+
|  Interface Web Flask          (ui.py)                       |
|  Interface Console            (app.py)                      |
|  Script de demonstration      (main.py)                     |
+-------------------------------------------------------------+
|                COUCHE SERVICES (services.py)                |
|                                                             |
|  GestionEtudiants    |  GestionEnseignants                  |
|  GestionCours        |  GestionInscriptions                 |
|  GestionDepartements |  GestionSalles                       |
+-------------------------------------------------------------+
|                COUCHE MODELES (models.py)                   |
|                                                             |
|  Etudiant   |  Enseignant  |  Cours  |  Inscription         |
|  Notes      |  Departement |  Salle                         |
+-------------------------------------------------------------+
|              COUCHE DONNEES (database.py)                   |
|                                                             |
|  lire_fichier    |  ecrire_fichier  |  generer_id           |
|  inserer         |  lire_par_id     |  mettre_a_jour         |
|  supprimer       |  rechercher                              |
+-------------------------------------------------------------+
|               PERSISTANCE JSON  (data/)                     |
|                                                             |
|  etudiants.json   |  enseignants.json  |  cours.json        |
|  inscriptions.json|  departements.json |  salles.json        |
+-------------------------------------------------------------+
```

### Flux de donnees

```
Utilisateur
    |
    v
Interface (ui.py ou app.py)
    |
    v
Service (ex: GestionInscriptions.inscrire)
    |-- valide les regles metier
    |-- appelle database.py
    v
database.py
    |-- lit/ecrit le fichier JSON
    v
data/inscriptions.json
```

---

## 3. Modele de Donnees et Relations

### Diagramme Entite-Relation

```
+----------------+          +------------------+
|  Departement   |          |     Salle        |
|----------------|          |------------------|
| id (PK)        |          | id (PK)          |
| nom            |          | code             |
| chef_id (FK) --+--+       | capacite         |
+----------------+  |       | type             |
        |            |       +---------+--------+
        | appartient |                 | assignee a
        |            |       +---------v--------+
        v            |       |      Cours       |
+----------------+  |       |------------------|
|   Etudiant     |  |       | id (PK)          |
|----------------|  |       | code             |
| id (PK)        |  |       | intitule         |
| nom            |  |       | credits          |
| prenom         |  |       | heures_cm        |
| email          |  |       | heures_td        |
| date_naissance |  |       | semestre         |
| departement_id +--+       | annee_univ       |
| niveau         |          | enseignant_id (FK)+---+
| filiere        |          | departement_id (FK)    |
| date_insc      |          | capacite_max     |    |
| actif          |          | niveau           |    |
+-------+--------+          | filiere          |    |
        |                   | salle (FK)       |    |
        | inscrit a         +------------------+    |
        v                                           |
+----------------+          +------------------+    |
|  Inscription   |          |   Enseignant     |    |
|----------------|          |------------------|    |
| id (PK)        |          | id (PK)          |<---+
| etudiant_id (FK)          | nom              |
| cours_id (FK)  |          | prenom           |
| date_insc      |          | email            |
| statut         |          | specialite       |
| notes          |          | grade            |
|   controle_cont|          | departement_id   |
|   examen_final |          | date_recrutement |
|   tp           |          | actif            |
|   rattrapage   |          +------------------+
|   note_finale  |
+----------------+
```

### Cles Primaires et Etrangeres

| Entite | Cle Primaire | Format | Cles Etrangeres |
|--------|-------------|--------|-----------------|
| Departement | `id` | `DEP-001` | `chef_id` → Enseignant.id |
| Enseignant | `id` | `ENS-001` | `departement_id` → Departement.id |
| Etudiant | `id` | `ETU-001` | `departement_id` → Departement.id |
| Cours | `id` | `CRS-001` | `enseignant_id` → Enseignant.id, `departement_id` → Departement.id, `salle` → Salle.id |
| Inscription | `id` | `INS-001` | `etudiant_id` → Etudiant.id, `cours_id` → Cours.id |
| Salle | `id` | `SAL-001` | aucune |

### Statuts d'Inscription

| Statut | Condition |
|--------|-----------|
| `actif` | Inscrit, notes non encore saisies |
| `valide` | Note finale >= 10/20 |
| `echec` | Note finale < 10/20 |
| `abandonne` | L'etudiant a abandonne le cours |

### Formule de Calcul des Notes

```
Avec TP    :  Note Finale = (Examen x 3 + CC x 2 + TP x 1) / 6
Sans TP    :  Note Finale = (Examen x 3 + CC x 2) / 5
Rattrapage :  si Rattrapage > Examen Final, alors Examen = Rattrapage
```


---

## 4. Structure des Fichiers

```
university_system/
|
|-- README.md                  <- Ce fichier de documentation
|
|-- models.py                  <- Classes de donnees (Etudiant, Cours, etc.)
|-- database.py                <- Fonctions CRUD sur les fichiers JSON
|-- services.py                <- Logique metier et regles de gestion
|-- ui.py                      <- Interface Web Flask (recommandee)
|-- app.py                     <- Interface Console interactive
|-- main.py                    <- Script de demonstration automatique
|-- generate_doc.py            <- Generation de document Word
|-- generate_rapport.py        <- Generation du rapport PDF
|
|-- data/                      <- Base de donnees JSON
|   |-- etudiants.json         <- Donnees des etudiants
|   |-- enseignants.json       <- Donnees des enseignants
|   |-- cours.json             <- Donnees des cours
|   |-- inscriptions.json      <- Inscriptions et notes
|   |-- departements.json      <- Departements universitaires
|   `-- salles.json            <- Salles, amphitheatres, labos
|
`-- templates/                 <- Pages HTML (Jinja2 / Flask)
    |-- base.html              <- Template parent (CSS global, sidebar, topbar)
    |-- dashboard.html         <- Tableau de bord principal
    |-- etudiants.html         <- Liste des etudiants avec filtres
    |-- etudiant_form.html     <- Formulaire ajout et modification etudiant
    |-- enseignants.html       <- Liste des enseignants
    |-- enseignant_form.html   <- Formulaire ajout enseignant
    |-- cours.html             <- Liste des cours avec places disponibles
    |-- cours_form.html        <- Formulaire creation de cours
    |-- inscriptions.html      <- Vue generale des inscriptions
    |-- inscription_form.html  <- Formulaire d'inscription
    |-- notes_form.html        <- Saisie CC, Examen, TP, Rattrapage
    |-- releve.html            <- Releve de notes officiel (imprimable)
    |-- stats_cours.html       <- Statistiques detaillees d'un cours
    `-- attestation.html       <- Attestation d'inscription
```

---

## 5. Fonctionnalites

### Gestion des Etudiants

| Fonctionnalite | Web | Console |
|----------------|:---:|:-------:|
| Lister tous les etudiants | Oui | Oui |
| Filtrer par filiere, niveau ou matricule | Oui | Non |
| Ajouter un etudiant | Oui | Oui |
| Modifier email, niveau ou filiere | Oui | Oui |
| Supprimer (avec verification des dependances) | Oui | Oui |
| Voir le releve de notes | Oui | Oui |
| Generer une attestation d'inscription | Oui | Non |
| Inscription automatique par filiere | Oui | Non |

### Gestion des Enseignants

| Fonctionnalite | Web | Console |
|----------------|:---:|:-------:|
| Lister tous les enseignants | Oui | Oui |
| Ajouter un enseignant | Oui | Oui |
| Modifier email ou grade | Oui | Oui |
| Supprimer (si aucun cours assigne) | Oui | Oui |

### Gestion des Cours

| Fonctionnalite | Web | Console |
|----------------|:---:|:-------:|
| Lister les cours avec places disponibles | Oui | Oui |
| Ajouter un cours (niveau, filiere, salle) | Oui | Oui |
| Modifier intitule et capacite | Oui | Oui |
| Supprimer (si aucun inscrit) | Oui | Oui |
| Voir statistiques detaillees d'un cours | Oui | Oui |

### Inscriptions et Notes

| Fonctionnalite | Web | Console |
|----------------|:---:|:-------:|
| Inscrire un etudiant a un cours | Oui | Oui |
| Verification anti-doublon | Oui | Oui |
| Verification de la capacite maximale | Oui | Oui |
| Saisir CC, Examen, TP, Rattrapage | Oui | Oui |
| Calcul automatique de la note finale | Oui | Oui |
| Logique rattrapage (meilleure note retenue) | Oui | Oui |
| Mise a jour automatique du statut | Oui | Oui |

### Rapports et Statistiques

| Fonctionnalite | Web | Console |
|----------------|:---:|:-------:|
| Releve de notes officiel (imprimable) | Oui | Oui |
| Attestation d'inscription | Oui | Non |
| Moyenne generale ponderee par credits ECTS | Oui | Oui |
| Mention academique | Oui | Oui |
| Statistiques par cours (min, max, moyenne) | Oui | Oui |
| Classement des etudiants par moyenne | Oui | Oui |
| Taux de reussite global | Oui | Oui |
| API JSON /api/stats | Oui | Non |

---

## 6. Guide d'Installation et Lancement

### Prerequis

- Python 3.10 ou superieur ([telecharger sur python.org](https://python.org))
- pip (inclus avec Python)

### Installation des dependances

```bash
pip install flask
pip install reportlab
```

### Verification de la structure

Apres installation, verifier que le dossier `data/` contient bien les six fichiers JSON :

```
data/cours.json
data/departements.json
data/enseignants.json
data/etudiants.json
data/inscriptions.json
data/salles.json
```

---

## 7. Guide d'Utilisation

### Methode 1 — Interface Web (Recommandee)

```bash
python ui.py
```

Ouvrir ensuite le navigateur a l'adresse : **http://127.0.0.1:5000**

#### Tableau des URLs disponibles

| URL | Description |
|-----|-------------|
| `/` | Tableau de bord general |
| `/etudiants` | Liste des etudiants avec filtres |
| `/etudiants/ajouter` | Formulaire d'ajout d'etudiant |
| `/etudiants/<id>/modifier` | Modifier un etudiant existant |
| `/etudiants/<id>/releve` | Releve de notes (imprimable) |
| `/etudiants/<id>/attestation` | Attestation d'inscription |
| `/enseignants` | Liste des enseignants |
| `/enseignants/ajouter` | Ajouter un enseignant |
| `/cours` | Liste des cours avec places |
| `/cours/ajouter` | Creer un nouveau cours |
| `/cours/<id>/stats` | Statistiques d'un cours |
| `/inscriptions` | Vue des inscriptions |
| `/inscriptions/inscrire` | Inscrire un etudiant |
| `/inscriptions/<id>/notes` | Saisir les notes |
| `/api/stats` | Donnees JSON (API) |

### Methode 2 — Interface Console

```bash
python app.py
```

Le menu suivant apparait dans le terminal :

```
================================================================
  [SGU] SYSTEME DE GESTION UNIVERSITAIRE
      Universite de Nouakchott - M1 Intelligence Artificielle
================================================================
    1. Gestion des Etudiants
    2. Gestion des Enseignants
    3. Gestion des Cours
    4. Inscriptions & Notes
    5. Statistiques globales
    6. Quitter

  Votre choix :
```

Naviguer avec les chiffres et valider avec la touche Entree.

### Methode 3 — Script de Demonstration

```bash
python main.py
```

Ce script execute automatiquement un scenario complet :

1. Affichage des donnees initiales (etudiants, cours, enseignants)
2. Ajout d'un nouvel etudiant
3. Inscription a deux cours avec verification de doublon
4. Attribution de notes et calcul des moyennes
5. Affichage des releves de notes de tous les etudiants
6. Affichage des statistiques de chaque cours
7. Test de mise a jour et de suppression
8. Nettoyage des donnees de test

### Methode 4 — Generation du Rapport PDF



Un fichier `Rapport_C22643_Traitement_des_Données_2026` de 5 pages est genere dans le dossier du projet.

---

## 8. Description Detaillee des Fichiers

### models.py — Classes de donnees

| Classe | Attributs | Methodes |
|--------|-----------|---------|
| `Etudiant` | id, nom, prenom, email, date_naissance, departement_id, niveau, filiere, date_inscription, actif | `to_dict()`, `from_dict()` |
| `Enseignant` | id, nom, prenom, email, specialite, grade, departement_id, date_recrutement, actif | `to_dict()`, `from_dict()` |
| `Cours` | id, code, intitule, credits, heures_cm, heures_td, semestre, annee_universitaire, enseignant_id, departement_id, capacite_max, niveau, filiere, salle | `to_dict()`, `from_dict()` |
| `Notes` | controle_continu, examen_final, tp, rattrapage, note_finale | `calculer_note_finale()`, `est_valide()` |
| `Inscription` | id, etudiant_id, cours_id, date_inscription, statut, notes | `to_dict()`, `from_dict()` |
| `Departement` | id, nom, chef_id | `to_dict()`, `from_dict()` |
| `Salle` | id, code, capacite, type | `to_dict()`, `from_dict()` |

### database.py — Acces aux donnees

| Fonction | Role |
|----------|------|
| `lire_fichier(collection)` | Lit le fichier JSON et retourne la liste |
| `ecrire_fichier(collection, liste)` | Ecrit la liste dans le fichier JSON |
| `generer_id(collection)` | Genere un ID unique du format PREFIX-NNN |
| `inserer(collection, objet)` | Insere un objet (verifie l'unicite de l'ID) |
| `lire_par_id(collection, id)` | Retourne un enregistrement par son ID |
| `lire_tous(collection)` | Retourne tous les enregistrements |
| `mettre_a_jour(collection, id, champs)` | Met a jour des champs specifiques |
| `supprimer(collection, id)` | Supprime un enregistrement |
| `rechercher(collection, **criteres)` | Filtre par criteres cle=valeur |

### services.py — Logique metier

| Service | Methodes disponibles | Regles appliquees |
|---------|---------------------|-------------------|
| `GestionEtudiants` | ajouter, obtenir, lister_tous, mettre_a_jour, supprimer | Blocage suppression si inscriptions actives |
| `GestionEnseignants` | ajouter, obtenir, lister_tous, mettre_a_jour, supprimer | Blocage suppression si cours assignes |
| `GestionCours` | ajouter, obtenir, lister_tous, mettre_a_jour, supprimer, places_disponibles | Validation enseignant + departement + salle |
| `GestionInscriptions` | inscrire, inscrire_a_tous_les_cours, attribuer_notes, calculer_moyenne_etudiant, releve_de_notes, statistiques_cours | Anti-doublon, capacite max, calcul pondere |
| `GestionDepartements` | ajouter, obtenir, lister_tous | CRUD basique |
| `GestionSalles` | ajouter, obtenir, lister_tous | CRUD basique |

### ui.py — Interface Web Flask

Routes definies :

```
GET      /                                 -> Tableau de bord
GET      /etudiants                        -> Liste etudiants
GET/POST /etudiants/ajouter               -> Ajouter etudiant
GET/POST /etudiants/<id>/modifier         -> Modifier etudiant
POST     /etudiants/<id>/supprimer        -> Supprimer etudiant
GET      /etudiants/<id>/releve           -> Releve de notes
GET      /etudiants/<id>/attestation      -> Attestation
POST     /etudiants/<id>/inscription_auto -> Inscription auto
GET      /enseignants                     -> Liste enseignants
GET/POST /enseignants/ajouter            -> Ajouter enseignant
POST     /enseignants/<id>/supprimer     -> Supprimer enseignant
GET      /cours                          -> Liste cours
GET/POST /cours/ajouter                  -> Creer cours
GET      /cours/<id>/stats               -> Stats cours
POST     /cours/<id>/supprimer           -> Supprimer cours
GET      /inscriptions                   -> Liste inscriptions
GET/POST /inscriptions/inscrire          -> Inscrire
GET/POST /inscriptions/<id>/notes        -> Saisir notes
GET      /api/stats                      -> API JSON
```


---

## 9. Regles Metier

| Regle | Description |
|-------|-------------|
| Integrite referentielle | Un etudiant ou enseignant ne peut etre supprime s'il a des liens actifs |
| Capacite maximale | Une inscription est refusee si le cours est complet |
| Anti-doublon | Un etudiant ne peut pas s'inscrire deux fois au meme cours |
| Rattrapage | La meilleure note entre examen et rattrapage est retenue automatiquement |
| Moyenne ponderee | Calculee selon les credits ECTS de chaque cours |
| Inscription automatique | Filtre par niveau + departement + filiere de l'etudiant |
| Validation enseignant | Un cours ne peut etre cree sans un enseignant existant |
| Validation departement | Un cours doit appartenir a un departement existant |

---

## 10. Technologies Utilisees

| Technologie | Version | Usage |
|-------------|---------|-------|
| Python | 3.10+ | Langage principal |
| Flask | 3.x | Serveur web et routing |
| Jinja2 | Inclus avec Flask | Moteur de templates HTML |
| JSON | Standard Python | Persistance des donnees |
| ReportLab | 4.x | Generation du rapport PDF |
| HTML5 / CSS3 | — | Interface web |
| JavaScript | Vanilla | Menus dynamiques dans les formulaires |

---

## Auteurs

**Projet Traitement des Donnees — 2025-2026**  
Universite de Nouakchott — Faculte des Sciences et Techniques  
Departement d'Informatique — M1 Intelligence Artificielle

---


