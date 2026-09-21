# ⬡ Vaultex — Password Intelligence

> Application Python de cybersécurité — analyse de force, estimation brute force, génération de mots de passe sécurisés.

---

## Fonctionnalités

| Fonctionnalité | Description |
|---|---|
| **Analyse en temps réel** | Score 0–100, force, entropie, taille du charset |
| **Détection de patterns** | Séquences clavier, mots communs, répétitions, années |
| **Estimation brute force** | 5 scénarios d'attaque (online, offline MD5, GPU cluster) |
| **Recommandations** | Feedback clair avec icônes ✓ → ✗ |
| **Générateur** | 4 types : aléatoire fort, long, passphrase, mémorisable |
| **Copier/Charger** | Un clic pour copier ou analyser une alternative |

---

## Captures d'écran

> *(À ajouter : 2-3 captures de l'interface — écran d'analyse, écran de génération. Glisse les images dans le repo et référence-les ici avec `![Analyse](chemin/vers/image.png)`)*

---

## Installation

### Prérequis
- Python 3.10+
- pip

### Installation rapide

```bash
# Cloner ou décompresser le projet
cd vaultex

# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
python main.py
```

> La première fois, `main.py` installe automatiquement `customtkinter` si absent.

---

## Structure du projet

```
vaultex/
├── main.py               # Point d'entrée
├── requirements.txt
├── README.md
├── core/
│   ├── __init__.py
│   ├── analyzer.py       # Logique d'analyse (entropie, score, patterns)
│   └── generator.py      # Génération de mots de passe sécurisés
└── ui/
    ├── __init__.py
    └── app.py            # Interface graphique CustomTkinter
```

---

## Architecture

```
main.py
   └── VaultexApp (ui/app.py)
         ├── PasswordAnalyzer (core/analyzer.py)
         │     ├── _charset_size()      → taille du charset
         │     ├── _entropy()           → entropie de Shannon
         │     ├── _detect_patterns()   → patterns faibles
         │     ├── _score()             → score global 0-100
         │     └── _brute_force_times() → estimation temps
         └── PasswordGenerator (core/generator.py)
               ├── generate_random()      → aléatoire pur
               ├── generate_passphrase()  → 4 mots + chiffre
               └── generate_memorable()  → hybride mémorisable
```

---

## Calculs techniques

### Entropie
```
E = L × log₂(N)
```
où `L` = longueur du mot de passe, `N` = taille du charset utilisé.

### Temps de brute force (cas moyen)
```
T = (N^L) / (2 × vitesse_attaque)
```

### Scénarios d'attaque simulés
| Scénario | Vitesse |
|---|---|
| Online (10 req/s) | 10 hash/s |
| Online rapide | 1 000 hash/s |
| Offline MD5 | 10 000 000 000 hash/s |
| GPU bcrypt | 1 000 hash/s |
| GPU SHA256 cluster | 1 000 000 000 000 hash/s |

---

## Palette Vaultex

| Rôle | Couleur | Hex |
|---|---|---|
| Fond principal | Noir cyber | `#0A0E1A` |
| Surface | Gris sombre | `#0D1320` |
| Accent principal | Bleu électrique | `#378ADD` |
| Fort / OK | Vert cyber | `#00D9A3` |
| Moyen | Amber | `#EF9F27` |
| Faible | Rouge | `#E24B4A` |

---

## Ce que j'ai appris sur ce projet

- Calculer et appliquer des notions de sécurité concrètes (entropie de Shannon, temps de brute force selon différents scénarios d'attaque réels : online, offline MD5, GPU cluster)
- Utiliser le module `secrets` de Python plutôt que `random` pour toute génération cryptographiquement sûre
- Structurer une application desktop selon le pattern **MVC** avec CustomTkinter
- Détecter des patterns de mots de passe faibles (séquences clavier, mots courants, répétitions) au-delà du simple calcul de longueur/complexité

---

## Notes de développement

- Aucune donnée n'est transmise sur le réseau — tout est local.
- Le générateur utilise `secrets` (cryptographiquement sécurisé), pas `random`.
- Le projet utilise le pattern **MVC** : `core/` = Model, `ui/` = View+Controller.

---
