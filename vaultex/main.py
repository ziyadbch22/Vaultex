"""
Vaultex — main.py
Point d'entrée. Vérifie les dépendances et lance l'interface.
"""

import sys
import subprocess


def check_and_install(package: str, import_name: str = None):
    """Installe un package pip si absent."""
    import_name = import_name or package
    try:
        __import__(import_name)
    except ImportError:
        print(f"  → Installation de '{package}'...")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", package, "--quiet"],
            stderr=subprocess.DEVNULL,
        )
        print(f"  ✓ '{package}' installé.")


def main():
    print("╔══════════════════════════════════════╗")
    print("║        Vaultex  — v1.0.0             ║")
    print("║     Password Intelligence Tool       ║")
    print("╚══════════════════════════════════════╝")
    print()

    # Vérification dépendances
    print("Vérification des dépendances...")
    check_and_install("customtkinter")
    print("  ✓ Tout est prêt.\n")

    # Lancement de l'app
    from ui.app import VaultexApp
    app = VaultexApp()
    app.mainloop()


if __name__ == "__main__":
    main()
