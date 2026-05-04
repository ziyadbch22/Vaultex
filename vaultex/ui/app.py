"""
Vaultex — ui/app.py
Interface graphique principale (CustomTkinter, dark mode).
"""

import tkinter as tk
import sys
import os

import customtkinter as ctk

# Résolution chemin pour import core depuis ui/
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.analyzer  import PasswordAnalyzer
from core.generator import PasswordGenerator


# ─── Palette Vaultex ─────────────────────────────────────────────────────────

C = {
    "bg_main":    "#0A0E1A",
    "bg_surface": "#0D1320",
    "bg_card":    "#111827",
    "bg_input":   "#0F1829",
    "border":     "#1E2D4A",
    "border_hi":  "#2A4070",
    "blue":       "#378ADD",
    "blue_dark":  "#185FA5",
    "green":      "#00D9A3",
    "red":        "#E24B4A",
    "amber":      "#EF9F27",
    "text":       "#E8EAF0",
    "muted":      "#6B7A99",
    "dim":        "#3A4A6B",
}

FONT_MONO = "Courier New"
FONT_SANS = "Helvetica"


# ─── Application principale ───────────────────────────────────────────────────

class VaultexApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.analyzer  = PasswordAnalyzer()
        self.generator = PasswordGenerator()

        # ── Fenêtre ──────────────────────────────────────────────────────────
        ctk.set_appearance_mode("dark")
        self.title("Vaultex — Password Intelligence")
        self.geometry("980x680")
        self.minsize(860, 580)
        self.configure(fg_color=C["bg_main"])

        # ── Layout racine ────────────────────────────────────────────────────
        self._build_header()
        self._build_body()
        self._build_footer()

        # Premier rendu à vide
        self._refresh_analysis("")


    # ═══════════════════════════════════════════════════════════════════════════
    #  HEADER
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_header(self):
        bar = ctk.CTkFrame(self, fg_color=C["bg_surface"], corner_radius=0, height=56)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        # Logo
        logo = ctk.CTkFrame(bar, fg_color="transparent")
        logo.pack(side="left", padx=24)

        ctk.CTkLabel(
            logo, text="⬡ ",
            font=ctk.CTkFont(size=20),
            text_color=C["blue"]
        ).pack(side="left")

        ctk.CTkLabel(
            logo, text="Vault",
            font=ctk.CTkFont(FONT_SANS, 18, "bold"),
            text_color=C["text"]
        ).pack(side="left")

        ctk.CTkLabel(
            logo, text="ex",
            font=ctk.CTkFont(FONT_SANS, 18, "bold"),
            text_color=C["blue"]
        ).pack(side="left")

        ctk.CTkLabel(
            logo, text="  PASSWORD INTELLIGENCE",
            font=ctk.CTkFont(size=9),
            text_color=C["muted"]
        ).pack(side="left", pady=20)

        ctk.CTkLabel(
            bar, text="v1.0.0",
            font=ctk.CTkFont(size=10),
            text_color=C["dim"]
        ).pack(side="right", padx=24)


    # ═══════════════════════════════════════════════════════════════════════════
    #  BODY
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_body(self):
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=16)

        # Colonne gauche (analyse)
        left = ctk.CTkFrame(body, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=(0, 10))

        self._build_input_card(left)
        self._build_score_card(left)
        self._build_feedback_card(left)

        # Colonne droite (brute force + générateur)
        right = ctk.CTkFrame(body, fg_color="transparent", width=310)
        right.pack(side="right", fill="both")
        right.pack_propagate(False)

        self._build_bruteforce_card(right)
        self._build_generator_card(right)


    # ─── Carte saisie ────────────────────────────────────────────────────────

    def _build_input_card(self, parent):
        card = self._card(parent, pady_bottom=12)

        ctk.CTkLabel(
            card, text="Analyser un mot de passe",
            font=ctk.CTkFont(size=12), text_color=C["muted"]
        ).pack(anchor="w", padx=16, pady=(12, 6))

        # Zone saisie
        input_bg = ctk.CTkFrame(card, fg_color=C["bg_input"], corner_radius=8,
                                border_width=1, border_color=C["border"])
        input_bg.pack(fill="x", padx=14, pady=(0, 4))

        self._showing = False
        self._pw_var  = tk.StringVar()
        self._pw_var.trace_add("write", lambda *_: self._on_type())

        self._pw_entry = ctk.CTkEntry(
            input_bg,
            textvariable=self._pw_var,
            placeholder_text="Entrez votre mot de passe...",
            font=ctk.CTkFont(FONT_MONO, 13),
            fg_color="transparent",
            border_width=0,
            text_color=C["text"],
            placeholder_text_color=C["dim"],
            show="●",
            height=42,
        )
        self._pw_entry.pack(side="left", fill="x", expand=True, padx=(12, 0))
        self._pw_entry.focus()

        eye_btn = ctk.CTkButton(
            input_bg, text="👁", width=38, height=38,
            fg_color="transparent", hover_color=C["bg_card"],
            text_color=C["muted"], font=ctk.CTkFont(size=14),
            command=self._toggle_show,
        )
        eye_btn.pack(side="right", padx=4)

        clear_btn = ctk.CTkButton(
            input_bg, text="✕", width=30, height=38,
            fg_color="transparent", hover_color=C["bg_card"],
            text_color=C["dim"], font=ctk.CTkFont(size=12),
            command=lambda: self._pw_var.set(""),
        )
        clear_btn.pack(side="right")

        # Barre de force
        bar_row = ctk.CTkFrame(card, fg_color="transparent")
        bar_row.pack(fill="x", padx=14, pady=(6, 12))

        self._strength_lbl = ctk.CTkLabel(
            bar_row, text="—",
            font=ctk.CTkFont(FONT_MONO, 11, "bold"),
            text_color=C["muted"], width=70, anchor="e"
        )
        self._strength_lbl.pack(side="right")

        self._bar = ctk.CTkProgressBar(
            bar_row, height=5, corner_radius=3,
            fg_color=C["bg_surface"],
            progress_color=C["blue"],
        )
        self._bar.set(0)
        self._bar.pack(side="left", fill="x", expand=True, padx=(0, 10))


    # ─── Carte score ─────────────────────────────────────────────────────────

    def _build_score_card(self, parent):
        card = self._card(parent, pady_bottom=12)

        row = ctk.CTkFrame(card, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=14)

        # Score principal
        self._score_val = ctk.CTkLabel(
            row, text="—",
            font=ctk.CTkFont(FONT_MONO, 44, "bold"),
            text_color=C["blue"]
        )
        self._score_val.pack(side="left")

        ctk.CTkLabel(
            row, text=" /100",
            font=ctk.CTkFont(size=14),
            text_color=C["muted"]
        ).pack(side="left", anchor="s", pady=16)

        # Stats complémentaires
        stats = ctk.CTkFrame(row, fg_color="transparent")
        stats.pack(side="right")

        self._entropy_lbl = self._stat_label(stats, "Entropie :", "—")
        self._charset_lbl = self._stat_label(stats, "Charset  :", "—")
        self._length_lbl  = self._stat_label(stats, "Longueur :", "—")


    # ─── Carte feedback ───────────────────────────────────────────────────────

    def _build_feedback_card(self, parent):
        card = self._card(parent, expand=True)

        ctk.CTkLabel(
            card, text="Recommandations",
            font=ctk.CTkFont(size=12), text_color=C["muted"]
        ).pack(anchor="w", padx=16, pady=(12, 6))

        self._fb_frame = ctk.CTkScrollableFrame(
            card, fg_color="transparent",
            scrollbar_button_color=C["border"],
            scrollbar_button_hover_color=C["border_hi"],
        )
        self._fb_frame.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self._fb_widgets = []


    # ─── Carte brute force ────────────────────────────────────────────────────

    def _build_bruteforce_card(self, parent):
        card = self._card(parent, pady_bottom=12)

        ctk.CTkLabel(
            card, text="Temps de brute force estimé",
            font=ctk.CTkFont(size=12), text_color=C["muted"]
        ).pack(anchor="w", padx=16, pady=(12, 8))

        self._bf_rows = {}
        bf_inner = ctk.CTkFrame(card, fg_color="transparent")
        bf_inner.pack(fill="x", padx=14, pady=(0, 14))

        scenarios = [
            "Online (10 req/s)",
            "Online rapide (1k/s)",
            "Offline MD5 (10G/s)",
            "GPU cluster bcrypt (1k/s)",
            "GPU cluster SHA256 (1T/s)",
        ]

        for s in scenarios:
            row = ctk.CTkFrame(bf_inner, fg_color="transparent")
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row, text=s,
                font=ctk.CTkFont(size=10),
                text_color=C["muted"], anchor="w"
            ).pack(side="left")

            lbl = ctk.CTkLabel(
                row, text="—",
                font=ctk.CTkFont(FONT_MONO, 10, "bold"),
                text_color=C["dim"], anchor="e"
            )
            lbl.pack(side="right")
            self._bf_rows[s] = lbl


    # ─── Carte générateur ─────────────────────────────────────────────────────

    def _build_generator_card(self, parent):
        card = self._card(parent, expand=True)

        hdr = ctk.CTkFrame(card, fg_color="transparent")
        hdr.pack(fill="x", padx=14, pady=(12, 6))

        ctk.CTkLabel(
            hdr, text="Alternatives sécurisées",
            font=ctk.CTkFont(size=12), text_color=C["muted"]
        ).pack(side="left")

        ctk.CTkButton(
            hdr, text="↺  Générer", width=95, height=26,
            fg_color=C["blue"], hover_color=C["blue_dark"],
            text_color="white", font=ctk.CTkFont(size=11),
            corner_radius=6, command=self._regen,
        ).pack(side="right")

        self._alt_frame = ctk.CTkScrollableFrame(
            card, fg_color="transparent",
            scrollbar_button_color=C["border"],
            scrollbar_button_hover_color=C["border_hi"],
        )
        self._alt_frame.pack(fill="both", expand=True, padx=10, pady=(0, 12))

        self._regen()


    # ═══════════════════════════════════════════════════════════════════════════
    #  FOOTER
    # ═══════════════════════════════════════════════════════════════════════════

    def _build_footer(self):
        bar = ctk.CTkFrame(self, fg_color=C["bg_surface"], corner_radius=0, height=28)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self._status_lbl = ctk.CTkLabel(
            bar, text="Prêt",
            font=ctk.CTkFont(size=10), text_color=C["dim"]
        )
        self._status_lbl.pack(side="left", padx=16)

        ctk.CTkLabel(
            bar, text="Vaultex — Password Intelligence  ·  Aucune donnée transmise",
            font=ctk.CTkFont(size=10), text_color=C["dim"]
        ).pack(side="right", padx=16)


    # ═══════════════════════════════════════════════════════════════════════════
    #  LOGIQUE
    # ═══════════════════════════════════════════════════════════════════════════

    def _on_type(self):
        pw = self._pw_var.get()
        self._refresh_analysis(pw)

    def _refresh_analysis(self, pw: str):
        result = self.analyzer.analyze(pw)

        # Barre + force
        self._bar.set(result.score / 100)
        self._bar.configure(progress_color=result.color)
        self._strength_lbl.configure(text=result.strength, text_color=result.color)

        # Score
        self._score_val.configure(
            text=str(result.score) if pw else "—",
            text_color=result.color
        )

        # Stats
        self._entropy_lbl[1].configure(
            text=f"{result.entropy} bits" if pw else "—"
        )
        self._charset_lbl[1].configure(
            text=f"{result.charset_size} chars" if pw else "—"
        )
        self._length_lbl[1].configure(
            text=f"{result.length} chars" if pw else "—"
        )

        # Brute force
        for s, lbl in self._bf_rows.items():
            time_str = result.brute_force_times.get(s, "—") if pw else "—"
            color    = self._bf_color(time_str)
            lbl.configure(text=time_str, text_color=color)

        # Feedback
        for w in self._fb_widgets:
            w.destroy()
        self._fb_widgets.clear()

        for msg, kind in zip(result.feedback, result.feedback_types):
            icon  = "✓" if kind == "good" else ("→" if kind == "warn" else "✗")
            color = C["green"] if kind == "good" else (C["amber"] if kind == "warn" else C["red"])

            row = ctk.CTkFrame(self._fb_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row, text=icon,
                font=ctk.CTkFont(FONT_MONO, 11),
                text_color=color, width=18, anchor="w"
            ).pack(side="left")

            ctk.CTkLabel(
                row, text=msg,
                font=ctk.CTkFont(size=11),
                text_color=color, anchor="w", wraplength=340
            ).pack(side="left", fill="x")

            self._fb_widgets.append(row)

        # Patterns
        if result.patterns_found and pw:
            self._status_lbl.configure(
                text=f"⚠ Patterns détectés : {', '.join(result.patterns_found)}"
            )
        else:
            self._status_lbl.configure(text="Prêt" if not pw else "Analyse terminée")

    def _regen(self):
        for w in self._alt_frame.winfo_children():
            w.destroy()

        for label, pw in self.generator.generate_alternatives():
            self._alt_tile(label, pw)

    def _alt_tile(self, label: str, pw: str):
        tile = ctk.CTkFrame(
            self._alt_frame,
            fg_color=C["bg_surface"], corner_radius=8,
            border_width=1, border_color=C["border"]
        )
        tile.pack(fill="x", pady=4)

        ctk.CTkLabel(
            tile, text=label,
            font=ctk.CTkFont(size=10), text_color=C["muted"]
        ).pack(anchor="w", padx=10, pady=(7, 2))

        inner = ctk.CTkFrame(tile, fg_color="transparent")
        inner.pack(fill="x", padx=10, pady=(0, 7))

        pw_lbl = ctk.CTkLabel(
            inner, text=pw,
            font=ctk.CTkFont(FONT_MONO, 10),
            text_color=C["green"], anchor="w", wraplength=200, justify="left"
        )
        pw_lbl.pack(side="left", fill="x", expand=True)

        # Bouton copier
        copy_btn = ctk.CTkButton(
            inner, text="⎘", width=28, height=24,
            fg_color="transparent", hover_color=C["bg_card"],
            text_color=C["muted"], font=ctk.CTkFont(size=13),
            command=lambda p=pw: self._copy(p)
        )
        copy_btn.pack(side="right")

        # Clic → charge dans l'analyseur
        for w in (tile, pw_lbl):
            w.bind("<Button-1>", lambda e, p=pw: self._load_password(p))

    def _copy(self, text: str):
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        self._status_lbl.configure(text="✓  Mot de passe copié dans le presse-papiers")
        self.after(3000, lambda: self._status_lbl.configure(text="Prêt"))

    def _load_password(self, pw: str):
        self._pw_var.set(pw)
        self._pw_entry.focus()

    def _toggle_show(self):
        self._showing = not self._showing
        self._pw_entry.configure(show="" if self._showing else "●")


    # ═══════════════════════════════════════════════════════════════════════════
    #  HELPERS
    # ═══════════════════════════════════════════════════════════════════════════

    def _card(self, parent, expand=False, pady_bottom=0):
        """Crée un container carte Vaultex."""
        frame = ctk.CTkFrame(
            parent, fg_color=C["bg_card"],
            corner_radius=10, border_width=1, border_color=C["border"]
        )
        frame.pack(
            fill="both" if expand else "x",
            expand=expand,
            pady=(0, pady_bottom)
        )
        return frame

    def _stat_label(self, parent, key: str, val: str):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=1)
        ctk.CTkLabel(
            row, text=key,
            font=ctk.CTkFont(FONT_MONO, 10),
            text_color=C["dim"], width=68, anchor="e"
        ).pack(side="left")
        val_lbl = ctk.CTkLabel(
            row, text=val,
            font=ctk.CTkFont(FONT_MONO, 10, "bold"),
            text_color=C["muted"], anchor="w"
        )
        val_lbl.pack(side="left", padx=4)
        return (row, val_lbl)

    def _bf_color(self, t: str) -> str:
        if t in ("—", "< 1 seconde") or "sec" in t or "min" in t:
            return C["red"]
        if "heure" in t or "jour" in t:
            return C["amber"]
        # ans
        try:
            parts = t.split()
            val   = float(parts[0])
            unit  = parts[1] if len(parts) > 1 else ""
            if "K" in unit or "M" in unit or "Md" in unit:
                return C["green"]
            if val < 50:
                return C["amber"]
            return C["green"]
        except Exception:
            return C["green"]
