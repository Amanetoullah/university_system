"""
=============================================================
 Système de Gestion Universitaire - Services métier
 Université de Nouakchott - M1 Intelligence Artificielle
=============================================================
 Ce module implémente la logique métier du système :
   - GestionEtudiants   : CRUD étudiants
   - GestionEnseignants : CRUD enseignants
   - GestionCours       : CRUD cours
   - GestionInscriptions: inscriptions + notes + moyennes
=============================================================
"""

from datetime import date
from models import Etudiant, Enseignant, Cours, Inscription, Notes, Departement, Salle
import database as db


# ══════════════════════════════════════════════════════════
#  SERVICE : Gestion des Départements
# ══════════════════════════════════════════════════════════

class GestionDepartements:
    @staticmethod
    def ajouter(nom, chef_id=None) -> Departement:
        nouvel_id = db.generer_id("departements")
        dept = Departement(id=nouvel_id, nom=nom, chef_id=chef_id)
        db.inserer("departements", dept)
        return dept

    @staticmethod
    def obtenir(id: str) -> Departement | None:
        data = db.lire_par_id("departements", id)
        return Departement.from_dict(data) if data else None

    @staticmethod
    def lister_tous() -> list[Departement]:
        return [Departement.from_dict(d) for d in db.lire_tous("departements")]


# ══════════════════════════════════════════════════════════
#  SERVICE : Gestion des Salles
# ══════════════════════════════════════════════════════════

class GestionSalles:
    @staticmethod
    def ajouter(code, capacite, type="Salle") -> Salle:
        nouvel_id = db.generer_id("salles")
        salle = Salle(id=nouvel_id, code=code, capacite=capacite, type=type)
        db.inserer("salles", salle)
        return salle

    @staticmethod
    def obtenir(id: str) -> Salle | None:
        data = db.lire_par_id("salles", id)
        return Salle.from_dict(data) if data else None

    @staticmethod
    def lister_tous() -> list[Salle]:
        return [Salle.from_dict(d) for d in db.lire_tous("salles")]


# ══════════════════════════════════════════════════════════
#  SERVICE : Gestion des Étudiants
# ══════════════════════════════════════════════════════════

class GestionEtudiants:
    """Opérations CRUD sur les étudiants."""

    @staticmethod
    def ajouter(nom, prenom, email, date_naissance,
                departement_id, niveau, filiere="Générale") -> Etudiant:
        """Crée et persiste un nouvel étudiant."""
        nouvel_id = db.generer_id("etudiants")
        etudiant = Etudiant(
            id=nouvel_id,
            nom=nom,
            prenom=prenom,
            email=email,
            date_naissance=date_naissance,
            departement_id=departement_id,
            niveau=niveau,
            filiere=filiere,
            date_inscription=str(date.today()),
            actif=True
        )
        db.inserer("etudiants", etudiant)
        print(f"[OK] Etudiant ajoute : {etudiant}")
        return etudiant

    @staticmethod
    def obtenir(id: str) -> Etudiant | None:
        """Retourne un étudiant par son ID."""
        data = db.lire_par_id("etudiants", id)
        return Etudiant.from_dict(data) if data else None

    @staticmethod
    def lister_tous() -> list[Etudiant]:
        """Retourne la liste de tous les étudiants."""
        return [Etudiant.from_dict(d) for d in db.lire_tous("etudiants")]

    @staticmethod
    def mettre_a_jour(id: str, **champs) -> Etudiant | None:
        """Met à jour les champs d'un étudiant."""
        data = db.mettre_a_jour("etudiants", id, champs)
        if data:
            print(f"[OK] Etudiant {id} mis a jour.")
            return Etudiant.from_dict(data)
        print(f"[WARN] Etudiant {id} introuvable.")
        return None

    @staticmethod
    def supprimer(id: str) -> bool:
        """Supprime un étudiant (avec vérification des dépendances)."""
        inscriptions = db.rechercher("inscriptions", etudiant_id=id)
        if inscriptions:
            print(f"[ERR] Impossible de supprimer {id} : "
                  f"{len(inscriptions)} inscription(s) existante(s).")
            return False
        succes = db.supprimer("etudiants", id)
        if succes:
            print(f"[DEL] Etudiant {id} supprime.")
        return succes


# ══════════════════════════════════════════════════════════
#  SERVICE : Gestion des Enseignants
# ══════════════════════════════════════════════════════════

class GestionEnseignants:
    """Opérations CRUD sur les enseignants."""

    @staticmethod
    def ajouter(nom, prenom, email, specialite,
                grade, departement_id, date_recrutement) -> Enseignant:
        nouvel_id = db.generer_id("enseignants")
        enseignant = Enseignant(
            id=nouvel_id,
            nom=nom, prenom=prenom, email=email,
            specialite=specialite, grade=grade,
            departement_id=departement_id,
            date_recrutement=date_recrutement,
            actif=True
        )
        db.inserer("enseignants", enseignant)
        print(f"[OK] Enseignant ajoute : {enseignant}")
        return enseignant

    @staticmethod
    def obtenir(id: str) -> Enseignant | None:
        data = db.lire_par_id("enseignants", id)
        return Enseignant.from_dict(data) if data else None

    @staticmethod
    def lister_tous() -> list[Enseignant]:
        return [Enseignant.from_dict(d) for d in db.lire_tous("enseignants")]

    @staticmethod
    def mettre_a_jour(id: str, **champs) -> Enseignant | None:
        data = db.mettre_a_jour("enseignants", id, champs)
        return Enseignant.from_dict(data) if data else None

    @staticmethod
    def supprimer(id: str) -> bool:
        cours_assignes = db.rechercher("cours", enseignant_id=id)
        if cours_assignes:
            print(f"[ERR] Impossible : {len(cours_assignes)} cours assigne(s) a {id}.")
            return False
        return db.supprimer("enseignants", id)


# ══════════════════════════════════════════════════════════
#  SERVICE : Gestion des Cours
# ══════════════════════════════════════════════════════════

class GestionCours:
    """Opérations CRUD sur les cours."""

    @staticmethod
    def ajouter(code, intitule, credits, heures_cm, heures_td,
                semestre, annee_universitaire, enseignant_id,
                departement_id, capacite_max, description="", niveau="L1", salle="Non assignée", filiere="Générale") -> Cours:
        """Crée un nouveau cours après validation de l'enseignant."""
        # Validation référentielle : l'enseignant doit exister
        if not db.lire_par_id("enseignants", enseignant_id):
            raise ValueError(f"Enseignant '{enseignant_id}' introuvable.")

        # Validation du département
        if not db.lire_par_id("departements", departement_id):
            # Pour la flexibilité initiale, on pourrait le créer ou simplement avertir
            # Mais pour la rigueur demandée :
            raise ValueError(f"Département '{departement_id}' introuvable.")

        # Validation de la salle (si un ID de salle est fourni)
        if salle and "-" in salle: # On suppose que les IDs de salle contiennent un tiret (SAL-XXX)
             if not db.lire_par_id("salles", salle):
                 raise ValueError(f"Salle '{salle}' introuvable.")

        nouvel_id = db.generer_id("cours")
        cours = Cours(
            id=nouvel_id, code=code, intitule=intitule,
            credits=credits, heures_cm=heures_cm, heures_td=heures_td,
            semestre=semestre, annee_universitaire=annee_universitaire,
            enseignant_id=enseignant_id, departement_id=departement_id,
            capacite_max=capacite_max, description=description, niveau=niveau, salle=salle, filiere=filiere
        )
        db.inserer("cours", cours)
        print(f"[OK] Cours ajoute : {cours}")
        return cours

    @staticmethod
    def obtenir(id: str) -> Cours | None:
        data = db.lire_par_id("cours", id)
        return Cours.from_dict(data) if data else None

    @staticmethod
    def lister_tous() -> list[Cours]:
        return [Cours.from_dict(d) for d in db.lire_tous("cours")]

    @staticmethod
    def mettre_a_jour(id: str, **champs) -> Cours | None:
        data = db.mettre_a_jour("cours", id, champs)
        return Cours.from_dict(data) if data else None

    @staticmethod
    def supprimer(id: str) -> bool:
        inscrits = db.rechercher("inscriptions", cours_id=id)
        if inscrits:
            print(f"[ERR] Impossible : {len(inscrits)} etudiant(s) inscrit(s) a {id}.")
            return False
        return db.supprimer("cours", id)

    @staticmethod
    def places_disponibles(cours_id: str) -> int:
        """Retourne le nombre de places encore disponibles dans un cours."""
        cours_data = db.lire_par_id("cours", cours_id)
        if not cours_data:
            return 0
        inscrits = db.rechercher("inscriptions", cours_id=cours_id, statut="actif")
        return cours_data["capacite_max"] - len(inscrits)


# ══════════════════════════════════════════════════════════
#  SERVICE : Gestion des Inscriptions et Notes
# ══════════════════════════════════════════════════════════

class GestionInscriptions:
    """Gère l'inscription des étudiants aux cours et leurs notes."""

    @staticmethod
    def inscrire_a_tous_les_cours(etudiant_id: str) -> int:
        """
        Inscrit automatiquement un étudiant à tous les cours correspondant
        à son niveau et à son département/filière.
        """
        etudiant = GestionEtudiants.obtenir(etudiant_id)
        if not etudiant:
            raise ValueError(f"Étudiant '{etudiant_id}' introuvable.")

        # Recherche des cours du même niveau et département
        # On inclut les cours de sa filière ET les cours "Générale"
        tous_cours = db.rechercher("cours", niveau=etudiant.niveau, departement_id=etudiant.departement_id)
        cours_disponibles = [c for c in tous_cours if c.get("filiere") in (etudiant.filiere, "Générale")]
        
        nb_inscriptions = 0
        for c in cours_disponibles:
            try:
                GestionInscriptions.inscrire(etudiant_id, c["id"])
                nb_inscriptions += 1
            except ValueError:
                # Déjà inscrit ou cours complet, on ignore
                continue
        
        return nb_inscriptions

    @staticmethod
    def inscrire(etudiant_id: str, cours_id: str) -> Inscription:
        """
        Inscrit un étudiant à un cours.
        Vérifie :
          1. L'existence de l'étudiant
          2. L'existence du cours
          3. L'absence de doublon d'inscription
          4. La capacité maximale du cours
        """
        # ── Validation de l'étudiant ──
        if not db.lire_par_id("etudiants", etudiant_id):
            raise ValueError(f"Étudiant '{etudiant_id}' introuvable.")

        # ── Validation du cours ──
        if not db.lire_par_id("cours", cours_id):
            raise ValueError(f"Cours '{cours_id}' introuvable.")

        # ── Vérification doublon ──
        doublons = db.rechercher("inscriptions",
                                 etudiant_id=etudiant_id, cours_id=cours_id)
        if doublons:
            raise ValueError(
                f"L'étudiant '{etudiant_id}' est déjà inscrit au cours '{cours_id}'."
            )

        # ── Vérification capacité ──
        places = GestionCours.places_disponibles(cours_id)
        if places <= 0:
            raise ValueError(f"Le cours '{cours_id}' est complet.")

        # ── Création de l'inscription ──
        nouvel_id = db.generer_id("inscriptions")
        inscription = Inscription(
            id=nouvel_id,
            etudiant_id=etudiant_id,
            cours_id=cours_id,
            date_inscription=str(date.today()),
            statut="actif",
            notes={"controle_continu": None, "examen_final": None, "tp": None, "note_finale": None}
        )
        db.inserer("inscriptions", inscription)
        print(f"[OK] Inscription creee : {inscription}")
        return inscription

    @staticmethod
    def attribuer_notes(inscription_id: str,
                        cc: float = None,
                        examen: float = None,
                        tp: float = None,
                        rattrapage: float = None) -> Inscription | None:
        """
        Attribue les notes CC, Examen, TP et/ou Rattrapage à une inscription
        et calcule automatiquement la note finale.
        """
        data = db.lire_par_id("inscriptions", inscription_id)
        if not data:
            print(f"[WARN] Inscription '{inscription_id}' introuvable.")
            return None

        notes = Notes.from_dict(data["notes"])

        # Mise à jour sélective des notes
        if cc is not None:
            if not (0 <= cc <= 20):
                raise ValueError("La note CC doit être entre 0 et 20.")
            notes.controle_continu = cc
        if examen is not None:
            if not (0 <= examen <= 20):
                raise ValueError("La note d'examen doit être entre 0 et 20.")
            notes.examen_final = examen
        if tp is not None:
            if not (0 <= tp <= 20):
                raise ValueError("La note TP doit être entre 0 et 20.")
            notes.tp = tp
        if rattrapage is not None:
            if not (0 <= rattrapage <= 20):
                raise ValueError("La note de rattrapage doit être entre 0 et 20.")
            notes.rattrapage = rattrapage

        # Calcul automatique de la note finale
        notes.calculer_note_finale()

        # Mise à jour du statut selon la validation
        nouveau_statut = data["statut"]
        if notes.note_finale is not None:
            nouveau_statut = "valide" if notes.est_valide() else "echec"

        # Persistance
        db.mettre_a_jour("inscriptions", inscription_id, {
            "notes": notes.to_dict(),
            "statut": nouveau_statut
        })

        print(f"[OK] Notes mises a jour pour {inscription_id} : {notes}")
        if notes.note_finale is not None:
            mention = "VALIDE [V]" if notes.est_valide() else "ECHEC [X]"
            print(f"   Resultat : {mention} (Note finale : {notes.note_finale}/20)")

        return Inscription.from_dict(db.lire_par_id("inscriptions", inscription_id))

    @staticmethod
    def calculer_moyenne_etudiant(etudiant_id: str) -> dict:
        """
        Calcule la moyenne générale d'un étudiant sur tous ses cours.
        Retourne un dictionnaire détaillé :
        {
          etudiant_id, nom_prenom,
          cours_suivis: [...],
          moyenne_generale,
          credits_valides,
          credits_totaux
        }
        """
        etudiant_data = db.lire_par_id("etudiants", etudiant_id)
        if not etudiant_data:
            raise ValueError(f"Étudiant '{etudiant_id}' introuvable.")

        etudiant = Etudiant.from_dict(etudiant_data)
        inscriptions = db.rechercher("inscriptions", etudiant_id=etudiant_id)

        cours_detail = []
        somme_ponderee = 0.0
        total_credits = 0
        credits_valides = 0

        for insc_data in inscriptions:
            insc = Inscription.from_dict(insc_data)
            cours_data = db.lire_par_id("cours", insc.cours_id)
            if not cours_data:
                continue

            cours = Cours.from_dict(cours_data)
            note_finale = insc.notes.note_finale

            # Calcul de la note si pas encore calculée
            if note_finale is None and insc.notes.controle_continu is not None:
                note_finale = insc.notes.calculer_note_finale()

            entry = {
                "cours_id": cours.id,
                "intitule": cours.intitule,
                "credits": cours.credits,
                "note_cc": insc.notes.controle_continu,
                "note_examen": insc.notes.examen_final,
                "note_tp": insc.notes.tp,
                "note_rattrapage": insc.notes.rattrapage,
                "note_finale": note_finale,
                "statut": insc.statut
            }
            cours_detail.append(entry)
            total_credits += cours.credits

            if note_finale is not None:
                somme_ponderee += note_finale * cours.credits
                if note_finale >= 10.0:
                    credits_valides += cours.credits

        # Moyenne pondérée par les crédits
        credits_notes = sum(
            e["credits"] for e in cours_detail if e["note_finale"] is not None
        )
        moyenne = round(somme_ponderee / credits_notes, 2) if credits_notes > 0 else None

        return {
            "etudiant_id": etudiant_id,
            "nom_prenom": f"{etudiant.prenom} {etudiant.nom}",
            "cours_suivis": cours_detail,
            "moyenne_generale": moyenne,
            "credits_valides": credits_valides,
            "credits_totaux": total_credits
        }

    @staticmethod
    def releve_de_notes(etudiant_id: str) -> None:
        """Affiche un relevé de notes formaté pour un étudiant."""
        rapport = GestionInscriptions.calculer_moyenne_etudiant(etudiant_id)

        print("\n" + "═" * 60)
        print(f"  RELEVÉ DE NOTES — {rapport['nom_prenom']}")
        print(f"  ID : {rapport['etudiant_id']}")
        print("═" * 60)
        print(f"  {'Cours':<30} {'Crédits':>8} {'Note/20':>8} {'Statut':>10}")
        print("─" * 60)

        for c in rapport["cours_suivis"]:
            note_str = f"{c['note_finale']:.2f}" if c["note_finale"] is not None else "—"
            print(f"  {c['intitule']:<30} {c['credits']:>8} {note_str:>8} {c['statut']:>10}")

        print("─" * 60)
        moy = rapport["moyenne_generale"]
        moy_str = f"{moy:.2f}/20" if moy is not None else "— (notes manquantes)"
        print(f"  Moyenne générale : {moy_str}")
        print(f"  Crédits validés  : {rapport['credits_valides']} / {rapport['credits_totaux']}")
        print("═" * 60 + "\n")

    @staticmethod
    def statistiques_cours(cours_id: str) -> dict:
        """
        Calcule les statistiques d'un cours :
        min, max, moyenne de classe, taux de réussite.
        """
        cours_data = db.lire_par_id("cours", cours_id)
        if not cours_data:
            raise ValueError(f"Cours '{cours_id}' introuvable.")

        inscriptions = db.rechercher("inscriptions", cours_id=cours_id)
        notes = []
        for insc_data in inscriptions:
            insc = Inscription.from_dict(insc_data)
            if insc.notes.note_finale is not None:
                notes.append(insc.notes.note_finale)

        if not notes:
            return {"cours_id": cours_id, "message": "Aucune note disponible."}

        nb_reussi = sum(1 for n in notes if n >= 10)
        return {
            "cours_id": cours_id,
            "intitule": cours_data["intitule"],
            "nb_inscrits": len(inscriptions),
            "nb_notes_saisies": len(notes),
            "note_min": min(notes),
            "note_max": max(notes),
            "moyenne_classe": round(sum(notes) / len(notes), 2),
            "taux_reussite": f"{round(nb_reussi / len(notes) * 100, 1)}%"
        }
