"""
=============================================================
 Système de Gestion Universitaire - Couche d'accès aux données
 Université de Nouakchott - M1 Intelligence Artificielle
=============================================================
 Ce module gère la persistance JSON :
   - Lecture / Écriture des fichiers .json
   - Génération des identifiants uniques
   - Validation de l'intégrité référentielle
=============================================================
"""

import json
import os
from typing import Any

# ─── Répertoire des fichiers de données ───────────────────
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

# ─── Chemins des fichiers JSON ────────────────────────────
FICHIERS = {
    "etudiants":    os.path.join(DATA_DIR, "etudiants.json"),
    "enseignants":  os.path.join(DATA_DIR, "enseignants.json"),
    "cours":        os.path.join(DATA_DIR, "cours.json"),
    "inscriptions": os.path.join(DATA_DIR, "inscriptions.json"),
    "departements": os.path.join(DATA_DIR, "departements.json"),
    "salles":       os.path.join(DATA_DIR, "salles.json"),
}

# ─── Préfixes des identifiants ────────────────────────────
PREFIXES = {
    "etudiants":    "ETU",
    "enseignants":  "ENS",
    "cours":        "CRS",
    "inscriptions": "INS",
    "departements": "DEP",
    "salles":       "SAL",
}


# ─────────────────────────────────────────────────────────
#  Fonctions de bas niveau : lecture / écriture JSON
# ─────────────────────────────────────────────────────────

def lire_fichier(collection: str) -> list[dict]:
    """
    Lit le fichier JSON correspondant à la collection donnée.
    Retourne une liste de dictionnaires.
    """
    chemin = FICHIERS[collection]
    if not os.path.exists(chemin):
        return []
    with open(chemin, "r", encoding="utf-8") as f:
        donnees = json.load(f)
    # La clé racine porte le même nom que la collection
    return donnees.get(collection, [])


def ecrire_fichier(collection: str, liste: list[dict]) -> None:
    """
    Écrit la liste dans le fichier JSON correspondant.
    Respecte le format {collection: [...]} utilisé dans les fichiers.
    """
    chemin = FICHIERS[collection]
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump({collection: liste}, f, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────
#  Génération d'identifiants uniques
# ─────────────────────────────────────────────────────────

def generer_id(collection: str) -> str:
    """
    Génère un identifiant unique de la forme PREFIX-NNN
    en se basant sur le plus grand numéro existant + 1.

    Exemple : si "ETU-002" existe déjà → retourne "ETU-003"
    """
    prefix = PREFIXES[collection]
    liste = lire_fichier(collection)
    if not liste:
        return f"{prefix}-001"

    # Extraction des numéros existants
    numeros = []
    for item in liste:
        try:
            num = int(item["id"].split("-")[-1])
            numeros.append(num)
        except (ValueError, KeyError, IndexError):
            continue

    prochain = max(numeros) + 1 if numeros else 1
    return f"{prefix}-{prochain:03d}"


# ─────────────────────────────────────────────────────────
#  Opérations CRUD génériques
# ─────────────────────────────────────────────────────────

def inserer(collection: str, objet: Any) -> dict:
    """
    Insère un nouvel objet dans la collection.
    L'objet doit implémenter .to_dict()
    Retourne le dictionnaire inséré.
    """
    liste = lire_fichier(collection)
    nouveau = objet.to_dict()

    # Vérification de l'unicité de l'ID
    ids_existants = [item["id"] for item in liste]
    if nouveau["id"] in ids_existants:
        raise ValueError(f"L'ID '{nouveau['id']}' existe déjà dans '{collection}'.")

    liste.append(nouveau)
    ecrire_fichier(collection, liste)
    return nouveau


def lire_par_id(collection: str, id: str) -> dict | None:
    """Retourne l'enregistrement correspondant à l'ID, ou None."""
    liste = lire_fichier(collection)
    for item in liste:
        if item.get("id") == id:
            return item
    return None


def lire_tous(collection: str) -> list[dict]:
    """Retourne tous les enregistrements d'une collection."""
    return lire_fichier(collection)


def mettre_a_jour(collection: str, id: str, champs: dict) -> dict | None:
    """
    Met à jour les champs spécifiés d'un enregistrement existant.
    Retourne l'enregistrement mis à jour, ou None si introuvable.
    """
    liste = lire_fichier(collection)
    for item in liste:
        if item.get("id") == id:
            item.update(champs)
            ecrire_fichier(collection, liste)
            return item
    return None


def supprimer(collection: str, id: str) -> bool:
    """
    Supprime l'enregistrement avec l'ID donné.
    Retourne True si supprimé, False si introuvable.
    """
    liste = lire_fichier(collection)
    nouvelle_liste = [item for item in liste if item.get("id") != id]
    if len(nouvelle_liste) == len(liste):
        return False  # Aucun élément supprimé
    ecrire_fichier(collection, nouvelle_liste)
    return True


def rechercher(collection: str, **criteres) -> list[dict]:
    """
    Filtre les enregistrements selon des critères clé=valeur.
    Exemple : rechercher("inscriptions", etudiant_id="ETU-001")
    """
    liste = lire_fichier(collection)
    resultats = []
    for item in liste:
        if all(item.get(k) == v for k, v in criteres.items()):
            resultats.append(item)
    return resultats
