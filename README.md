# CryptoBox — Rapport et guide d'utilisation

Cours : Biométrie et Sécurisation des Données (BSD), Faculté d'Informatique, USTHB.
Projet : groupe 33, TP1 à TP3.

Ce document est écrit pour être lu sans connaître le module. Il présente d'abord le contenu du projet, puis l'interface, puis la théorie de chaque algorithme, et enfin ce qui a été réalisé dans chaque TP.

## Sommaire

1. Présentation générale
2. Contenu du projet, fichier par fichier
3. Installation et lancement
4. L'interface, page par page
5. Théorie et fonctionnement de chaque algorithme
6. Travail réalisé dans chaque TP : exemples et challenges
7. Tests
8. Limites et bonnes pratiques

---

## 1. Présentation générale

**La cryptographie** est la science du secret : transformer un message lisible (le *texte clair*) en un message illisible (le *texte chiffré*) à l'aide d'une *clé*, de sorte que seul le détenteur de la bonne clé puisse revenir au texte clair. **La cryptanalyse** est l'opération inverse : lire un message sans connaître la clé.

Le cours distingue trois objectifs de sécurité :

| Objectif | Question à laquelle il répond | Outil utilisé dans ce projet |
|---|---|---|
| Confidentialité | Seul le destinataire peut-il lire ? | chiffrements symétriques, RSA |
| Intégrité | Le message a-t-il été modifié en route ? | empreinte SHA-256 |
| Authentification | L'expéditeur est-il bien celui qu'il prétend ? | signature (séance 4, hors de ce projet) |

Le cours distingue aussi deux familles de chiffrement :

| | Symétrique | Asymétrique |
|---|---|---|
| Clés | une seule clé, partagée | une clé publique et une clé privée |
| Principe | la même clé chiffre et déchiffre | la clé publique chiffre, la clé privée déchiffre |
| Vitesse | rapide | lente |
| Difficulté | transmettre la clé en secret | aucun secret à partager |
| Dans CryptoBox | César, Substitution, Transposition, Vigenère | RSA |

Le **hachage** (SHA-256) n'est ni l'une ni l'autre : il n'y a pas de clé et on ne peut pas revenir en arrière.

**CryptoBox** est l'outil construit au fil des séances. Il regroupe, dans une seule application :

- les chiffrements classiques de la séance 1 (César, substitution, transposition) ;
- Vigenère et son casseur automatique (séance 2) ;
- un RSA jouet et les empreintes SHA-256 (séance 3).

Règle du projet : les algorithmes sont codés à la main, sans bibliothèque de cryptographie. La seule exception autorisée par l'énoncé est `hashlib` pour SHA-256. L'interface utilise Streamlit, et la génération aléatoire d'une clé de substitution utilise le module `random` de la bibliothèque standard Python.

---

## 2. Contenu du projet, fichier par fichier

```text
BSD/
├── app.py                       Point d'entrée de l'interface web (navigation par famille)
├── main.py                      Menu en console (TP1, TP2 et TP3)
├── requirements.txt             Dépendance de l'interface : Streamlit
├── .streamlit/config.toml       Thème clair de l'interface
├── ciphers/                     Les algorithmes de chiffrement
│   ├── caesar.py                César : chiffrer, déchiffrer, force brute
│   ├── substitution.py          Substitution : chiffrer, déchiffrer, validation de la clé
│   ├── transposition.py         Transposition par colonnes avec mot-clé
│   ├── vigenere.py              Vigenère avec ses conventions (accents, ponctuation)
│   └── rsa_toy.py               RSA jouet : clés, puissance modulaire, chiffrement, casse
├── crackers/
│   └── vigenere_cracker.py      Casseur de Vigenère : lettre E, χ², indice de coïncidence
├── utils/
│   ├── text_normalizer.py       Majuscules, suppression des accents
│   └── hashing.py               SHA-256 : texte, fichier, comparaison, force brute
├── ui/                          Pages de l'interface (aucun calcul cryptographique ici)
│   ├── style.py                 Thème, bandeaux, tableaux, aides communes
│   ├── home.py                  Tableau de bord
│   ├── symmetric.py             Pages César, Substitution, Transposition, Vigenère,
│   │                            Cryptanalyse de Vigenère, Chaînage de couches
│   ├── asymmetric.py            Page RSA
│   ├── hashing_page.py          Page SHA-256
│   └── selftest.py              Diagnostic des exemples de référence (masqué par défaut)
├── challenges/                  Scripts qui résolvent les sujets du groupe 33
│   ├── tp1_challenge.py         Message à trois couches
│   ├── tp2_challenge.py         Vigenère, casseur, bonus
│   └── tp3_challenge.py         RSA, casse RSA, mot de passe
├── tests/                       43 tests unitaires
└── docs/                        Captures d'écran et sortie du challenge TP3
```

**Rôle de chaque dossier.**

- `ciphers/` contient la logique de chiffrement. Chaque fichier expose des fonctions `encrypt` et `decrypt` (ou leurs équivalents en français pour RSA). Ces fichiers ne dépendent ni de Streamlit ni d'aucune bibliothèque externe.
- `crackers/` contient la cryptanalyse : retrouver une clé Vigenère à partir du seul texte chiffré.
- `utils/` contient les outils partagés : normalisation du texte et empreintes SHA-256.
- `ui/` ne contient que de l'affichage : lecture des champs, appel des fonctions de `ciphers/`, `crackers/` et `utils/`, présentation des résultats.
- `challenges/` contient les scripts qui résolvent les sujets du groupe 33. Ils prouvent que les modules fonctionnent sur des données réelles.
- `tests/` vérifie les exemples de l'énoncé et les cas limites.

Cette séparation permet de tester les algorithmes sans l'interface, et de changer l'interface sans toucher aux algorithmes.

---

## 3. Installation et lancement

```bash
pip install -r requirements.txt        # uniquement pour l'interface (Streamlit 1.40 ou plus)
streamlit run app.py                   # interface graphique (recommandée)
python main.py                         # menu console (TP1, TP2 et TP3)
python -m challenges.tp2_challenge     # résout le sujet TP2
python -m challenges.tp3_challenge     # résout le sujet TP3
python -m unittest discover -v         # lance les 43 tests
```

Pour afficher la page de diagnostic masquée (exemples de référence attendu / obtenu) :

```bash
# Windows PowerShell
$env:CRYPTOBOX_DIAGNOSTIC="1"; streamlit run app.py
# Linux / macOS
CRYPTOBOX_DIAGNOSTIC=1 streamlit run app.py
```

---

## 4. L'interface, page par page

Le menu de gauche est organisé comme le cours : famille symétrique, famille asymétrique, intégrité. Le **Tableau de bord** résume cette classification.

![Tableau de bord](docs/accueil.png)

Pour tous les chiffrements de lettres, le texte saisi est d'abord normalisé : majuscules, accents retirés, et uniquement les lettres A à Z conservées. L'interface indique combien de lettres ont été retenues.

### Famille symétrique

**César.** Deux onglets. *Chiffrement / déchiffrement* : on choisit l'opération, on saisit le message et on règle la clé k de 0 à 25 ; une table de correspondance montre l'alphabet clair au-dessus de l'alphabet décalé. *Cryptanalyse · force brute* : on colle un message intercepté et l'outil affiche les 25 déchiffrements possibles, parmi lesquels on repère le texte lisible.

![César](docs/cesar.png)

**Substitution.** On saisit une clé de 26 lettres, ou on en tire une au hasard avec le bouton *Générer*. L'interface vérifie que la clé contient les 26 lettres, chacune une seule fois. L'onglet *Analyse de fréquences* trace l'histogramme des lettres d'un texte chiffré et affiche les plus fréquentes, point de départ de la cryptanalyse.

**Transposition.** On saisit un mot-clé et un message. En chiffrement, la grille d'écriture est affichée, avec le rang de chaque colonne entre parenthèses, ce qui montre l'ordre de lecture.

**Vigenère.** Chiffrement et déchiffrement avec une clé de longueur quelconque. Les espaces, chiffres et ponctuation sont conservés. Un volet affiche les décalages dérivés de la clé.

**Cryptanalyse de Vigenère.** On colle un texte chiffré en français. L'onglet *Longueur de clé connue* donne la clé par deux méthodes (lettre E et χ²) et le texte déchiffré. L'onglet *Longueur de clé inconnue* détecte seule la longueur, affiche la clé, le texte, l'indice de coïncidence pour chaque longueur et la clé obtenue pour chaque longueur de 2 à 10.

![Cryptanalyse de Vigenère](docs/vigenere_auto.png)

**Chaînage de couches.** On empile jusqu'à cinq couches (César, substitution, transposition). En chiffrement, les couches sont appliquées de 1 à N. En déchiffrement, elles sont retirées de N à 1. Si une clé César est inconnue, on coche *Clé inconnue* : l'outil teste les 25 clés en retirant aussi les couches suivantes et affiche un candidat par clé.

![Chaînage de couches](docs/chainage.png)

### Famille asymétrique

**RSA.** Trois onglets. *Génération des clés* : on saisit p, q, e ; un volet *Aide au choix des paramètres* propose toutes les valeurs valides (q si p est choisi, p si q est choisi, puis les exposants e valides pour φ ; un bouton applique la valeur choisie) ; l'interface affiche ensuite les contrôles de validité (p et q premiers et distincts, n > 25, 1 < e < φ, e premier avec φ) puis n, φ, d, la clé publique et la clé privée.

![Clés RSA](docs/rsa_cles.png)

*Chiffrement / déchiffrement* : trois types de contenu. *Mot (A–Z)* : une lettre devient un nombre de 0 à 25 et chaque lettre est chiffrée seule. *Texte libre (UTF-8)* : chaque caractère est converti en octets puis chiffré seul (il faut n > 255). *Nombres* : chaque entier 0 ≤ m < n est chiffré seul. Les clés de l'onglet précédent sont reprises automatiquement. Un détail élément par élément est disponible.

![Chiffrer RSA](docs/rsa_chiffrer.png)

*Cryptanalyse · factorisation* : on saisit la clé publique (n, e) et éventuellement un message chiffré. L'outil factorise n, reconstruit φ et d, puis déchiffre le message.

![Casse RSA](docs/rsa_casse.png)

### Intégrité et hachage

**SHA-256.** Quatre onglets : empreinte d'un *texte*, empreinte d'un *fichier* (avec vérification facultative contre une empreinte attendue), *comparaison de deux fichiers* (identiques ou modifiés) et *audit de mot de passe* (recherche exhaustive sur 4 lettres majuscules à partir d'une empreinte).

![SHA-256](docs/sha256.png)

![Audit de mot de passe](docs/sha256_bruteforce.png)

---

## 5. Théorie et fonctionnement de chaque algorithme

### 5.1 Conventions communes

Les lettres sont numérotées A = 0, B = 1, …, Z = 25. Toutes les opérations se font **modulo 26** : on revient à 0 après 25, comme sur une horloge à 26 cases. Notation : $a \bmod n$ est le reste de la division de $a$ par $n$.

`normalize_text` met le texte en majuscules, remplace les ligatures (Œ devient OE) et supprime les accents par décomposition Unicode. Ainsi « Clé à l'école » devient `CLE A L'ECOLE`.

### 5.2 César (`ciphers/caesar.py`)

**Idée.** On décale chaque lettre de k positions dans l'alphabet.

$$C = (M + k) \bmod 26 \qquad M = (C - k) \bmod 26$$

**Exemple.** k = 3 : `BONJOUR` donne `ERQMRXU` (B→E, O→R, N→Q, …). Y + 3 revient au début de l'alphabet : Y → B.

**Force brute.** Il n'y a que 25 clés utiles (k = 0 ne change rien). L'attaquant les essaie toutes et lit le résultat : c'est la fonction `brute_force`. Un algorithme avec si peu de clés n'offre aucune sécurité.

### 5.3 Substitution (`ciphers/substitution.py`)

**Idée.** La clé est un alphabet mélangé de 26 lettres : la lettre de rang $i$ de l'alphabet normal est remplacée par la lettre de rang $i$ de la clé. Il n'y a pas de logique de décalage.

**Exemple.** Clé `QWERTYUIOPASDFGHJKLZXCVBNM` : A→Q, B→W, C→E, … Donc `ATTAQUE` donne `QZZQJXT`.

**Nombre de clés.** Le nombre de permutations de l'alphabet est $26! \approx 4 \times 10^{26}$, impossible à parcourir. Mais le chiffrement reste *monoalphabétique* : une même lettre claire donne toujours la même lettre chiffrée, donc les fréquences de la langue se conservent. En français, les lettres les plus fréquentes sont E, S, A, I, T, N. La lettre la plus fréquente du chiffré est probablement un E : c'est l'**analyse de fréquences**, illustrée par l'histogramme de l'interface.

**Validation de la clé.** Elle doit avoir 26 lettres, toutes différentes, sinon le déchiffrement serait ambigu.

### 5.4 Transposition par colonnes (`ciphers/transposition.py`)

**Idée.** Les lettres ne changent pas ; seul leur ordre change. Le mot-clé fixe l'ordre de lecture des colonnes.

**Méthode (chiffrer).**

1. Écrire le message en lignes, sous le mot-clé. La dernière ligne est complétée par des `X`.
2. Numéroter les colonnes selon l'ordre alphabétique des lettres du mot-clé (à lettres égales, de gauche à droite).
3. Lire chaque colonne de haut en bas, dans l'ordre des numéros.

**Exemple.** Mot-clé `PORTE`, message `RENDEZVOUSAMIDI` :

```text
P O R T E      ordre alphabétique : E=1, O=2, P=3, R=4, T=5
3 2 4 5 1
R E N D E
Z V O U S
A M I D I
```

Lecture des colonnes 1 à 5 : `ESI` `EVM` `RZA` `NOI` `DUD`, soit `ESIEVMRZANOIDUD`.

**Déchiffrer.** On recalcule la taille des colonnes (nombre de lettres divisé par la longueur du mot-clé), on remplit les colonnes dans l'ordre des numéros, puis on relit ligne par ligne.

### 5.5 Vigenère (`ciphers/vigenere.py`)

**Idée.** C'est un César dont le décalage change à chaque lettre. La clé, répétée sous le message, donne la suite des décalages.

$$C_i = (M_i + K_{i \bmod L}) \bmod 26 \qquad M_i = (C_i - K_{i \bmod L}) \bmod 26$$

où $L$ est la longueur de la clé.

**Exemple.** Clé `CLE` : décalages 2, 11, 4, 2, 11, 4, … `ATTAQUE` donne `CEXCBYG`. Les deux T du message sont chiffrés en E puis X : une même lettre claire peut donner deux lettres chiffrées, ce qui brouille les fréquences.

**Conventions.** Tout est mis en majuscules sans accents ; espaces, chiffres et ponctuation sont recopiés tels quels ; la clé n'avance que sur les lettres. Exemple : clé `TP`, `LA CLE, 14H` donne `EP VAX, 14W`.

**Point faible.** La clé se répète. Si la longueur $L$ est connue, les lettres aux positions $j, j+L, j+2L, \dots$ ont toutes subi le même décalage : chaque colonne est un simple César, que l'on casse par fréquences.

### 5.6 Casseur de Vigenère (`crackers/vigenere_cracker.py`)

Le casseur reçoit un texte chiffré en français, assez long, et retrouve la clé sans la connaître.

**Étape 1 : découper en colonnes.** On garde seulement les lettres et on forme $L$ colonnes (lettres 1, 1+L, 1+2L, … pour la colonne 1, etc.).

**Étape 2 : trouver le décalage de chaque colonne.** Deux méthodes sont implémentées.

*Méthode de la lettre E* (celle de l'énoncé) : la lettre la plus fréquente de la colonne est supposée être un E chiffré, donc

$$\text{décalage} = (\text{lettre} - E) \bmod 26.$$

Elle est rapide mais peut se tromper sur une colonne courte, où la lettre dominante n'est pas toujours le E.

*Méthode du χ²* : pour chacun des 26 décalages possibles, on déchiffre la colonne et on compare ses fréquences aux fréquences du français :

$$\chi^2 = \sum_{\text{lettres}} \frac{(\text{observé} - \text{attendu})^2}{\text{attendu}}.$$

Le décalage qui donne le χ² le plus petit est retenu. Toutes les lettres comptent, donc la méthode est plus robuste.

**Étape 3 : longueur inconnue.** On utilise l'**indice de coïncidence** : la probabilité que deux lettres tirées au hasard dans un texte soient identiques.

$$IC = \frac{\sum_i n_i (n_i - 1)}{N (N - 1)}$$

où $n_i$ est le nombre d'occurrences de la lettre $i$ et $N$ la longueur du texte. Il vaut environ 0,074 pour du français et 0,038 pour un texte aléatoire. Pour chaque longueur $L$ de 2 à 10, on calcule l'IC moyen des colonnes : si $L$ est la bonne longueur, chaque colonne est du français décalé, donc l'IC est élevé. Les multiples de la bonne longueur ont aussi un IC élevé et leur clé est la clé de base répétée (par exemple `JABCJABC`) ; la fonction `reduce_repeated_key` la ramène à sa plus petite période. On retient la plus petite longueur qui donne un texte lisible, comme demandé par l'énoncé.

**Limites.** C'est une méthode statistique : sur un texte trop court, une mauvaise longueur peut sortir en tête. Il faut toujours lire le texte déchiffré pour confirmer.

### 5.7 RSA jouet (`ciphers/rsa_toy.py`)

**Principe.** RSA repose sur une asymétrie : multiplier deux nombres premiers est instantané, retrouver les deux facteurs d'un grand produit (factoriser) est extrêmement long.

**Outil 1 : le modulo.** $a \bmod n$ est le reste de la division de $a$ par $n$ ; on compte sur une horloge de $n$ cases.

**Outil 2 : la puissance modulaire.** Pour calculer $m^e \bmod n$ sans manipuler de très grands nombres, on multiplie $e$ fois par $m$ en prenant le reste à chaque étape :

```text
r = 1
répéter e fois : r = (r × m) mod n
```

Les nombres restent toujours plus petits que $n$. C'est la fonction `puissance_mod`. Aucune fonction `pow` n'est utilisée. Une variante par carrés successifs, `puissance_mod_rapide`, donne le même résultat plus vite pour de grandes clés ; elle est proposée en option dans l'interface.

**Fabrication des clés.**

1. Choisir deux nombres premiers distincts $p$ et $q$.
2. Calculer $n = p \times q$ (public).
3. Calculer $\varphi = (p-1)(q-1)$ (secret).
4. Choisir $e$ premier avec $\varphi$ : aucun nombre de 2 à $e$ ne divise à la fois $e$ et $\varphi$ (public).
5. Trouver $d$ tel que $e \times d \bmod \varphi = 1$, en essayant $d = 1, 2, 3, \dots$ (secret).

Clé publique : $(n, e)$. Clé privée : $(n, d)$.

**Exemple.** $p = 5$, $q = 11$, $e = 3$ : $n = 55$, $\varphi = 40$, et $d = 27$ car $3 \times 27 = 81 = 2 \times 40 + 1$.

**Chiffrer et déchiffrer.**

$$c = m^e \bmod n \qquad m = c^d \bmod n$$

Exemple : $m = 9$ donne $c = 9^3 \bmod 55 = 729 \bmod 55 = 14$, et $14^{27} \bmod 55 = 9$.

**Pourquoi cela fonctionne.** Comme $e \cdot d \equiv 1 \pmod{\varphi}$, on a $m^{ed} \equiv m \pmod n$ (théorème d'Euler). Déchiffrer annule donc chiffrer.

**Pourquoi c'est sûr.** Un attaquant connaît $n$, $e$ et $c$. Pour obtenir $d$ il lui faut $\varphi$, donc $p$ et $q$, donc il doit factoriser $n$. Avec $n = 55$ c'est immédiat ; avec un $n$ de 2048 bits (617 chiffres) c'est irréalisable.

**Casse du jouet (`factoriser`, `retrouver_cle_privee`).** On teste les diviseurs 2, 3, 4, … jusqu'à $\sqrt{n}$ pour trouver $p$, on en déduit $q = n/p$, $\varphi$, puis $d$, et on déchiffre.

**Conventions pour les mots.** A = 0, …, Z = 25, chaque lettre est chiffrée seule, il faut $n > 25$. Pour le texte libre, chaque octet UTF-8 (0 à 255) est chiffré seul, il faut $n > 255$.

**Limite pédagogique.** Chiffrer chaque lettre séparément revient à une substitution monoalphabétique sur 26 valeurs : une analyse de fréquences la casse sans la clé. Le vrai RSA chiffre des blocs avec un remplissage (OAEP) et, en pratique, ne transporte que la clé d'un chiffrement symétrique (chiffrement hybride, comme HTTPS).

### 5.8 SHA-256 (`utils/hashing.py`)

**Principe.** Une fonction de hachage transforme une donnée de n'importe quelle taille en une empreinte de taille fixe : 256 bits, soit 64 caractères hexadécimaux.

**Propriétés.**

| Propriété | Signification |
|---|---|
| Déterministe | même entrée, même empreinte, partout |
| Taille fixe | un mot ou un film donnent 64 caractères |
| Sens unique | impossible de retrouver la donnée à partir de l'empreinte |
| Avalanche | un caractère changé modifie environ la moitié des bits |
| Sans collision | personne ne sait fabriquer deux entrées de même empreinte |

**Hacher n'est pas chiffrer** : il n'y a pas de clé et on ne revient pas en arrière.

**Fonctions réalisées** avec `hashlib` : empreinte d'un texte, d'un fichier (lu par blocs de 64 Ko, donc sans le charger en mémoire) et comparaison de deux fichiers. Deux fichiers ont la même empreinte s'ils sont identiques, et des empreintes différentes si un seul octet a changé.

**Audit de mot de passe.** Un site ne stocke que l'empreinte du mot de passe. Pour un mot de 4 lettres majuscules, on essaie AAAA, AAAB, …, ZZZZ, soit $26^4 = 456\,976$ essais, et on garde celui dont l'empreinte est identique. Cela montre qu'un mot de passe court reste fragile même haché. En pratique on ajoute un **sel** (valeur aléatoire propre à chaque utilisateur) et on utilise une fonction lente.

### 5.9 Le principe de Kerckhoffs

Dans tout le projet, les algorithmes sont publics et seules les clés sont secrètes. Cacher un algorithme ne protège pas ; ce qui protège, c'est la taille de l'espace des clés et la qualité du secret.

---

## 6. Travail réalisé dans chaque TP

### TP1 · Chiffrements classiques et message à trois couches

**Réalisé.** César (chiffrer, déchiffrer, force brute sur 25 clés), substitution (clé de 26 lettres), transposition par colonnes (mot-clé, complétion par X), le tout testé sur les exemples de l'énoncé :

| Test | Résultat attendu |
|---|---|
| César, k = 3, `BONJOUR` | `ERQMRXU` |
| Substitution `QWERTYUIOPASDFGHJKLZXCVBNM`, `ATTAQUE` | `QZZQJXT` |
| Transposition `PORTE`, `RENDEZVOUSAMIDI` | `ESIEVMRZANOIDUD` |

**Challenge (binôme 33).** Message intercepté `RLQLOLCLZSQB`, chiffré dans l'ordre : substitution (clé `QVKUHWSFERBGJACTPONLDMIZXY`), transposition (mot-clé `ORANGE`), César (clé inconnue).

*Méthode.* On retire les couches dans l'ordre inverse : d'abord César, puis transposition, puis substitution. Comme la clé César est inconnue, on teste les 25 clés en appliquant à chaque fois les deux autres retraits, et on garde le seul résultat lisible. La clé est **k = 14** et le texte obtenu commence par **TOURNOIS** (suivi de lettres de remplissage). Dans l'interface, la page *Chaînage de couches* fait exactement ce calcul ; en script : `challenges/tp1_challenge.py`.

### TP2 · Vigenère et son casseur

**Réalisé.** Module Vigenère avec ses conventions et casseur automatique, testés sur :

| Test | Résultat attendu |
|---|---|
| Clé `CLE`, `ATTAQUE A L'AUBE` | `CEXCBYG L P'CFFG` |
| Clé `TP`, `LA CLE, 14H` | `EP VAX, 14W` |

**Challenge (groupe 33).**

| Question | Méthode | Résultat |
|---|---|---|
| Flag Vigenère | déchiffrer `YQMGGRTK` avec la clé `GEDXRBKP` | `SMJJPQJV` |
| Flag casseur | casseur avec L = 8 sur le texte de 450 à 550 mots | clé `LEMPCBVA` ; le texte déchiffré est lisible |
| Bonus, longueur inconnue | indice de coïncidence et essai de L = 2 à 10 | clé `JABC` (longueur 4) |

Script : `challenges/tp2_challenge.py`.

### TP3 · RSA jouet et empreintes SHA-256

**Réalisé.** RSA à la main (clés, puissance modulaire, chiffrement, déchiffrement, casse par factorisation) et SHA-256 avec `hashlib`. Exemples de l'énoncé vérifiés :

| Test | Résultat attendu |
|---|---|
| $p=5, q=11, e=3$ | $n=55$, $\varphi=40$, $d=27$ |
| chiffrer 9, déchiffrer 14 | 14, puis 9 |
| chiffrer `BSD` (n = 55, e = 3) | `1 2 27` |
| $p=61, q=53, e=17$ | $n=3233$, $d=2753$ |
| chiffrer 65 | 2790 |
| SHA-256 de `abc` | `ba7816bf…0015ad` |
| SHA-256 du texte vide | `e3b0c442…52b855` |
| SHA-256 de `BSD` | `49d9777d…266d93` |

**Challenge (groupe 33).**

| Question | Méthode | Résultat |
|---|---|---|
| Flag RSA | clé privée $(n, d) = (11623, 9391)$, déchiffrement lettre par lettre | `VGSGXKTX` |
| Flag casse RSA | clé publique $(27331, 23)$ : $n = 151 \times 181$, $\varphi = 27000$, $d = 14087$, déchiffrement | `USEDFKWT` |
| Bonus mot de passe | recherche de AAAA à ZZZZ sur l'empreinte donnée | `RQYK` |

Sortie complète : `docs/tp3_challenge_output.txt`. Script : `challenges/tp3_challenge.py`.

---

## 7. Tests

`python -m unittest discover -v` exécute 43 tests : exemples de chaque énoncé, normalisation (accents, Œ, minuscules), clés invalides, casseur Vigenère, casse RSA, comparaison de fichiers et recherche de mot de passe.

---

## 8. Limites et bonnes pratiques

- Les chiffrements classiques (César, substitution, transposition, Vigenère) sont cassables et ne protègent rien en pratique ; ils servent à comprendre.
- Le RSA du projet utilise de petits nombres et un chiffrement lettre par lettre : c'est un jouet pédagogique. En production, on utilise une bibliothèque reconnue, des clés d'au moins 2048 bits et un remplissage OAEP. Règle n° 1 du cours : on ne code jamais soi-même un algorithme de production.
- La sécurité repose sur la clé : une clé écrite dans le code publié, un mot de passe faible ou une clé réutilisée ruinent le meilleur algorithme.
- Pour stocker des mots de passe : hacher avec un sel et une fonction lente, jamais en clair.
