"""
=============================================================
 Système de Gestion Universitaire — Interface Interactive
 Université de Nouakchott - M1 Intelligence Artificielle
=============================================================
 Lancement : python app.py
=============================================================
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from services import GestionEtudiants, GestionEnseignants, GestionCours, GestionInscriptions
import database as db


# ══════════════════════════════════════════════════════════
#  UTILITAIRES D'AFFICHAGE
# ══════════════════════════════════════════════════════════

def cls():
    os.system("cls" if os.name == "nt" else "clear")

def ligne(car="═", n=62):
    print(car * n)

def titre(texte):
    print()
    ligne()
    print(f"  {texte}")
    ligne()

def sous_titre(texte):
    print(f"\n  ── {texte} ──")

def succes(msg):  print(f"\n  [OK] {msg}")
def erreur(msg):  print(f"\n  [ERR] {msg}")
def info(msg):    print(f"\n  [INFO] {msg}")
def avertissement(msg): print(f"\n  [WARN] {msg}")

def pause():
    input("\n  [Appuyez sur Entrée pour continuer...]")

def confirmer(question: str) -> bool:
    rep = input(f"\n  {question} (o/n) : ").strip().lower()
    return rep in ("o", "oui", "y", "yes")

def saisir(label: str, obligatoire=True) -> str:
    while True:
        valeur = input(f"  {label} : ").strip()
        if valeur:
            return valeur
        if not obligatoire:
            return ""
        erreur("Ce champ est obligatoire.")

def saisir_note(label: str) -> float | None:
    while True:
        val = input(f"  {label} (0-20, Entrée pour ignorer) : ").strip()
        if val == "":
            return None
        try:
            n = float(val)
            if 0 <= n <= 20:
                return n
            erreur("La note doit être entre 0 et 20.")
        except ValueError:
            erreur("Veuillez entrer un nombre valide.")

def menu(options: list[str]) -> str:
    """Affiche un menu numéroté et retourne le choix valide."""
    for i, opt in enumerate(options, 1):
        print(f"    {i}. {opt}")
    print()
    while True:
        choix = input("  Votre choix : ").strip()
        if choix.isdigit() and 1 <= int(choix) <= len(options):
            return choix
        erreur(f"Choix invalide. Entrez un numéro entre 1 et {len(options)}.")


# ══════════════════════════════════════════════════════════
#  AFFICHAGE DES ENTITÉS
# ══════════════════════════════════════════════════════════

def afficher_etudiants():
    etudiants = GestionEtudiants.lister_tous()
    if not etudiants:
        info("Aucun étudiant enregistré.")
        return
    print(f"\n  {'ID':<10} {'Nom complet':<25} {'Niveau':<8} {'Email':<35} {'Actif'}")
    print("  " + "─" * 90)
    for e in etudiants:
        nom = f"{e.prenom} {e.nom}"
        statut = "✔" if e.actif else "✗"
        print(f"  {e.id:<10} {nom:<25} {e.niveau:<8} {e.email:<35} {statut}")

def afficher_enseignants():
    enseignants = GestionEnseignants.lister_tous()
    if not enseignants:
        info("Aucun enseignant enregistré.")
        return
    print(f"\n  {'ID':<10} {'Nom complet':<25} {'Grade':<25} {'Spécialité'}")
    print("  " + "─" * 85)
    for e in enseignants:
        nom = f"{e.prenom} {e.nom}"
        print(f"  {e.id:<10} {nom:<25} {e.grade:<25} {e.specialite}")

def afficher_cours():
    cours_list = GestionCours.lister_tous()
    if not cours_list:
        info("Aucun cours enregistré.")
        return
    print(f"\n  {'ID':<10} {'Code':<14} {'Intitulé':<28} {'Crédits':<9} {'Enseignant':<12} {'Places'}")
    print("  " + "─" * 90)
    for c in cours_list:
        places = GestionCours.places_disponibles(c.id)
        print(f"  {c.id:<10} {c.code:<14} {c.intitule:<28} {c.credits:<9} {c.enseignant_id:<12} {places}/{c.capacite_max}")

def afficher_inscriptions_etudiant(etudiant_id: str):
    inscriptions = db.rechercher("inscriptions", etudiant_id=etudiant_id)
    if not inscriptions:
        info("Aucune inscription pour cet étudiant.")
        return
    print(f"\n  {'ID Insc.':<12} {'Cours':<30} {'CC':>5} {'Exam':>6} {'Finale':>8} {'Statut'}")
    print("  " + "─" * 75)
    for insc_data in inscriptions:
        cours_data = db.lire_par_id("cours", insc_data["cours_id"])
        intitule = cours_data["intitule"] if cours_data else insc_data["cours_id"]
        n = insc_data["notes"]
        cc     = f"{n['controle_continu']:.1f}" if n["controle_continu"] is not None else "—"
        exam   = f"{n['examen_final']:.1f}"     if n["examen_final"]     is not None else "—"
        finale = f"{n['note_finale']:.2f}"      if n["note_finale"]      is not None else "—"
        print(f"  {insc_data['id']:<12} {intitule:<30} {cc:>5} {exam:>6} {finale:>8} {insc_data['statut']}")


# ══════════════════════════════════════════════════════════
#  MENUS ÉTUDIANTS
# ══════════════════════════════════════════════════════════

def menu_etudiants():
    while True:
        titre("👩‍🎓  GESTION DES ÉTUDIANTS")
        choix = menu([
            "Lister tous les étudiants",
            "Ajouter un étudiant",
            "Modifier un étudiant",
            "Supprimer un étudiant",
            "Voir le relevé de notes d'un étudiant",
            "Retour au menu principal",
        ])

        if choix == "1":
            sous_titre("Liste des étudiants")
            afficher_etudiants()
            pause()

        elif choix == "2":
            sous_titre("Ajouter un étudiant")
            try:
                nom      = saisir("Nom de famille")
                prenom   = saisir("Prénom")
                email    = saisir("Email")
                dob      = saisir("Date de naissance (AAAA-MM-JJ)")
                dep      = saisir("ID Département (ex: DEP-INFO)")
                niveau   = saisir("Niveau (ex: M1, L3)")
                GestionEtudiants.ajouter(nom, prenom, email, dob, dep, niveau)
                succes("Étudiant ajouté avec succès !")
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "3":
            sous_titre("Modifier un étudiant")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant à modifier")
            etu = GestionEtudiants.obtenir(id_etu)
            if not etu:
                erreur(f"Étudiant '{id_etu}' introuvable.")
            else:
                print(f"\n  Étudiant actuel : {etu.prenom} {etu.nom} | {etu.email}")
                print("  (Laissez vide pour conserver la valeur actuelle)")
                champs = {}
                email = input(f"  Nouvel email [{etu.email}] : ").strip()
                if email: champs["email"] = email
                niveau = input(f"  Nouveau niveau [{etu.niveau}] : ").strip()
                if niveau: champs["niveau"] = niveau
                if champs:
                    GestionEtudiants.mettre_a_jour(id_etu, **champs)
                    succes("Étudiant mis à jour !")
                else:
                    info("Aucune modification effectuée.")
            pause()

        elif choix == "4":
            sous_titre("Supprimer un étudiant")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant à supprimer")
            etu = GestionEtudiants.obtenir(id_etu)
            if not etu:
                erreur(f"Étudiant '{id_etu}' introuvable.")
            elif confirmer(f"Supprimer {etu.prenom} {etu.nom} ?"):
                GestionEtudiants.supprimer(id_etu)
            pause()

        elif choix == "5":
            sous_titre("Relevé de notes")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant")
            etu = GestionEtudiants.obtenir(id_etu)
            if not etu:
                erreur(f"Étudiant '{id_etu}' introuvable.")
            else:
                try:
                    GestionInscriptions.releve_de_notes(id_etu)
                except Exception as e:
                    erreur(str(e))
            pause()

        elif choix == "6":
            break


# ══════════════════════════════════════════════════════════
#  MENUS ENSEIGNANTS
# ══════════════════════════════════════════════════════════

def menu_enseignants():
    while True:
        titre("👨‍🏫  GESTION DES ENSEIGNANTS")
        choix = menu([
            "Lister tous les enseignants",
            "Ajouter un enseignant",
            "Modifier un enseignant",
            "Supprimer un enseignant",
            "Retour au menu principal",
        ])

        if choix == "1":
            sous_titre("Liste des enseignants")
            afficher_enseignants()
            pause()

        elif choix == "2":
            sous_titre("Ajouter un enseignant")
            try:
                nom     = saisir("Nom de famille")
                prenom  = saisir("Prénom")
                email   = saisir("Email")
                spec    = saisir("Spécialité")
                grade   = saisir("Grade (Professeur / Maître de Conférences / Maître Assistant)")
                dep     = saisir("ID Département (ex: DEP-INFO)")
                date_r  = saisir("Date de recrutement (AAAA-MM-JJ)")
                GestionEnseignants.ajouter(nom, prenom, email, spec, grade, dep, date_r)
                succes("Enseignant ajouté avec succès !")
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "3":
            sous_titre("Modifier un enseignant")
            afficher_enseignants()
            id_ens = saisir("\n  ID de l'enseignant à modifier")
            ens = GestionEnseignants.obtenir(id_ens)
            if not ens:
                erreur(f"Enseignant '{id_ens}' introuvable.")
            else:
                champs = {}
                email = input(f"  Nouvel email [{ens.email}] : ").strip()
                if email: champs["email"] = email
                grade = input(f"  Nouveau grade [{ens.grade}] : ").strip()
                if grade: champs["grade"] = grade
                if champs:
                    GestionEnseignants.mettre_a_jour(id_ens, **champs)
                    succes("Enseignant mis à jour !")
                else:
                    info("Aucune modification effectuée.")
            pause()

        elif choix == "4":
            sous_titre("Supprimer un enseignant")
            afficher_enseignants()
            id_ens = saisir("\n  ID de l'enseignant à supprimer")
            ens = GestionEnseignants.obtenir(id_ens)
            if not ens:
                erreur(f"Enseignant '{id_ens}' introuvable.")
            elif confirmer(f"Supprimer {ens.prenom} {ens.nom} ?"):
                GestionEnseignants.supprimer(id_ens)
            pause()

        elif choix == "5":
            break


# ══════════════════════════════════════════════════════════
#  MENUS COURS
# ══════════════════════════════════════════════════════════

def menu_cours():
    while True:
        titre("📚  GESTION DES COURS")
        choix = menu([
            "Lister tous les cours",
            "Ajouter un cours",
            "Modifier un cours",
            "Supprimer un cours",
            "Voir les statistiques d'un cours",
            "Retour au menu principal",
        ])

        if choix == "1":
            sous_titre("Liste des cours")
            afficher_cours()
            pause()

        elif choix == "2":
            sous_titre("Ajouter un cours")
            try:
                afficher_enseignants()
                code    = saisir("\n  Code du cours (ex: M1-IA-PY)")
                intit   = saisir("Intitulé du cours")
                credits = int(saisir("Nombre de crédits ECTS"))
                h_cm    = int(saisir("Heures de cours magistraux (CM)"))
                h_td    = int(saisir("Heures de travaux dirigés (TD)"))
                sem     = saisir("Semestre (S1 ou S2)")
                annee   = saisir("Année universitaire (ex: 2025-2026)")
                ens_id  = saisir("ID de l'enseignant responsable")
                dep     = saisir("ID Département (ex: DEP-INFO)")
                cap     = int(saisir("Capacité maximale d'étudiants"))
                desc    = input("  Description (facultatif) : ").strip()
                GestionCours.ajouter(code, intit, credits, h_cm, h_td,
                                     sem, annee, ens_id, dep, cap, desc)
                succes("Cours ajouté avec succès !")
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "3":
            sous_titre("Modifier un cours")
            afficher_cours()
            id_crs = saisir("\n  ID du cours à modifier")
            crs = GestionCours.obtenir(id_crs)
            if not crs:
                erreur(f"Cours '{id_crs}' introuvable.")
            else:
                champs = {}
                intit = input(f"  Nouvel intitulé [{crs.intitule}] : ").strip()
                if intit: champs["intitule"] = intit
                cap = input(f"  Nouvelle capacité [{crs.capacite_max}] : ").strip()
                if cap and cap.isdigit(): champs["capacite_max"] = int(cap)
                if champs:
                    GestionCours.mettre_a_jour(id_crs, **champs)
                    succes("Cours mis à jour !")
                else:
                    info("Aucune modification effectuée.")
            pause()

        elif choix == "4":
            sous_titre("Supprimer un cours")
            afficher_cours()
            id_crs = saisir("\n  ID du cours à supprimer")
            crs = GestionCours.obtenir(id_crs)
            if not crs:
                erreur(f"Cours '{id_crs}' introuvable.")
            elif confirmer(f"Supprimer le cours '{crs.intitule}' ?"):
                GestionCours.supprimer(id_crs)
            pause()

        elif choix == "5":
            sous_titre("Statistiques d'un cours")
            afficher_cours()
            id_crs = saisir("\n  ID du cours")
            try:
                stats = GestionInscriptions.statistiques_cours(id_crs)
                if "message" in stats:
                    info(stats["message"])
                else:
                    print(f"\n  📊 {stats['intitule']} ({stats['cours_id']})")
                    print(f"     Inscrits          : {stats['nb_inscrits']}")
                    print(f"     Notes saisies     : {stats['nb_notes_saisies']}")
                    print(f"     Note minimale     : {stats['note_min']}/20")
                    print(f"     Note maximale     : {stats['note_max']}/20")
                    print(f"     Moyenne de classe : {stats['moyenne_classe']}/20")
                    print(f"     Taux de réussite  : {stats['taux_reussite']}")
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "6":
            break


# ══════════════════════════════════════════════════════════
#  MENUS INSCRIPTIONS & NOTES
# ══════════════════════════════════════════════════════════

def menu_inscriptions():
    while True:
        titre("📝  INSCRIPTIONS & NOTES")
        choix = menu([
            "Inscrire un étudiant à un cours",
            "Saisir / modifier les notes d'une inscription",
            "Voir les inscriptions d'un étudiant",
            "Voir le relevé de notes complet",
            "Calculer la moyenne d'un étudiant",
            "Retour au menu principal",
        ])

        if choix == "1":
            sous_titre("Inscrire un étudiant à un cours")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant")
            afficher_cours()
            id_crs = saisir("\n  ID du cours")
            try:
                GestionInscriptions.inscrire(id_etu, id_crs)
                succes("Inscription effectuée avec succès !")
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "2":
            sous_titre("Saisir les notes")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant")
            etu = GestionEtudiants.obtenir(id_etu)
            if not etu:
                erreur(f"Étudiant '{id_etu}' introuvable.")
                pause(); continue

            afficher_inscriptions_etudiant(id_etu)
            id_ins = saisir("\n  ID de l'inscription (INS-XXX)")
            insc_data = db.lire_par_id("inscriptions", id_ins)
            if not insc_data or insc_data["etudiant_id"] != id_etu:
                erreur("Inscription introuvable pour cet étudiant.")
                pause(); continue

            print(f"\n  Inscription : {id_ins} → {insc_data['cours_id']}")
            cc    = saisir_note("Note Contrôle Continu (CC)")
            exam  = saisir_note("Note Examen Final")
            if cc is None and exam is None:
                info("Aucune note saisie.")
            else:
                try:
                    GestionInscriptions.attribuer_notes(id_ins, cc=cc, examen=exam)
                    succes("Notes enregistrées et note finale calculée !")
                except Exception as e:
                    erreur(str(e))
            pause()

        elif choix == "3":
            sous_titre("Inscriptions d'un étudiant")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant")
            if not GestionEtudiants.obtenir(id_etu):
                erreur(f"Étudiant '{id_etu}' introuvable.")
            else:
                afficher_inscriptions_etudiant(id_etu)
            pause()

        elif choix == "4":
            sous_titre("Relevé de notes complet")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant")
            try:
                GestionInscriptions.releve_de_notes(id_etu)
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "5":
            sous_titre("Moyenne générale d'un étudiant")
            afficher_etudiants()
            id_etu = saisir("\n  ID de l'étudiant")
            try:
                rapport = GestionInscriptions.calculer_moyenne_etudiant(id_etu)
                moy = rapport["moyenne_generale"]
                print(f"\n  Étudiant         : {rapport['nom_prenom']}")
                if moy is not None:
                    print(f"  Moyenne générale : {moy:.2f}/20")
                    mention = ("Très Bien" if moy >= 16 else
                               "Bien"      if moy >= 14 else
                               "Assez Bien"if moy >= 12 else
                               "Passable"  if moy >= 10 else "Insuffisant")
                    print(f"  Mention          : {mention}")
                else:
                    print("  Moyenne générale : — (notes manquantes)")
                print(f"  Crédits validés  : {rapport['credits_valides']} / {rapport['credits_totaux']}")
            except Exception as e:
                erreur(str(e))
            pause()

        elif choix == "6":
            break


# ══════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ══════════════════════════════════════════════════════════

def accueil():
    cls()
    print()
    ligne("═")
    print("  [SGU] SYSTEME DE GESTION UNIVERSITAIRE")
    print("      Universite de Nouakchott - M1 Intelligence Artificielle")
    print("      Projet Traitement des Donnees - 2025-2026")
    ligne("═")

def menu_principal():
    while True:
        accueil()
        choix = menu([
            "👩‍🎓  Gestion des Étudiants",
            "👨‍🏫  Gestion des Enseignants",
            "📚   Gestion des Cours",
            "📝   Inscriptions & Notes",
            "📊   Statistiques globales",
            "❌   Quitter",
        ])

        if choix == "1":
            menu_etudiants()
        elif choix == "2":
            menu_enseignants()
        elif choix == "3":
            menu_cours()
        elif choix == "4":
            menu_inscriptions()
        elif choix == "5":
            stats_globales()
        elif choix == "6":
            print("\n  Au revoir ! 👋\n")
            sys.exit(0)


# ══════════════════════════════════════════════════════════
#  STATISTIQUES GLOBALES
# ══════════════════════════════════════════════════════════

def stats_globales():
    titre("📊  STATISTIQUES GLOBALES")

    etudiants    = GestionEtudiants.lister_tous()
    enseignants  = GestionEnseignants.lister_tous()
    cours_list   = GestionCours.lister_tous()
    inscriptions = db.lire_tous("inscriptions")

    print(f"\n  Total étudiants    : {len(etudiants)}")
    print(f"  Total enseignants  : {len(enseignants)}")
    print(f"  Total cours        : {len(cours_list)}")
    print(f"  Total inscriptions : {len(inscriptions)}")

    # Taux de réussite global
    notes_finales = [
        i["notes"]["note_finale"]
        for i in inscriptions
        if i["notes"]["note_finale"] is not None
    ]
    if notes_finales:
        reussies = sum(1 for n in notes_finales if n >= 10)
        print(f"\n  Notes saisies      : {len(notes_finales)}")
        print(f"  Taux de réussite   : {round(reussies/len(notes_finales)*100, 1)}%")
        print(f"  Moyenne globale    : {round(sum(notes_finales)/len(notes_finales), 2)}/20")

    # Classement des étudiants
    sous_titre("Classement des étudiants par moyenne")
    classement = []
    for etu in etudiants:
        try:
            rapport = GestionInscriptions.calculer_moyenne_etudiant(etu.id)
            if rapport["moyenne_generale"] is not None:
                classement.append((rapport["nom_prenom"], rapport["moyenne_generale"],
                                   rapport["credits_valides"], rapport["credits_totaux"]))
        except Exception:
            pass

    classement.sort(key=lambda x: x[1], reverse=True)
    if classement:
        print(f"\n  {'Rang':<6} {'Nom complet':<25} {'Moyenne':>8} {'Crédits validés':>17}")
        print("  " + "─" * 60)
        for rang, (nom, moy, cv, ct) in enumerate(classement, 1):
            medal = "🥇" if rang == 1 else "🥈" if rang == 2 else "🥉" if rang == 3 else f"  {rang}."
            print(f"  {medal:<6} {nom:<25} {moy:>7.2f}/20 {cv:>8}/{ct}")
    else:
        info("Aucune moyenne disponible.")

    pause()


# ══════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════

if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\n  Programme interrompu. Au revoir !\n")
        sys.exit(0)
