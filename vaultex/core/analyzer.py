"""
Vaultex — core/analyzer.py
Analyse la force d'un mot de passe : entropie, score, patterns, brute force.
"""

import re
import math
from dataclasses import dataclass, field
from typing import List, Tuple


# ─── Données de référence ────────────────────────────────────────────────────

COMMON_PASSWORDS = {
    "password", "123456", "qwerty", "abc123", "letmein", "monkey",
    "1234567890", "password1", "iloveyou", "admin", "welcome", "login",
    "pass", "master", "hello", "dragon", "baseball", "sunshine",
    "princess", "shadow", "superman", "michael", "football", "azerty",
    "motdepasse", "soleil", "bonjour", "france", "paris"
}

KEYBOARD_SEQUENCES = [
    "qwerty", "qwertyuiop", "azerty", "azertyuiop",
    "asdfgh", "asdfghjkl", "zxcvbn", "1234567890",
    "0987654321", "abcdefg"
]

CRACK_SPEEDS = {
    "Online (10 req/s)":        10,
    "Online rapide (1k/s)":     1_000,
    "Offline MD5 (10G/s)":      10_000_000_000,
    "GPU cluster bcrypt (1k/s)":1_000,
    "GPU cluster SHA256 (1T/s)":1_000_000_000_000,
}


# ─── Dataclass résultat ───────────────────────────────────────────────────────

@dataclass
class AnalysisResult:
    score:              int             = 0
    strength:           str             = "Vide"
    color:              str             = "#6B7A99"
    entropy:            float           = 0.0
    charset_size:       int             = 0
    length:             int             = 0
    brute_force_times:  dict            = field(default_factory=dict)
    feedback:           List[str]       = field(default_factory=list)
    feedback_types:     List[str]       = field(default_factory=list)  # "good" | "warn" | "bad"
    patterns_found:     List[str]       = field(default_factory=list)


# ─── Analyseur principal ──────────────────────────────────────────────────────

class PasswordAnalyzer:
    """
    Analyse complète d'un mot de passe :
    - Taille du charset utilisé
    - Entropie Shannon
    - Détection de patterns faibles
    - Score global 0-100
    - Estimation du temps de brute force
    """

    def analyze(self, password: str) -> AnalysisResult:
        if not password:
            return AnalysisResult()

        charset  = self._charset_size(password)
        entropy  = self._entropy(password, charset)
        patterns = self._detect_patterns(password)
        score    = self._score(password, entropy, patterns)
        strength, color = self._label(score)
        feedback, fb_types = self._feedback(password, patterns)
        bf_times = self._brute_force_times(password, charset)

        return AnalysisResult(
            score=score,
            strength=strength,
            color=color,
            entropy=round(entropy, 1),
            charset_size=charset,
            length=len(password),
            brute_force_times=bf_times,
            feedback=feedback,
            feedback_types=fb_types,
            patterns_found=patterns,
        )

    # ── Charset ──────────────────────────────────────────────────────────────

    def _charset_size(self, pw: str) -> int:
        size = 0
        if re.search(r'[a-z]', pw):   size += 26
        if re.search(r'[A-Z]', pw):   size += 26
        if re.search(r'[0-9]', pw):   size += 10
        if re.search(r'[^a-zA-Z0-9]', pw): size += 32
        return max(size, 1)

    # ── Entropie ──────────────────────────────────────────────────────────────

    def _entropy(self, pw: str, charset: int) -> float:
        if charset <= 1:
            return 0.0
        return len(pw) * math.log2(charset)

    # ── Détection patterns ────────────────────────────────────────────────────

    def _detect_patterns(self, pw: str) -> List[str]:
        found = []
        lower = pw.lower()

        if lower in COMMON_PASSWORDS:
            found.append("mot de passe très courant")
        elif any(c in lower for c in COMMON_PASSWORDS):
            found.append("contient un mot courant")

        for seq in KEYBOARD_SEQUENCES:
            if seq in lower:
                found.append("séquence clavier")
                break

        if re.search(r'(.)\1{2,}', pw):
            found.append("répétition de caractères")

        if re.search(r'(012|123|234|345|456|567|678|789|890)', pw):
            found.append("séquence numérique")

        if re.search(r'(abc|bcd|cde|def|efg|fgh|ghi|hij)', lower):
            found.append("séquence alphabétique")

        if re.search(r'(19|20)\d{2}', pw):
            found.append("année détectée")

        if len(pw) > 0 and len(set(pw)) / len(pw) < 0.4:
            found.append("faible diversité de caractères")

        return found

    # ── Score global ──────────────────────────────────────────────────────────

    def _score(self, pw: str, entropy: float, patterns: List[str]) -> int:
        score = 0

        # Entropie (0–40 pts)
        if   entropy >= 100: score += 40
        elif entropy >= 80:  score += 35
        elif entropy >= 60:  score += 25
        elif entropy >= 40:  score += 15
        elif entropy >= 20:  score += 8
        else:                score += max(0, int(entropy / 4))

        # Longueur (0–20 pts)
        l = len(pw)
        if   l >= 24: score += 20
        elif l >= 18: score += 17
        elif l >= 14: score += 14
        elif l >= 12: score += 11
        elif l >= 8:  score += 7
        else:         score += max(0, (l - 3) * 2)

        # Diversité (0–20 pts)
        if re.search(r'[a-z]', pw):          score += 5
        if re.search(r'[A-Z]', pw):          score += 5
        if re.search(r'[0-9]', pw):          score += 5
        if re.search(r'[^a-zA-Z0-9]', pw):  score += 5

        # Unicité (0–20 pts)
        unique_ratio = len(set(pw)) / len(pw) if pw else 0
        score += int(unique_ratio * 20)

        # Pénalités
        score -= len(patterns) * 8

        return max(0, min(100, score))

    # ── Label force ───────────────────────────────────────────────────────────

    def _label(self, score: int) -> Tuple[str, str]:
        if   score >= 80: return "Très fort",   "#00D9A3"
        elif score >= 60: return "Fort",         "#639922"
        elif score >= 40: return "Moyen",        "#EF9F27"
        elif score >= 20: return "Faible",       "#E24B4A"
        else:             return "Très faible",  "#A32D2D"

    # ── Feedback utilisateur ──────────────────────────────────────────────────

    def _feedback(self, pw: str, patterns: List[str]) -> Tuple[List[str], List[str]]:
        msgs, types = [], []

        def add(msg, kind):
            msgs.append(msg)
            types.append(kind)

        if not pw:
            return msgs, types

        if len(pw) < 8:
            add("Trop court — minimum 12 caractères recommandé", "bad")
        elif len(pw) < 12:
            add("Longueur acceptable — 16+ caractères conseillé", "warn")
        else:
            add(f"Bonne longueur ({len(pw)} caractères)", "good")

        if not re.search(r'[A-Z]', pw):
            add("Ajouter au moins une majuscule", "warn")
        if not re.search(r'[0-9]', pw):
            add("Ajouter des chiffres", "warn")
        if not re.search(r'[^a-zA-Z0-9]', pw):
            add("Ajouter des caractères spéciaux (!@#$...)", "warn")

        if re.search(r'[a-z]', pw) and re.search(r'[A-Z]', pw) and \
           re.search(r'[0-9]', pw) and re.search(r'[^a-zA-Z0-9]', pw):
            add("Bonne diversité de types de caractères", "good")

        for p in patterns:
            add(f"Éviter : {p}", "bad")

        if not msgs:
            add("Mot de passe excellent !", "good")

        return msgs, types

    # ── Temps brute force ─────────────────────────────────────────────────────

    def _brute_force_times(self, pw: str, charset: int) -> dict:
        combinations = charset ** len(pw)
        result = {}
        for label, speed in CRACK_SPEEDS.items():
            seconds = combinations / speed / 2  # cas moyen
            result[label] = self._fmt_time(seconds)
        return result

    def _fmt_time(self, seconds: float) -> str:
        if seconds < 1:              return "< 1 seconde"
        if seconds < 60:             return f"{seconds:.0f} sec"
        if seconds < 3_600:          return f"{seconds/60:.0f} min"
        if seconds < 86_400:         return f"{seconds/3600:.1f} heures"
        if seconds < 86_400*365:     return f"{seconds/86400:.0f} jours"
        years = seconds / (86_400 * 365.25)
        if years < 1_000:            return f"{years:.0f} ans"
        if years < 1_000_000:        return f"{years/1_000:.1f}K ans"
        if years < 1_000_000_000:    return f"{years/1_000_000:.1f}M ans"
        return                              f"{years/1_000_000_000:.1f}Md ans"
