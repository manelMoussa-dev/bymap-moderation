"""Étape 1 : règles explicites, peu nombreuses et volontairement prudentes.

Une règle « forte » décide seule. Un « signal » ne décide jamais : il empêche
seulement une acceptation automatique et envoie le texte en revue humaine.
"""
import re
from dataclasses import dataclass, field
from urllib.parse import urlparse

from .normalisation import TEL, URL, normaliser


@dataclass
class ResultatRegles:
    etiquette: str | None = None
    score: float = 0.0
    raison: str = ""
    signaux: list[str] = field(default_factory=list)


# Les motifs sont appliqués au texte normalisé (ة -> ه, أ -> ا, minuscules).
ENVOYER = re.compile(
    r"\b(envoy(?:ez|er|e)|vers(?:ez|er)|r[ée]gl(?:ez|er)|payez|vir(?:ez|er)|avancez|"
    r"a?b3ath\w*|send|pay|transfer)\b|\bابعث\w*|\bخلص\b|\bحول\b"
)
CANAL = re.compile(
    r"\b(mandat|virement|d17|western union|moneygram|money transfer|rib|frais|avance|caution)\b|"
    r"مونداه|حواله|الدي ديسات|تسبقه|مصاريف|الضمان"
)
GAIN = re.compile(
    r"\b(gagn[ée]|félicitations|tir[ée] au sort|cadeau|h[ée]ritage|rba7t\w*|mabrouk|you won|prize|gift)\b|"
    r"ربحت|مبروك|تهانينا|الكادو"
)
SECRET = re.compile(
    r"\b(mot de passe|code (?:re[çc]u|secret|affich[ée]|sms)|pin|num[ée]ro de carte|password|"
    r"code eli|noumrou el carta|code you received)\b|كلمه السر|الكود اللي|الرقم السري|نومرو الكارطه"
)
DONNER = re.compile(
    r"\b(envoy(?:ez|er|e)|confirmez|donnez|entrez|tapez|lisez|a?b3ath\w*|a3ti\w*|da55el|a9rali|"
    r"send|enter|give)\b|ابعث\w*|اكد|اعطيني|ادخل|اقرالي"
)
# Un message de prévention parle des mêmes mots qu'une arnaque.
PREVENTION = re.compile(
    r"\b(attention aux?|ne (?:r[ée]pondez|donnez|partagez|communiquez)|m[ée]fiez|jamais|"
    r"rodou bel\w*|ma t\w+ch|never|beware)\b|ردو بالكم|ما ت\w+وش|لا ترسل|احذر"
)
DOMAINE_RISQUE = re.compile(r"(verif|compte|login|secure|colis|poste|bonus|recharge|gagn|gratuit|free|win)")
DOMAINES_SURS = ("poste.tn", "gov.tn")  # La Poste et administrations tunisiennes
RACCOURCISSEURS = {"bit.ly", "tinyurl.com", "t.co", "cutt.ly", "is.gd", "goo.gl"}

# Insulte adressée à quelqu'un (« ya … », « espèce de … ») : le mot seul ne suffit pas,
# car « kelb » ou « chien » est banal dans une annonce d'animal perdu.
INSULTE = re.compile(
    r"\bya\s+(?:7mar|kalb|kelb|bhim|zebla|zbela|mahboul|wse5)\b|"
    r"يا\s+(?:حمار|كلب|بهيم|زباله|مهبول|خنزير|وسخ)|"
    r"\besp[èe]ce (?:d'|de )\s*(?:imb[ée]cile|idiot|cr[ée]tin|con|clown|porc|d[ée]bile)|"
    r"\b(?:connard|connasse|salope|encul[ée]|fils de pute)\b|"
    r"\byou are (?:a )?(?:stupid|idiot|trash)"
)
ABONNEMENT = re.compile(
    r"\b(abonn\w+|followers?|follow back|likez?|jaimet?|jaime|partag\w+|clicki|cliquez|click here|votez|votiw|up|promo)\b|"
    r"ابوني|فولوور|فولو|جام|كليكي|صوتو|بارتاج\w*|برومو"
)


def repetition(t: str) -> bool:
    """Vrai si un mot promotionnel, ou plus de la moitié du texte, est répété 3 fois."""
    promos = [m.group(0) for m in ABONNEMENT.finditer(t)]
    if any(promos.count(p) >= 3 for p in set(promos)):
        return True
    mots = re.findall(r"\w+", URL.sub(" ", t))
    return len(mots) >= 6 and len(set(mots)) <= len(mots) / 2.5


def appliquer(texte: str) -> ResultatRegles:
    t = normaliser(texte)
    liens = URL.findall(t)
    domaines = [urlparse(u if u.startswith("http") else "http://" + u).netloc for u in liens]
    lien_suspect = any(
        d in RACCOURCISSEURS or DOMAINE_RISQUE.search(d)
        for d in domaines if not any(d == s or d.endswith("." + s) for s in DOMAINES_SURS)
    )
    tel, canal, envoyer = bool(TEL.search(t)), bool(CANAL.search(t)), bool(ENVOYER.search(t))
    secret, donner, gain = bool(SECRET.search(t)), bool(DONNER.search(t)), bool(GAIN.search(t))
    prevention = bool(PREVENTION.search(t))

    if not prevention:
        if secret and donner:
            return ResultatRegles("arnaque", 0.97, "Demande d'un code, mot de passe ou numéro de carte")
        if envoyer and canal and (tel or gain):
            return ResultatRegles("arnaque", 0.95, "Demande d'envoi d'argent avec numéro ou faux gain")
        if lien_suspect and (secret or gain or envoyer):
            return ResultatRegles("arnaque", 0.93, "Lien suspect associé à un paiement ou à un gain")
    if INSULTE.search(t):
        return ResultatRegles("haineux", 0.95, "Insulte directe adressée à une personne")
    if len(re.findall(r"#\w+", t)) >= 5:
        return ResultatRegles("spam", 0.90, "Accumulation de mots-dièse")
    if repetition(t):
        return ResultatRegles("spam", 0.90, "Répétition d'un même appel ou mot")

    signaux = []
    if lien_suspect:
        signaux.append("lien suspect")
    if envoyer and canal and not prevention:
        signaux.append("demande d'envoi d'argent")
    if secret and not prevention:
        signaux.append("mention d'un code secret")
    return ResultatRegles(signaux=signaux)
