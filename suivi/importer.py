"""Import du tableau de bord Excel (Tableau_de_bord_BSA_AECID.xlsx) dans la base.

Règles :
- les valeurs saisies dans le classeur (cible, réalisé, contenus, calendrier) écrasent la base ;
- les statuts (actions, exigences) ne sont repris du classeur qu'à la création,
  pour ne pas effacer les mises à jour faites dans la plateforme.

Les colonnes sont repérées par leur en-tête (ligne 1) et non par leur position :
on peut ajouter ou déplacer une colonne dans le classeur sans casser l'import.
Les colonnes du calendrier ont pour en-tête le numéro du mois (1 à 18) ; toute case
non vide (■, x, X, ✓…) vaut « prévu ce mois-là ».
"""
import unicodedata
from decimal import Decimal, InvalidOperation

import openpyxl
from django.db import transaction

from .models import Action, Canal, Exigence, Indicateur, PublicCible

STATUT_ACTION = {"à faire": "a_faire", "en cours": "en_cours", "terminé": "termine", "bloqué": "bloque"}
STATUT_EXIGENCE = {"à vérifier": "a_verifier", "conforme": "conforme", "non conforme": "non_conforme"}
NB_MOIS = 18


class ClasseurInvalide(Exception):
    """Le classeur ne contient pas un onglet ou une colonne indispensable."""


def _txt(v):
    return "" if v is None else str(v).strip()


def _cle(v):
    """En-tête normalisé : minuscules, sans accents ni espaces superflus."""
    s = unicodedata.normalize("NFKD", _txt(v).lower())
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())


def _dec(v):
    if v in (None, ""):
        return None
    try:
        return Decimal(str(v).replace(",", ".").replace(" ", ""))
    except InvalidOperation:
        return None


def _onglet(wb, *noms):
    index = {_cle(n): n for n in wb.sheetnames}
    for nom in noms:
        if _cle(nom) in index:
            return wb[index[_cle(nom)]]
    raise ClasseurInvalide(f"Onglet absent du classeur : « {noms[0]} »")


def _colonnes(ws, obligatoires, ligne=1):
    """Retourne {en-tête normalisé: index} et vérifie les colonnes obligatoires."""
    entetes = next(ws.iter_rows(min_row=ligne, max_row=ligne, values_only=True), ())
    cols = {}
    for i, v in enumerate(entetes):
        if v is None:
            continue
        cle = str(int(v)) if isinstance(v, (int, float)) else _cle(v)
        cols.setdefault(cle, i)
    manquantes = [c for c in obligatoires if _cle(c) not in cols]
    if manquantes:
        raise ClasseurInvalide(f"Onglet « {ws.title} » : colonne(s) absente(s) : {', '.join(manquantes)}")
    return cols


def _get(row, cols, *noms):
    for nom in noms:
        i = cols.get(_cle(nom))
        if i is not None and i < len(row):
            return row[i]
    return None


def _actions(ws):
    cols = _colonnes(ws, ["ID", "Action"])
    col_mois = {m: cols[str(m)] for m in range(1, NB_MOIS + 1) if str(m) in cols}
    n = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        code = _txt(_get(row, cols, "ID"))
        if not code:
            continue
        mois = [str(m) for m, i in col_mois.items() if i < len(row) and _txt(row[i])]
        champs = {
            "phase": _txt(_get(row, cols, "Phase", "Étape")),
            "titre": _txt(_get(row, cols, "Action")),
            "public": _txt(_get(row, cols, "Public cible", "Public")),
            "langue": _txt(_get(row, cols, "Langue")),
            "responsable": _txt(_get(row, cols, "Responsable")),
            "canal": _txt(_get(row, cols, "Canal / support", "Canal")),
            "remarque": _txt(_get(row, cols, "Remarque")),
            "mois": ",".join(mois),
        }
        statut = STATUT_ACTION.get(_txt(_get(row, cols, "Statut")).lower(), "a_faire")
        # Visibilité publique fixée à la création seulement (modifiable ensuite dans l'admin) :
        # les ajouts proposés (C..) et l'étape à confirmer (D..) restent internes.
        visible = not code.upper().startswith(("C", "D"))
        obj, cree = Action.objects.get_or_create(
            code=code, defaults={**champs, "statut": statut, "visible_site": visible})
        if not cree:
            for k, v in champs.items():
                setattr(obj, k, v)
            obj.save()
        n += 1
    return n


def _indicateurs(ws):
    cols = _colonnes(ws, ["ID", "Indicateur"])
    n = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        code = _txt(_get(row, cols, "ID"))
        if not code:
            continue
        champs = {
            "objectif": _txt(_get(row, cols, "Objectif")),
            "libelle": _txt(_get(row, cols, "Indicateur")),
            "public": _txt(_get(row, cols, "Public")),
            "langue": _txt(_get(row, cols, "Langue")),
            "source": _txt(_get(row, cols, "Source de vérification", "Source")),
        }
        cible, realise = _dec(_get(row, cols, "Cible")), _dec(_get(row, cols, "Réalisé"))
        if cible is not None:
            champs["cible"] = cible
        if realise is not None:
            champs["realise"] = realise
        Indicateur.objects.update_or_create(code=code, defaults=champs)
        n += 1
    return n


def _exigences(ws):
    cols = _colonnes(ws, ["Exigence"])
    n = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        libelle = _txt(_get(row, cols, "Exigence"))
        if not libelle:
            continue
        champs = {
            "source_plan": _txt(_get(row, cols, "Source dans le plan", "Source")),
            "responsable": _txt(_get(row, cols, "Responsable")),
            "remarque": _txt(_get(row, cols, "Remarque")),
        }
        statut = STATUT_EXIGENCE.get(_txt(_get(row, cols, "Statut")).lower(), "a_verifier")
        obj, cree = Exigence.objects.get_or_create(libelle=libelle, defaults={**champs, "statut": statut})
        if not cree:
            for k, v in champs.items():
                setattr(obj, k, v)
            obj.save()
        n += 1
    return n


def _publics_canaux(ws):
    """Lit les deux tableaux de l'onglet « Publics et canaux » :
    l'en-tête « Public » ouvre le tableau des publics, « Canal » celui des canaux,
    une ligne vide le referme."""
    nb_publics = nb_canaux = 0
    mode = None
    for row in ws.iter_rows(values_only=True):
        row = tuple(row) + (None,) * 5
        a = _txt(row[0])
        if not a:
            mode = None
            continue
        if _cle(a) == "public":
            mode = "public"
            continue
        if _cle(a) == "canal":
            mode = "canal"
            continue
        if mode == "public":
            PublicCible.objects.update_or_create(nom=a, defaults={
                "type": _txt(row[1]), "langue": _txt(row[2]),
                "message": _txt(row[3]), "canal_principal": _txt(row[4]),
            })
            nb_publics += 1
        elif mode == "canal":
            Canal.objects.update_or_create(nom=a, defaults={
                "langue": _txt(row[1]), "frequence": _txt(row[2]),
                "statut": _txt(row[3]), "remarque": _txt(row[4]),
            })
            nb_canaux += 1
    return {"publics": nb_publics, "canaux": nb_canaux}


def importer_classeur(fichier):
    """Importe le classeur à partir d'un chemin ou d'un fichier ouvert. Retourne les compteurs.
    Lève ClasseurInvalide si un onglet ou une colonne indispensable manque (rien n'est importé)."""
    try:
        wb = openpyxl.load_workbook(fichier, data_only=True, read_only=True)
    except Exception as e:  # fichier corrompu ou pas un .xlsx
        raise ClasseurInvalide(f"Fichier illisible : {e}") from e
    with transaction.atomic():
        resume = {
            "actions": _actions(_onglet(wb, "Actions")),
            "indicateurs": _indicateurs(_onglet(wb, "Indicateurs")),
            "exigences": _exigences(_onglet(wb, "Conformité")),
        }
        resume.update(_publics_canaux(_onglet(wb, "Publics et canaux")))
    wb.close()
    return resume
