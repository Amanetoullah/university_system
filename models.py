"""
=============================================================
 Système de Gestion Universitaire - Modèles de données
 Université de Nouakchott - M1 Intelligence Artificielle
 Projet Traitement des Données 2025-2026
=============================================================
 Ce module définit les classes (entités) du système :
   - Etudiant
   - Enseignant
   - Cours
   - Inscription
=============================================================
"""

from datetime import date, datetime
from typing import Optional


# ─────────────────────────────────────────
#  Classe Etudiant
# ─────────────────────────────────────────
class Etudiant:
    """
    Représente un étudiant inscrit à l'université.
    Clé primaire : id  (ex: "ETU-001")
    Clé étrangère : departement_id → référence un département
    """

    def __init__(
        self,
        id: str,
        nom: str,
        prenom: str,
        email: str,
        date_naissance: str,
        departement_id: str,
        niveau: str,
        date_inscription: str,
        actif: bool = True,
        filiere: str = "Générale"
    ):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.date_naissance = date_naissance
        self.departement_id = departement_id
        self.niveau = niveau
        self.date_inscription = date_inscription
        self.actif = actif
        self.filiere = filiere

    def to_dict(self) -> dict:
        """Sérialise l'objet en dictionnaire (pour sauvegarde JSON)."""
        return {
            "id": self.id,
            "nom": self.nom,
            "prenom": self.prenom,
            "email": self.email,
            "date_naissance": self.date_naissance,
            "departement_id": self.departement_id,
            "niveau": self.niveau,
            "date_inscription": self.date_inscription,
            "actif": self.actif,
            "filiere": self.filiere
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Etudiant":
        """Désérialise un dictionnaire en objet Etudiant."""
        return cls(**data)

    def __repr__(self) -> str:
        return f"Etudiant({self.id} | {self.prenom} {self.nom} | {self.niveau})"


# ─────────────────────────────────────────
#  Classe Enseignant
# ─────────────────────────────────────────
class Enseignant:
    """
    Représente un enseignant de l'université.
    Clé primaire : id  (ex: "ENS-001")
    Clé étrangère : departement_id → référence un département
    """

    def __init__(
        self,
        id: str,
        nom: str,
        prenom: str,
        email: str,
        specialite: str,
        grade: str,
        departement_id: str,
        date_recrutement: str,
        actif: bool = True
    ):
        self.id = id
        self.nom = nom
        self.prenom = prenom
        self.email = email
        self.specialite = specialite
        self.grade = grade
        self.departement_id = departement_id
        self.date_recrutement = date_recrutement
        self.actif = actif

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "nom": self.nom,
            "prenom": self.prenom,
            "email": self.email,
            "specialite": self.specialite,
            "grade": self.grade,
            "departement_id": self.departement_id,
            "date_recrutement": self.date_recrutement,
            "actif": self.actif
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Enseignant":
        return cls(**data)

    def __repr__(self) -> str:
        return f"Enseignant({self.id} | {self.grade} {self.prenom} {self.nom})"


# ─────────────────────────────────────────
#  Classe Cours
# ─────────────────────────────────────────
class Cours:
    """
    Représente un cours dispensé à l'université.
    Clé primaire  : id          (ex: "CRS-001")
    Clés étrangères : enseignant_id → Enseignant
                      departement_id → Département
    """

    def __init__(
        self,
        id: str,
        code: str,
        intitule: str,
        credits: int,
        heures_cm: int,
        heures_td: int,
        semestre: str,
        annee_universitaire: str,
        enseignant_id: str,
        departement_id: str,
        capacite_max: int,
        description: str = "",
        niveau: str = "L1",
        salle: str = "Non assignée",
        filiere: str = "Générale"
    ):
        self.id = id
        self.code = code
        self.intitule = intitule
        self.credits = credits
        self.heures_cm = heures_cm
        self.heures_td = heures_td
        self.semestre = semestre
        self.annee_universitaire = annee_universitaire
        self.enseignant_id = enseignant_id
        self.departement_id = departement_id
        self.capacite_max = capacite_max
        self.description = description
        self.niveau = niveau
        self.salle = salle
        self.filiere = filiere

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "intitule": self.intitule,
            "credits": self.credits,
            "heures_cm": self.heures_cm,
            "heures_td": self.heures_td,
            "semestre": self.semestre,
            "annee_universitaire": self.annee_universitaire,
            "enseignant_id": self.enseignant_id,
            "departement_id": self.departement_id,
            "capacite_max": self.capacite_max,
            "description": self.description,
            "niveau": self.niveau,
            "salle": self.salle,
            "filiere": self.filiere
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cours":
        return cls(**data)

    def __repr__(self) -> str:
        return f"Cours({self.id} | {self.code} - {self.intitule} | {self.credits} crédits)"


# ─────────────────────────────────────────
#  Classe Notes (objet imbriqué)
# ─────────────────────────────────────────
from typing import Optional

class Notes:
    """
    Gestion des notes d'une inscription.
    Formules :
      - Avec TP  : note_finale = (examen×3 + cc×2 + tp×1) / 6
      - Sans TP  : note_finale = (examen×3 + cc×2) / 5
      - Rattrapage : Si présent, remplace examen_final s'il est meilleur.
    """

    def __init__(self, controle_continu=None, examen_final=None, tp=None, rattrapage=None, note_finale=None):
        self.controle_continu = controle_continu
        self.examen_final = examen_final
        self.tp = tp
        self.rattrapage = rattrapage
        self.note_finale = note_finale

    def calculer_note_finale(self) -> Optional[float]:
        """Calcule la note finale selon la présence ou non d'une note TP et du rattrapage."""
        if self.controle_continu is not None and self.examen_final is not None:
            # On prend la meilleure note entre l'examen initial et le rattrapage
            examen_retenu = self.examen_final
            if self.rattrapage is not None and self.rattrapage > self.examen_final:
                examen_retenu = self.rattrapage

            if self.tp is not None:
                # Avec TP : (examen×3 + devoir×2 + tp×1) / 6
                calcul = (examen_retenu * 3 + self.controle_continu * 2 + self.tp * 1) / 6
            else:
                # Sans TP : (examen×3 + devoir×2) / 5
                calcul = (examen_retenu * 3 + self.controle_continu * 2) / 5
            self.note_finale = round(calcul, 2)
        else:
            self.note_finale = None

        return self.note_finale

    def est_valide(self) -> bool:
        """Retourne True si la note finale est >= 10/20."""
        if self.note_finale is None:
            self.calculer_note_finale()
        return self.note_finale is not None and self.note_finale >= 10.0

    def to_dict(self) -> dict:
        return {
            "controle_continu": self.controle_continu,
            "examen_final": self.examen_final,
            "tp": self.tp,
            "rattrapage": self.rattrapage,
            "note_finale": self.note_finale
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Notes":
        return cls(
            controle_continu=data.get("controle_continu"),
            examen_final=data.get("examen_final"),
            tp=data.get("tp"),
            rattrapage=data.get("rattrapage"),
            note_finale=data.get("note_finale")
        )

    def __repr__(self) -> str:
        return (f"Notes(CC={self.controle_continu}, "
                f"Exam={self.examen_final}, "
                f"TP={self.tp}, "
                f"Rattrapage={self.rattrapage}, "
                f"Finale={self.note_finale})")


# ─────────────────────────────────────────
#  Classe Inscription
# ─────────────────────────────────────────
class Inscription:
    """
    Représente l'inscription d'un étudiant à un cours.
    Clé primaire  : id           (ex: "INS-001")
    Clés étrangères : etudiant_id → Etudiant
                      cours_id    → Cours
    """

    STATUTS_VALIDES = {"actif", "abandonne", "valide", "echec"}

    def __init__(
        self,
        id: str,
        etudiant_id: str,
        cours_id: str,
        date_inscription: str,
        statut: str = "actif",
        notes: Optional[dict] = None
    ):
        self.id = id
        self.etudiant_id = etudiant_id
        self.cours_id = cours_id
        self.date_inscription = date_inscription
        self.statut = statut
        # Désérialisation du sous-objet Notes
        self.notes = Notes.from_dict(notes) if notes else Notes()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "etudiant_id": self.etudiant_id,
            "cours_id": self.cours_id,
            "date_inscription": self.date_inscription,
            "statut": self.statut,
            "notes": self.notes.to_dict()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Inscription":
        return cls(**data)

    def __repr__(self) -> str:
        return (f"Inscription({self.id} | "
                f"Etu:{self.etudiant_id} → Cours:{self.cours_id} | "
                f"{self.statut})")


# ─────────────────────────────────────────
#  Classe Departement
# ─────────────────────────────────────────
class Departement:
    """
    Représente un département universitaire (ex: Informatique).
    """

    def __init__(self, id: str, nom: str, chef_id: Optional[str] = None):
        self.id = id
        self.nom = nom
        self.chef_id = chef_id

    def to_dict(self) -> dict:
        return {"id": self.id, "nom": self.nom, "chef_id": self.chef_id}

    @classmethod
    def from_dict(cls, data: dict) -> "Departement":
        return cls(**data)

    def __repr__(self) -> str:
        return f"Departement({self.id} | {self.nom})"


# ─────────────────────────────────────────
#  Classe Salle
# ─────────────────────────────────────────
class Salle:
    """
    Représente une salle de cours ou un amphithéâtre.
    """

    def __init__(self, id: str, code: str, capacite: int, type: str = "Salle"):
        self.id = id
        self.code = code
        self.capacite = capacite
        self.type = type  # Salle, Amphi, Labo

    def to_dict(self) -> dict:
        return {"id": self.id, "code": self.code, "capacite": self.capacite, "type": self.type}

    @classmethod
    def from_dict(cls, data: dict) -> "Salle":
        return cls(**data)

    def __repr__(self) -> str:
        return f"Salle({self.id} | {self.code} [Cap: {self.capacite}])"
