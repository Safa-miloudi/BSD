"""RSA jouet, code a la main (TP3 partie A).

Aucune bibliotheque RSA, aucune fonction de puissance modulaire toute faite : la puissance modulaire
est une simple boucle de multiplications.
Convention : A = 0, B = 1 ... Z = 25, chaque lettre est chiffree seule.
"""

from utils.text_normalizer import normalize_text

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


# ---------- Fabrication des cles ----------

def est_premier(x):
    """Test de primalite par divisions successives."""
    if x < 2:
        return False
    k = 2
    while k * k <= x:
        if x % k == 0:
            return False
        k += 1
    return True


def verifier_e(e, phi):
    """Vrai si e est premier avec phi : aucun nombre de 2 a e ne divise e et phi."""
    for k in range(2, e + 1):
        if e % k == 0 and phi % k == 0:
            return False
    return True


def trouver_d(e, phi):
    """Essaie d = 1, 2, 3... jusqu'a (e * d) mod phi == 1."""
    for d in range(1, phi):
        if (e * d) % phi == 1:
            return d
    raise ValueError("Aucun inverse de e modulo phi n'existe.")


def generer_cles(p, q, e):
    """A partir de p, q, e : retourne (n, phi, d)."""
    for nom, v in (("p", p), ("q", q), ("e", e)):
        if not isinstance(v, int) or isinstance(v, bool):
            raise TypeError(f"{nom} doit etre un entier.")
    if not est_premier(p) or not est_premier(q):
        raise ValueError("p et q doivent etre des nombres premiers.")
    if p == q:
        raise ValueError("p et q doivent etre differents.")
    n = p * q
    if n <= 25:
        raise ValueError("Il faut n > 25 pour coder les lettres A-Z.")
    phi = (p - 1) * (q - 1)
    if not 1 < e < phi:
        raise ValueError(f"e doit verifier 1 < e < phi = {phi}.")
    if not verifier_e(e, phi):
        raise ValueError(f"e = {e} n'est pas premier avec phi = {phi}.")
    return n, phi, trouver_d(e, phi)


# ---------- Chiffrement / dechiffrement ----------

def puissance_mod(m, e, n):
    """Calcule m^e mod n : r = 1, puis e fois r = (r * m) mod n.

    C'est l'algorithme demande par le sujet (boucle explicite)."""
    if e < 0 or n < 1:
        raise ValueError("Il faut e >= 0 et n >= 1.")
    r = 1
    for _ in range(e):
        r = (r * m) % n
    return r


def puissance_mod_rapide(m, e, n):
    """Meme resultat que puissance_mod, en ~log2(e) etapes (carres successifs).

    Optionnel : utile pour de grandes cles dans l'interface. Toujours sans fonction toute faite."""
    if e < 0 or n < 1:
        raise ValueError("Il faut e >= 0 et n >= 1.")
    r, base = 1 % n, m % n
    while e > 0:
        if e & 1:
            r = (r * base) % n
        base = (base * base) % n
        e >>= 1
    return r


def _puiss(rapide):
    return puissance_mod_rapide if rapide else puissance_mod


def _verifier_cle(k, n):
    if not isinstance(k, int) or isinstance(k, bool) or not isinstance(n, int):
        raise TypeError("La cle et n doivent etre des entiers.")
    if n <= 25:
        raise ValueError("Il faut n > 25.")
    if k < 1:
        raise ValueError("La cle (e ou d) doit etre >= 1.")


def chiffrer_nombre(m, e, n, rapide=False):
    """Chiffre un nombre 0 <= m < n."""
    _verifier_cle(e, n)
    if not 0 <= m < n:
        raise ValueError(f"Le nombre {m} doit verifier 0 <= m < n = {n}.")
    return _puiss(rapide)(m, e, n)


def dechiffrer_nombre(c, d, n, rapide=False):
    """Dechiffre un nombre 0 <= c < n."""
    _verifier_cle(d, n)
    if not 0 <= c < n:
        raise ValueError(f"Le chiffre {c} doit verifier 0 <= c < n = {n}.")
    return _puiss(rapide)(c, d, n)


def chiffrer_nombres(liste, e, n, rapide=False):
    """Mode 'nombres' : chaque entier est chiffre seul."""
    if not liste:
        raise ValueError("Entrez au moins un nombre.")
    return [chiffrer_nombre(m, e, n, rapide) for m in liste]


def dechiffrer_nombres(liste, d, n, rapide=False):
    if not liste:
        raise ValueError("Entrez au moins un nombre.")
    return [dechiffrer_nombre(c, d, n, rapide) for c in liste]


def lettres_du_mot(mot):
    """Mot -> lettres A-Z (majuscules, sans accents ; le reste est ignore)."""
    return "".join(c for c in normalize_text(mot) if c in ALPHABET)


def chiffrer_mot(mot, e, n, rapide=False):
    """Mode TP : A=0 ... Z=25, un nombre par lettre."""
    mot = lettres_du_mot(mot)
    if not mot:
        raise ValueError("Le mot doit contenir au moins une lettre A-Z.")
    return [chiffrer_nombre(ALPHABET.index(c), e, n, rapide) for c in mot]


def dechiffrer_mot(nombres, d, n, rapide=False):
    """Liste de nombres -> mot ; chaque valeur dechiffree doit etre dans 0-25."""
    if not nombres:
        raise ValueError("Entrez au moins un nombre.")
    resultat = ""
    for c in nombres:
        m = dechiffrer_nombre(c, d, n, rapide)
        if not 0 <= m <= 25:
            raise ValueError(f"Valeur dechiffree {m} hors de 0-25 : mauvaise cle ?")
        resultat += ALPHABET[m]
    return resultat


def chiffrer_texte(texte, e, n, rapide=False):
    """Mode texte libre : tout caractere (lettres, chiffres, symboles, accents,
    emojis) est converti en octets UTF-8 (0-255), chaque octet chiffre seul.
    Demande n > 255."""
    if n <= 255:
        raise ValueError("Pour le texte libre il faut n > 255 "
                         "(par exemple p = 61, q = 53 donne n = 3233).")
    if texte == "":
        raise ValueError("Le texte est vide.")
    return [chiffrer_nombre(b, e, n, rapide) for b in texte.encode("utf-8")]


def dechiffrer_texte(nombres, d, n, rapide=False):
    if n <= 255:
        raise ValueError("Pour le texte libre il faut n > 255.")
    octets = bytearray()
    for v in dechiffrer_nombres(nombres, d, n, rapide):
        if v > 255:
            raise ValueError(f"Valeur dechiffree {v} > 255 : mauvaise cle ?")
        octets.append(v)
    try:
        return octets.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Les octets dechiffres ne forment pas du texte UTF-8 : mauvaise cle ?")


def parser_nombres(texte):
    """'4440 4298, 126' -> [4440, 4298, 126]."""
    morceaux = texte.replace(",", " ").split()
    try:
        return [int(x) for x in morceaux]
    except ValueError:
        raise ValueError("Entrez uniquement des nombres entiers separes par des espaces.")


# ---------- Casse RSA ----------

def factoriser(n):
    """Essaie les diviseurs 2, 3, 4... et retourne (p, q) avec p <= q."""
    if n < 4:
        raise ValueError("n trop petit pour etre un produit p x q.")
    k = 2
    while k * k <= n:
        if n % k == 0:
            return k, n // k
        k += 1
    raise ValueError("n est premier : impossible de le factoriser.")


def retrouver_cle_privee(n, e):
    """Casse la cle publique (n, e) : retourne p, q, phi, d."""
    p, q = factoriser(n)
    if not est_premier(p) or not est_premier(q) or p == q:
        raise ValueError("n n'est pas le produit de deux premiers distincts.")
    phi = (p - 1) * (q - 1)
    if not 1 < e < phi or not verifier_e(e, phi):
        raise ValueError("e invalide pour ce n.")
    return p, q, phi, trouver_d(e, phi)


def casser_rsa(n, e, nombres):
    """Retrouve p, q, phi, d puis dechiffre (mode mot du TP). Retourne un dict."""
    p, q, phi, d = retrouver_cle_privee(n, e)
    return {"p": p, "q": q, "phi": phi, "d": d,
            "mot": dechiffrer_mot(nombres, d, n)}


# ==========================================
# AIDE AU CHOIX DES PARAMETRES (p, q, e)
# ==========================================

PHI_MAX_DEFAUT = 5_000_000      # au-delà, la recherche de d par essais est trop lente


def pgcd(a, b):
    """Algorithme d'Euclide."""
    while b:
        a, b = b, a % b
    return a


def premiers_jusqu_a(limite):
    """Liste des nombres premiers <= limite (crible d'Eratosthène)."""
    if limite < 2:
        return []
    crible = bytearray([1]) * (limite + 1)
    crible[0] = crible[1] = 0
    for i in range(2, int(limite ** 0.5) + 1):
        if crible[i]:
            crible[i * i::i] = bytearray(len(range(i * i, limite + 1, i)))
    return [i for i, v in enumerate(crible) if v]


def partenaires_valides(x, phi_max=PHI_MAX_DEFAUT):
    """Tous les nombres premiers y (y != x) qui forment avec le premier x un couple (p, q) valide :
    n = x*y > 25 et phi = (x-1)(y-1) <= phi_max."""
    if not est_premier(x):
        raise ValueError(f"{x} n'est pas premier.")
    borne = phi_max // (x - 1) + 1
    return [y for y in premiers_jusqu_a(borne)
            if y != x and x * y > 25 and (x - 1) * (y - 1) <= phi_max]


def exposants_valides(phi, maximum=None):
    """Valeurs de e (2 <= e < phi) sans diviseur commun avec phi, par ordre croissant.
    S'arrête après `maximum` valeurs si ce paramètre est donné."""
    res = []
    for e in range(2, phi):
        if pgcd(e, phi) == 1:
            res.append(e)
            if maximum is not None and len(res) >= maximum:
                break
    return res
