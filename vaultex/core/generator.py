"""
Vaultex — core/generator.py
Génère des mots de passe sécurisés : aléatoire, passphrase, mémorisable.
"""

import secrets
import string


# ─── Wordlist interne (aucune dépendance externe) ────────────────────────────

WORDLIST = [
    "azure", "brave", "cloud", "delta", "eagle", "frost", "grove", "harbor",
    "ivory", "jungle", "karma", "lunar", "maple", "noble", "ocean", "prism",
    "quest", "river", "solar", "tiger", "ultra", "valor", "winter", "xenon",
    "zenith", "alpha", "blade", "coral", "dawn", "ember", "forge", "glass",
    "haven", "indigo", "jade", "knoll", "lumen", "mist", "nexus", "orbit",
    "peak", "quartz", "ridge", "storm", "trace", "umbra", "veil", "wave",
    "axis", "brook", "crisp", "dusk", "echo", "flint", "glyph", "haze",
    "iris", "jolt", "keen", "lark", "opal", "rune", "sage", "swift",
    "titan", "vault", "zeal", "cipher", "forge", "proxy", "token", "crypt",
    "delta", "sigma", "omega", "nexus", "atlas", "comet", "flare", "prism",
    "stark", "rapid", "clean", "sharp", "lucid", "vivid", "solid", "prime",
]

SYMBOLS = "!@#$%^&*()-_=+[]{}|;:,.?"


# ─── Générateur ───────────────────────────────────────────────────────────────

class PasswordGenerator:
    """
    Trois stratégies de génération :
    - generate_random()     : entièrement aléatoire, haute entropie
    - generate_passphrase() : mots séparés, plus mémorisable
    - generate_memorable()  : hybride mot+chiffre+symbole
    """

    # ── Aléatoire pur ─────────────────────────────────────────────────────────

    def generate_random(
        self,
        length:     int  = 16,
        uppercase:  bool = True,
        digits:     bool = True,
        symbols:    bool = True,
    ) -> str:
        charset  = string.ascii_lowercase
        required = [secrets.choice(string.ascii_lowercase)]

        if uppercase:
            charset  += string.ascii_uppercase
            required += [secrets.choice(string.ascii_uppercase)]
        if digits:
            charset  += string.digits
            required += [secrets.choice(string.digits)]
        if symbols:
            charset  += SYMBOLS
            required += [secrets.choice(SYMBOLS)]

        filler   = [secrets.choice(charset) for _ in range(length - len(required))]
        password = required + filler
        secrets.SystemRandom().shuffle(password)
        return "".join(password)

    # ── Passphrase ────────────────────────────────────────────────────────────

    def generate_passphrase(
        self,
        word_count: int = 4,
        separator:  str = "-",
    ) -> str:
        words  = [secrets.choice(WORDLIST) for _ in range(word_count)]
        number = str(secrets.randbelow(9999)).zfill(4)
        sym    = secrets.choice(SYMBOLS)
        return separator.join(words) + separator + number + sym

    # ── Mémorisable ───────────────────────────────────────────────────────────

    def generate_memorable(self, length: int = 16) -> str:
        w1  = secrets.choice(WORDLIST).capitalize()
        w2  = secrets.choice(WORDLIST)
        num = str(secrets.randbelow(999)).zfill(3)
        sym = secrets.choice("!@#$%&*")
        pw  = w1 + sym + w2 + num
        # Pad si trop court, tronquer si trop long
        while len(pw) < length:
            pw += secrets.choice(string.ascii_lowercase + string.digits)
        return pw[:length] if len(pw) > length else pw

    # ── Alternatives groupées ─────────────────────────────────────────────────

    def generate_alternatives(self) -> list[tuple[str, str]]:
        """
        Retourne 4 alternatives avec un label descriptif.
        """
        return [
            ("Aléatoire fort (16 c.)",  self.generate_random(16)),
            ("Aléatoire long (20 c.)",  self.generate_random(20)),
            ("Passphrase (4 mots)",     self.generate_passphrase()),
            ("Mémorisable",             self.generate_memorable()),
        ]
