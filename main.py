"""
=============================================================
 Système de Gestion Universitaire — Script de démonstration
 Université de Nouakchott - M1 Intelligence Artificielle
 Projet Traitement des Données 2025-2026
=============================================================
 Ce fichier démontre toutes les fonctionnalités du système :
   1. Consultation des entités existantes
   2. Ajout d'un nouvel étudiant
   3. Inscription d'un étudiant à un cours
   4. Attribution de notes
   5. Génération d'un relevé de notes
   6. Statistiques d'un cours
   7. Mise à jour et suppression
=============================================================
"""

import sys
import os

# Ajout du répertoire courant au chemin de recherche
sys.path.insert(0, os.path.dirname(__file__))

from services import GestionEtudiants, GestionEnseignants, GestionCours, GestionInscriptions


def separateur(titre: str) -> None:
    """Affiche un séparateur de section."""
    print(f"\n{'━' * 60}")
    print(f"  {titre}")
    print(f"{'━' * 60}")


# ══════════════════════════════════════════════════════════
#  1. CONSULTATION DES DONNÉES INITIALES
# ══════════════════════════════════════════════════════════
separateur("1. CONSULTATION DES DONNÉES EXISTANTES")

print("\n📚 Cours disponibles :")
for cours in GestionCours.lister_tous():
    places = GestionCours.places_disponibles(cours.id)
    print(f"   {cours}  — {places} place(s) disponible(s)")

print("\n👩‍🎓 Étudiants inscrits :")
for etu in GestionEtudiants.lister_tous():
    print(f"   {etu}")

print("\n👨‍🏫 Corps enseignant :")
for ens in GestionEnseignants.lister_tous():
    print(f"   {ens}")


# ══════════════════════════════════════════════════════════
#  2. AJOUT D'UN NOUVEL ÉTUDIANT
# ══════════════════════════════════════════════════════════
separateur("2. AJOUT D'UN NOUVEL ÉTUDIANT")

nouvel_etudiant = GestionEtudiants.ajouter(
    nom="Ould Mohamed",
    prenom="Sidi",
    email="sidi.ouldmohamed@univ-nkc.mr",
    date_naissance="2000-11-05",
    departement_id="DEP-INFO",
    niveau="M1"
)


# ══════════════════════════════════════════════════════════
#  3. INSCRIPTION D'UN ÉTUDIANT À UN COURS
# ══════════════════════════════════════════════════════════
separateur("3. INSCRIPTION AUX COURS")

# Inscription du nouvel étudiant à deux cours
ins1 = GestionInscriptions.inscrire(nouvel_etudiant.id, "CRS-001")
ins2 = GestionInscriptions.inscrire(nouvel_etudiant.id, "CRS-003")

# Test de doublon (doit lever une erreur)
print("\n[INFO] Test doublon (inscription déjà existante) :")
try:
    GestionInscriptions.inscrire(nouvel_etudiant.id, "CRS-001")
except ValueError as e:
    print(f"   [OK] Erreur correctement levee : {e}")


# ══════════════════════════════════════════════════════════
#  4. ATTRIBUTION DES NOTES
# ══════════════════════════════════════════════════════════
separateur("4. ATTRIBUTION DES NOTES")

# Notes pour le nouvel étudiant
GestionInscriptions.attribuer_notes(ins1.id, cc=13.5, examen=15.0)
GestionInscriptions.attribuer_notes(ins2.id, cc=8.0, examen=9.5)

# Notes pour les étudiants préexistants (calculer les notes finales)
print("\n📝 Calcul des notes finales pour les inscriptions existantes :")
import database as db
from models import Inscription

for insc_data in db.lire_tous("inscriptions"):
    insc = Inscription.from_dict(insc_data)
    if (insc.notes.controle_continu is not None
            and insc.notes.examen_final is not None
            and insc.notes.note_finale is None):
        GestionInscriptions.attribuer_notes(
            insc.id,
            cc=insc.notes.controle_continu,
            examen=insc.notes.examen_final
        )


# ══════════════════════════════════════════════════════════
#  5. RELEVÉS DE NOTES
# ══════════════════════════════════════════════════════════
separateur("5. RELEVÉS DE NOTES PAR ÉTUDIANT")

for etu in GestionEtudiants.lister_tous():
    GestionInscriptions.releve_de_notes(etu.id)


# ══════════════════════════════════════════════════════════
#  6. STATISTIQUES PAR COURS
# ══════════════════════════════════════════════════════════
separateur("6. STATISTIQUES PAR COURS")

for cours in GestionCours.lister_tous():
    stats = GestionInscriptions.statistiques_cours(cours.id)
    if "message" in stats:
        print(f"\n📊 {cours.intitule} : {stats['message']}")
    else:
        print(f"\n📊 {stats['intitule']} ({stats['cours_id']})")
        print(f"   Inscrits         : {stats['nb_inscrits']}")
        print(f"   Notes saisies    : {stats['nb_notes_saisies']}")
        print(f"   Note minimale    : {stats['note_min']}/20")
        print(f"   Note maximale    : {stats['note_max']}/20")
        print(f"   Moyenne de classe: {stats['moyenne_classe']}/20")
        print(f"   Taux de réussite : {stats['taux_reussite']}")


# ══════════════════════════════════════════════════════════
#  7. MISE À JOUR ET SUPPRESSION
# ══════════════════════════════════════════════════════════
separateur("7. MISE À JOUR ET SUPPRESSION")

# Mise à jour de l'email d'un étudiant
print("\n[EDIT] Mise a jour de l'email de ETU-001 :")
GestionEtudiants.mettre_a_jour("ETU-001", email="aminata.diallo.m1@univ-nkc.mr")

# Vérification de la mise à jour
etu_maj = GestionEtudiants.obtenir("ETU-001")
print(f"   Nouvel email : {etu_maj.email}")

# Tentative de suppression d'un étudiant avec des inscriptions (doit échouer)
print("\n[DEL] Tentative de suppression de ETU-001 (avec inscriptions) :")
GestionEtudiants.supprimer("ETU-001")

# Suppression du nouvel étudiant (après suppression de ses inscriptions)
print(f"\n[DEL] Suppression propre de {nouvel_etudiant.id} :")
for insc_data in db.rechercher("inscriptions", etudiant_id=nouvel_etudiant.id):
    db.supprimer("inscriptions", insc_data["id"])
    print(f"   Inscription {insc_data['id']} supprimée.")
GestionEtudiants.supprimer(nouvel_etudiant.id)


# ══════════════════════════════════════════════════════════
#  FIN
# ══════════════════════════════════════════════════════════
separateur("DÉMONSTRATION TERMINÉE")
print("\n  Le système de gestion universitaire fonctionne correctement.")
print(f"  Fichiers JSON mis à jour dans : {os.path.join(os.path.dirname(__file__), 'data')}\n")
