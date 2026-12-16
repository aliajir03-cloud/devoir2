from dataclasses import dataclass, field
import json
import os
from typing import List, Optional


MAX_DEVOIRS = 30
MIN_DEVOIRS = 1


def valider_nombre_devoirs(nb: int) -> int:
    if isinstance(nb, bool) or not isinstance(nb, int):
        raise ValueError("Le nombre de devoirs doit etre un entier.")
    if nb < MIN_DEVOIRS or nb > MAX_DEVOIRS:
        raise ValueError(
            f"Le nombre de devoirs doit etre compris entre {MIN_DEVOIRS} et {MAX_DEVOIRS}."
        )
    return nb


@dataclass
class DevoirItem:
    titre: str
    note: float
    coefficient: float = 1.0
    bareme: float = 20.0

    def note_sur_20(self) -> float:
        if self.bareme <= 0:
            return 0.0
        return (self.note / self.bareme) * 20.0


@dataclass
class EleveDevoir:
    nom: str
    nb_devoirs_cible: int = 5
    devoirs: List[DevoirItem] = field(default_factory=list)
    diviseur_personnalise: Optional[float] = None
    seuil_admission: float = 10.0

    def __post_init__(self) -> None:
        self.nb_devoirs_cible = valider_nombre_devoirs(self.nb_devoirs_cible)

    def definir_nombre_devoirs(self, nouveau_nb: int) -> None:
        valide = valider_nombre_devoirs(nouveau_nb)
        if len(self.devoirs) > valide:
            raise ValueError(
                f"Vous avez deja {len(self.devoirs)} devoir(s) saisi(s). "
                f"Videz d'abord les devoirs pour passer a {valide}."
            )
        self.nb_devoirs_cible = valide

    def ajouter_devoir(
        self,
        titre: str,
        note: float,
        coefficient: float = 1.0,
        bareme: float = 20.0,
    ) -> None:
        if len(self.devoirs) >= self.nb_devoirs_cible:
            raise ValueError(
                f"Quota atteint : maximum {self.nb_devoirs_cible} devoir(s) fixe(s) "
                f"(limite absolue : {MAX_DEVOIRS})."
            )
        if coefficient <= 0:
            raise ValueError("Le coefficient doit etre strictement positif.")
        if bareme <= 0:
            raise ValueError("Le bareme doit etre strictement positif.")
        if note < 0 or note > bareme:
            raise ValueError(f"La note doit etre comprise entre 0 et {bareme}.")
        titre_propre = titre.strip() or f"Devoir {len(self.devoirs) + 1}"
        self.devoirs.append(
            DevoirItem(
                titre=titre_propre,
                note=float(note),
                coefficient=float(coefficient),
                bareme=float(bareme),
            )
        )

    def somme_coefficients(self) -> float:
        return sum(d.coefficient for d in self.devoirs)

    def moyenne(self) -> float:
        if not self.devoirs:
            return 0.0
        somme_ponderee = sum(d.note_sur_20() * d.coefficient for d in self.devoirs)
        div = (
            self.diviseur_personnalise
            if (self.diviseur_personnalise is not None and self.diviseur_personnalise > 0)
            else self.somme_coefficients()
        )
        if div <= 0:
            return 0.0
        return round(somme_ponderee / div, 2)

    def est_admis(self) -> bool:
        return self.moyenne() >= self.seuil_admission

    def appreciation(self) -> str:
        m = self.moyenne()
        if m >= 16:
            return "Tres bien"
        if m >= 14:
            return "Bien"
        if m >= 12:
            return "Assez bien"
        if m >= self.seuil_admission:
            return "Passable"
        return "Insuffisant"

    def to_dict(self) -> dict:
        return {
            "nom": self.nom,
            "nb_devoirs_cible": self.nb_devoirs_cible,
            "diviseur_personnalise": self.diviseur_personnalise,
            "seuil_admission": self.seuil_admission,
            "devoirs": [
                {
                    "titre": d.titre,
                    "note": d.note,
                    "coefficient": d.coefficient,
                    "bareme": d.bareme,
                }
                for d in self.devoirs
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EleveDevoir":
        brut_nb = data.get("nb_devoirs_cible", len(data.get("devoirs", [])) or 5)
        try:
            nb_cible = valider_nombre_devoirs(int(brut_nb))
        except (ValueError, TypeError):
            nb_cible = min(MAX_DEVOIRS, max(MIN_DEVOIRS, len(data.get("devoirs", [])) or 5))

        devoirs = [
            DevoirItem(
                titre=item.get("titre", f"Devoir {i + 1}"),
                note=float(item.get("note", 0.0)),
                coefficient=float(item.get("coefficient", 1.0)),
                bareme=float(item.get("bareme", 20.0)),
            )
            for i, item in enumerate(data.get("devoirs", [])[:nb_cible])
        ]
        div_perso = data.get("diviseur_personnalise")
        return cls(
            nom=str(data.get("nom", "")).strip(),
            nb_devoirs_cible=nb_cible,
            devoirs=devoirs,
            diviseur_personnalise=float(div_perso) if div_perso is not None else None,
            seuil_admission=float(data.get("seuil_admission", 10.0)),
        )


def classer_eleves(eleves: List[EleveDevoir]) -> List[tuple]:
    """Retourne une liste de tuples (rang, eleve) avec gestion des ex aequo."""
    tries = sorted(eleves, key=lambda e: e.moyenne(), reverse=True)
    resultats = []
    rang_actuel = 0
    moyenne_precedente = None

    for idx, el in enumerate(tries, start=1):
        m = el.moyenne()
        if moyenne_precedente is None or m < moyenne_precedente:
            rang_actuel = idx
            moyenne_precedente = m
        resultats.append((rang_actuel, el))
    return resultats


def sauvegarder_dv1_json(
    chemin: str,
    titre_classe: str,
    eleves: List[EleveDevoir],
    nb_devoirs_defaut: int = 5,
) -> str:
    nb_defaut = valider_nombre_devoirs(nb_devoirs_defaut)
    if not chemin.endswith(".dv1.json"):
        chemin = f"{chemin}.dv1.json"
    payload = {
        "format": "DEVOIR1_V3",
        "max_devoirs": MAX_DEVOIRS,
        "nb_devoirs_defaut": nb_defaut,
        "titre_classe": titre_classe.strip(),
        "eleves": [e.to_dict() for e in eleves],
    }
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return chemin


def charger_dv1_json(chemin: str) -> tuple:
    if not os.path.exists(chemin):
        raise FileNotFoundError(f"Fichier introuvable : {chemin}")
    with open(chemin, "r", encoding="utf-8") as f:
        payload = json.load(f)
    titre_classe = str(payload.get("titre_classe", "Classe"))
    brut_nb = payload.get("nb_devoirs_defaut", 5)
    try:
        nb_defaut = valider_nombre_devoirs(int(brut_nb))
    except (ValueError, TypeError):
        nb_defaut = 5
    eleves = [EleveDevoir.from_dict(item) for item in payload.get("eleves", [])]
    return titre_classe, eleves, nb_defaut
