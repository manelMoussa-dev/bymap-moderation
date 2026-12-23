"""Nettoyage du texte et détection de l'écriture."""
import re
import unicodedata

URL = re.compile(r"(?:https?://|www\.)\S+", re.I)
# Numéros tunisiens (8 chiffres), avec ou sans indicatif.
TEL = re.compile(r"(?<!\d)(?:(?:\+|00)216[\s.-]?)?\d{2}[\s.-]?\d{3}[\s.-]?\d{3}(?!\d)")
_DIACRITIQUES = re.compile(r"[\u064B-\u065F\u0670\u0640]")
_LETTRES = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ڨ": "ق"})
_CHIFFRES = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normaliser(texte: str) -> str:
    """Forme unique d'un texte : casse, variantes arabes, lettres étirées."""
    t = unicodedata.normalize("NFKC", texte).lower().replace("’", "'")
    t = _DIACRITIQUES.sub("", t).translate(_LETTRES).translate(_CHIFFRES)
    t = re.sub(r"([^\W\d])\1{2,}", r"\1\1", t)  # « barchaaaa » -> « barchaa »
    return re.sub(r"\s+", " ", t).strip()


def pour_modele(texte: str) -> str:
    """Remplace liens et numéros pour que le modèle n'apprenne pas leur valeur."""
    t = URL.sub(" zzurl ", normaliser(texte))
    t = TEL.sub(" zztel ", t)
    return re.sub(r"\s+", " ", t).strip()


_MOTS_ARABIZI = set(
    "el fi w ya mta3 mte3i mte3na mte3ek bech barcha hné hne hedha hedhi eli ama men mel fel lel "
    "chkoun famma lyoum ken kol lkol ma chay enti entouma houwa heya wallah behi mar7ba yezzi "
    "3al 3la 3anna 3andi tawa fissa3 b bel zeda".split()
)
_MOTS_FR = set(
    "le la les de des du un une et est vous je tu il nous votre ma mon pour sur dans avec ce cette "
    "à au aux en pas ne qui que sont ici sans tous mes".split()
)
_MOTS_EN = set(
    "the a is and you your to for in of me it are on my if this from i with not".split()
)
# Un chiffre collé à des lettres (3andi, 7ouma) est typique de l'arabizi, « 50dt » non.
_CHIFFRE_LETTRE = re.compile(r"\b(?!\d+(?:dt|h|k|d|m|e|er|gb)\b)(?=\w*[a-z])\w*[35792]\w*\b")


def detecter_ecriture(texte: str) -> str:
    """Renvoie arabe, arabizi, fr ou anglais. Heuristique mesurée dans l'évaluation."""
    t = URL.sub(" ", normaliser(texte))
    arabes = len(re.findall(r"[\u0600-\u06FF]", t))
    latines = len(re.findall(r"[a-zà-ÿ]", t))
    if arabes and arabes >= 0.3 * (arabes + latines):
        return "arabe"
    mots = re.findall(r"[\wà-ÿ]+", t)
    scores = {
        "arabizi": sum(m in _MOTS_ARABIZI for m in mots) + 1.5 * len(_CHIFFRE_LETTRE.findall(t)),
        "fr": sum(m in _MOTS_FR for m in mots) + 0.5 * len(re.findall(r"[éèêàçùôî]", t)),
        "anglais": sum(m in _MOTS_EN for m in mots),
    }
    meilleur = max(scores, key=scores.get)
    return meilleur if scores[meilleur] > 0 else "fr"
