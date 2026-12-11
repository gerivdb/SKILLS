#!/usr/bin/env python3
"""
dax_loop_diff_tool.py — Diff entre deux tours consécutifs pour détecter stagnation.
Usage : python dax_loop_diff_tool.py <dom1_file> <dom2_file>
Code de retour : 0 = identique (stagnation), 1 = différent (progression)
"""

import sys


def main():
    if len(sys.argv) < 3:
        print("Usage: python dax_loop_diff_tool.py <dom1_file> <dom2_file>")
        return 1
    f1 = sys.argv[1]
    f2 = sys.argv[2]
    try:
        with open(f1, encoding='utf-8') as f:
            content1 = f.read()
        with open(f2, encoding='utf-8') as f:
            content2 = f.read()
    except FileNotFoundError as e:
        print(f"ERREUR: fichier introuvable: {e}")
        return 1
    if content1 == content2:
        print("STAGNATION: les deux tours sont identiques (boucle statique)")
        return 0
    else:
        print("PROGRESSION: les deux tours diffèrent")
        return 1


if __name__ == "__main__":
    exit(main())
