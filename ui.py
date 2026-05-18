"""
=============================================================
 Système de Gestion Universitaire — Interface Web (Flask)
 Université de Nouakchott - M1 Intelligence Artificielle
=============================================================
 Ce fichier expose une interface web moderne qui réutilise
 exactement la même architecture :
   - services.py  (GestionEtudiants, GestionEnseignants, etc.)
   - database.py  (accès JSON)
   - models.py    (Etudiant, Enseignant, Cours, Inscription)
 Lancement : python ui.py
=============================================================
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from services import GestionEtudiants, GestionEnseignants, GestionCours, GestionInscriptions, GestionDepartements, GestionSalles
import database as db

app = Flask(__name__)
app.secret_key = "univ-nkc-secret-2025"

DEPARTEMENTS_CONFIG = {
    "DEP-INFO": {"nom": "Informatique", "filieres": ["Génie Logiciel", "Intelligence Artificielle", "Réseaux"]},
    "DEP-MATH": {"nom": "Mathématiques", "filieres": ["Mathématiques Fondamentales", "Statistiques"]},
    "DEP-PHY": {"nom": "Physique", "filieres": ["Physique Quantique", "Électromagnétisme", "Energétique"]}
}

NIVEAUX_CONFIG = {
    "L1": ["S1", "S2"],
    "L2": ["S3", "S4"],
    "L3": ["S5", "S6"],
    "M1": ["S7", "S8"],
    "M2": ["S9", "S10"],
    "D": ["S11", "S12"]
}

@app.context_processor
def inject_config():
    return {"depts_config": DEPARTEMENTS_CONFIG, "niveaux_config": NIVEAUX_CONFIG}


# ══════════════════════════════════════════════════════════
#  TABLEAU DE BORD
# ══════════════════════════════════════════════════════════

@app.route("/")
def dashboard():
    etudiants    = GestionEtudiants.lister_tous()
    enseignants  = GestionEnseignants.lister_tous()
    cours_list   = GestionCours.lister_tous()
    inscriptions = db.lire_tous("inscriptions")

    notes_finales = [
        i["notes"]["note_finale"]
        for i in inscriptions
        if i["notes"]["note_finale"] is not None
    ]
    taux = None
    moyenne_globale = None
    if notes_finales:
        reussies = sum(1 for n in notes_finales if n >= 10)
        taux = round(reussies / len(notes_finales) * 100, 1)
        moyenne_globale = round(sum(notes_finales) / len(notes_finales), 2)

    # Classement top 3
    classement = []
    for etu in etudiants:
        try:
            rapport = GestionInscriptions.calculer_moyenne_etudiant(etu.id)
            if rapport["moyenne_generale"] is not None:
                classement.append({
                    "nom": rapport["nom_prenom"],
                    "moyenne": rapport["moyenne_generale"],
                    "credits_valides": rapport["credits_valides"],
                    "credits_totaux": rapport["credits_totaux"],
                })
        except Exception:
            pass
    classement.sort(key=lambda x: x["moyenne"], reverse=True)

    return render_template("dashboard.html",
        nb_etudiants=len(etudiants),
        nb_enseignants=len(enseignants),
        nb_cours=len(cours_list),
        nb_inscriptions=len(inscriptions),
        taux_reussite=taux,
        moyenne_globale=moyenne_globale,
        classement=classement[:5],
    )


# ══════════════════════════════════════════════════════════
#  ÉTUDIANTS
# ══════════════════════════════════════════════════════════

@app.route("/etudiants")
def liste_etudiants():
    tous = GestionEtudiants.lister_tous()
    matricule = request.args.get("matricule", "").strip().lower()
    filiere = request.args.get("filiere", "").strip().lower()
    niveau = request.args.get("niveau", "").strip()

    etudiants = []
    for e in tous:
        if matricule and matricule not in e.id.lower(): continue
        if filiere and filiere not in e.filiere.lower(): continue
        if niveau and niveau != e.niveau: continue
        etudiants.append(e)
        
    return render_template("etudiants.html", etudiants=etudiants)


@app.route("/etudiants/ajouter", methods=["GET", "POST"])
def ajouter_etudiant():
    if request.method == "POST":
        try:
            GestionEtudiants.ajouter(
                nom=request.form["nom"],
                prenom=request.form["prenom"],
                email=request.form["email"],
                date_naissance=request.form["date_naissance"],
                departement_id=request.form["departement_id"],
                niveau=request.form["niveau"],
                filiere=request.form.get("filiere", "Générale")
            )
            flash("Étudiant ajouté avec succès !", "success")
            return redirect(url_for("liste_etudiants"))
        except Exception as e:
            flash(str(e), "error")
    return render_template("etudiant_form.html", mode="ajouter", etudiant=None)


@app.route("/etudiants/<id>/modifier", methods=["GET", "POST"])
def modifier_etudiant(id):
    etu = GestionEtudiants.obtenir(id)
    if not etu:
        flash(f"Étudiant '{id}' introuvable.", "error")
        return redirect(url_for("liste_etudiants"))

    if request.method == "POST":
        champs = {}
        if request.form.get("email"):
            champs["email"] = request.form["email"]
        if request.form.get("niveau"):
            champs["niveau"] = request.form["niveau"]
        if request.form.get("filiere"):
            champs["filiere"] = request.form["filiere"]
        if champs:
            GestionEtudiants.mettre_a_jour(id, **champs)
            flash("Étudiant mis à jour !", "success")
        else:
            flash("Aucune modification effectuée.", "info")
        return redirect(url_for("liste_etudiants"))

    return render_template("etudiant_form.html", mode="modifier", etudiant=etu)


@app.route("/etudiants/<id>/supprimer", methods=["POST"])
def supprimer_etudiant(id):
    inscriptions = db.rechercher("inscriptions", etudiant_id=id)
    if inscriptions:
        flash(f"Impossible de supprimer : {len(inscriptions)} inscription(s) existante(s).", "error")
    else:
        db.supprimer("etudiants", id)
        flash("Étudiant supprimé.", "success")
    return redirect(url_for("liste_etudiants"))


@app.route("/etudiants/<id>/releve")
def releve_notes(id):
    etu = GestionEtudiants.obtenir(id)
    if not etu:
        flash(f"Étudiant '{id}' introuvable.", "error")
        return redirect(url_for("liste_etudiants"))
    try:
        rapport = GestionInscriptions.calculer_moyenne_etudiant(id)
        moy = rapport["moyenne_generale"]
        mention = None
        if moy is not None:
            mention = ("Très Bien" if moy >= 16 else
                       "Bien"      if moy >= 14 else
                       "Assez Bien"if moy >= 12 else
                       "Passable"  if moy >= 10 else "Insuffisant")
        from datetime import date as _date
        return render_template("releve.html", etu=etu, rapport=rapport, mention=mention, date_today=str(_date.today()))
    except Exception as e:
        flash(str(e), "error")
        return redirect(url_for("liste_etudiants"))


@app.route("/etudiants/<id>/attestation")
def attestation_inscription(id):
    etu = GestionEtudiants.obtenir(id)
    if not etu:
        flash(f"Étudiant '{id}' introuvable.", "error")
        return redirect(url_for("liste_etudiants"))
    try:
        rapport = GestionInscriptions.calculer_moyenne_etudiant(id)
        from datetime import date as _date
        return render_template("attestation.html", etu=etu, rapport=rapport, date_today=str(_date.today()))
    except Exception as e:
        flash(str(e), "error")
        return redirect(url_for("liste_etudiants"))


@app.route("/etudiants/<id>/inscription_automatique", methods=["POST"])
def inscription_automatique(id):
    try:
        nb = GestionInscriptions.inscrire_a_tous_les_cours(id)
        if nb > 0:
            flash(f"Succès : l'étudiant a été inscrit à {nb} cours correspondant à sa filière.", "success")
        else:
            flash("Aucun nouveau cours trouvé pour cette filière et ce niveau.", "info")
    except Exception as e:
        flash(str(e), "error")
    return redirect(url_for("liste_etudiants"))


# ══════════════════════════════════════════════════════════
#  ENSEIGNANTS
# ══════════════════════════════════════════════════════════

@app.route("/enseignants")
def liste_enseignants():
    enseignants = GestionEnseignants.lister_tous()
    return render_template("enseignants.html", enseignants=enseignants)


@app.route("/enseignants/ajouter", methods=["GET", "POST"])
def ajouter_enseignant():
    if request.method == "POST":
        try:
            GestionEnseignants.ajouter(
                nom=request.form["nom"],
                prenom=request.form["prenom"],
                email=request.form["email"],
                specialite=request.form["specialite"],
                grade=request.form["grade"],
                departement_id=request.form["departement_id"],
                date_recrutement=request.form["date_recrutement"]
            )
            flash("Enseignant ajouté avec succès !", "success")
            return redirect(url_for("liste_enseignants"))
        except Exception as e:
            flash(str(e), "error")
    return render_template("enseignant_form.html", mode="ajouter", enseignant=None)


@app.route("/enseignants/<id>/supprimer", methods=["POST"])
def supprimer_enseignant(id):
    succes = GestionEnseignants.supprimer(id)
    if succes:
        flash("Enseignant supprimé.", "success")
    else:
        flash("Impossible de supprimer : des cours sont assignés à cet enseignant.", "error")
    return redirect(url_for("liste_enseignants"))


# ══════════════════════════════════════════════════════════
#  COURS
# ══════════════════════════════════════════════════════════

@app.route("/cours")
def liste_cours():
    cours_list = GestionCours.lister_tous()
    cours_avec_places = []
    for c in cours_list:
        places = GestionCours.places_disponibles(c.id)
        ens = GestionEnseignants.obtenir(c.enseignant_id)
        cours_avec_places.append({
            "cours": c,
            "places": places,
            "enseignant_nom": f"{ens.prenom} {ens.nom}" if ens else c.enseignant_id
        })
    return render_template("cours.html", cours_list=cours_avec_places)


@app.route("/cours/ajouter", methods=["GET", "POST"])
def ajouter_cours():
    enseignants = GestionEnseignants.lister_tous()
    departements = GestionDepartements.lister_tous()
    salles = GestionSalles.lister_tous()
    
    if request.method == "POST":
        try:
            GestionCours.ajouter(
                code=request.form["code"],
                intitule=request.form["intitule"],
                credits=int(request.form["credits"]),
                heures_cm=int(request.form["heures_cm"]),
                heures_td=int(request.form["heures_td"]),
                semestre=request.form["semestre"],
                annee_universitaire=request.form["annee_universitaire"],
                enseignant_id=request.form["enseignant_id"],
                departement_id=request.form["departement_id"],
                capacite_max=int(request.form["capacite_max"]),
                description=request.form.get("description", ""),
                niveau=request.form.get("niveau", "L1"),
                salle=request.form.get("salle", "Non assignée"),
                filiere=request.form.get("filiere", "Générale")
            )
            flash("Cours ajouté avec succès !", "success")
            return redirect(url_for("liste_cours"))
        except Exception as e:
            flash(str(e), "error")
    return render_template("cours_form.html", mode="ajouter", cours=None, 
                           enseignants=enseignants, departements=departements, salles=salles)


@app.route("/cours/<id>/stats")
def stats_cours(id):
    cours = GestionCours.obtenir(id)
    if not cours:
        flash(f"Cours '{id}' introuvable.", "error")
        return redirect(url_for("liste_cours"))
    try:
        stats = GestionInscriptions.statistiques_cours(id)
        return render_template("stats_cours.html", cours=cours, stats=stats)
    except Exception as e:
        flash(str(e), "error")
        return redirect(url_for("liste_cours"))


@app.route("/cours/<id>/supprimer", methods=["POST"])
def supprimer_cours(id):
    succes = GestionCours.supprimer(id)
    if succes:
        flash("Cours supprimé.", "success")
    else:
        flash("Impossible de supprimer : des étudiants sont inscrits à ce cours.", "error")
    return redirect(url_for("liste_cours"))


# ══════════════════════════════════════════════════════════
#  INSCRIPTIONS & NOTES
# ══════════════════════════════════════════════════════════

@app.route("/inscriptions")
def liste_inscriptions():
    etudiants = GestionEtudiants.lister_tous()
    return render_template("inscriptions.html", etudiants=etudiants)


@app.route("/inscriptions/inscrire", methods=["GET", "POST"])
def inscrire():
    etudiants = GestionEtudiants.lister_tous()
    cours_list = GestionCours.lister_tous()
    
    # Pré-sélection éventuelle
    selected_etudiant_id = request.args.get("etudiant_id", "")

    if request.method == "POST":
        try:
            GestionInscriptions.inscrire(
                etudiant_id=request.form["etudiant_id"],
                cours_id=request.form["cours_id"]
            )
            flash("Inscription effectuée avec succès !", "success")
            return redirect(url_for("liste_inscriptions"))
        except Exception as e:
            flash(str(e), "error")
    
    from datetime import date as _date
    return render_template("inscription_form.html",
                           etudiants=etudiants, 
                           cours_list=cours_list,
                           selected_etudiant_id=selected_etudiant_id,
                           date_today=str(_date.today()))


@app.route("/inscriptions/<etudiant_id>/notes", methods=["GET", "POST"])
def saisir_notes(etudiant_id):
    etu = GestionEtudiants.obtenir(etudiant_id)
    if not etu:
        flash("Étudiant introuvable.", "error")
        return redirect(url_for("liste_inscriptions"))

    from models import Inscription as _Inscription
    inscriptions_data = db.rechercher("inscriptions", etudiant_id=etudiant_id)
    inscriptions_enrichies = []
    for insc_data in inscriptions_data:
        cours_data = db.lire_par_id("cours", insc_data["cours_id"])
        inscriptions_enrichies.append({
            "insc": _Inscription.from_dict(insc_data),
            "intitule": cours_data["intitule"] if cours_data else insc_data["cours_id"]
        })

    if request.method == "POST":
        ins_id = request.form.get("inscription_id")
        cc_str = request.form.get("cc", "").strip()
        exam_str = request.form.get("examen", "").strip()
        tp_str = request.form.get("tp", "").strip()
        rattrapage_str = request.form.get("rattrapage", "").strip()
        
        cc = float(cc_str) if cc_str else None
        examen = float(exam_str) if exam_str else None
        tp = float(tp_str) if tp_str else None
        rattrapage = float(rattrapage_str) if rattrapage_str else None
        
        if cc is not None or examen is not None or tp is not None or rattrapage is not None:
            try:
                GestionInscriptions.attribuer_notes(ins_id, cc=cc, examen=examen, tp=tp, rattrapage=rattrapage)
                flash("Notes enregistrées !", "success")
            except Exception as e:
                flash(str(e), "error")
        return redirect(url_for("saisir_notes", etudiant_id=etudiant_id))

    return render_template("notes_form.html",
                           etu=etu,
                           inscriptions=inscriptions_enrichies)


# ══════════════════════════════════════════════════════════
#  API JSON (pour appels AJAX)
# ══════════════════════════════════════════════════════════

@app.route("/api/stats")
def api_stats():
    etudiants    = GestionEtudiants.lister_tous()
    enseignants  = GestionEnseignants.lister_tous()
    cours_list   = GestionCours.lister_tous()
    inscriptions = db.lire_tous("inscriptions")
    notes_finales = [
        i["notes"]["note_finale"]
        for i in inscriptions if i["notes"]["note_finale"] is not None
    ]
    return jsonify({
        "etudiants": len(etudiants),
        "enseignants": len(enseignants),
        "cours": len(cours_list),
        "inscriptions": len(inscriptions),
        "taux_reussite": round(
            sum(1 for n in notes_finales if n >= 10) / len(notes_finales) * 100, 1
        ) if notes_finales else None
    })


# ══════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("\n  [SGU] Systeme de Gestion Universitaire - Interface Web")
    print("  Accès : http://127.0.0.1:5000\n")
    app.run(debug=True, port=5000)
