#!/usr/bin/env python3
"""Tableau d'amortissement lineaire prorata temporis, calcule en mois.

Usage: amortissement.py MISE_EN_SERVICE(AAAA-MM-JJ) DUREE_MOIS MONTANT  (DUREE_MOIS peut etre fractionnaire) [--cloture MM-JJ]

Convention : annee de 12 mois de 30 jours (30/360). Chaque exercice complet
a donc exactement la meme dotation (12/DUREE_MOIS du montant), annees
bissextiles ou non. Le calcul est fait pour 1 EUR (fractions exactes), puis
MONTANT sert de facteur d'echelle. Arrondi au centime sur le CUMUL : la somme
des dotations est exactement le montant. Chaque dotation est datee de la
cloture de l'exercice.
"""
import argparse
from datetime import date, timedelta
from fractions import Fraction

def pos(d):
    """Numero de jour sur une base 360 jours (mois de 30 jours)."""
    return d.year * 360 + (d.month - 1) * 30 + min(d.day, 30)

def cloture_apres(d, mm, jj):
    """Premiere date de cloture >= d."""
    c = date(d.year, mm, jj)
    return c if c >= d else date(d.year + 1, mm, jj)

def table(start, mois, montant, mm=12, jj=31):
    mois = Fraction(mois)
    t0, total = pos(start), mois * 30
    end = t0 + total                              # fin exclue
    lignes, cur, c = [], t0, cloture_apres(start, mm, jj)
    cum_exact = cum_arr = Fraction(0)
    while cur < end:
        fin = min(pos(c + timedelta(days=1)), end)  # cloture incluse
        part = Fraction(fin - cur, total)           # part de 1 EUR
        cum_exact += part
        nouv = Fraction(round(cum_exact * Fraction(montant) * 100), 100)
        lignes.append((c, fin - cur, part, nouv - cum_arr, nouv))
        cum_arr, cur, c = nouv, fin, date(c.year + 1, mm, jj)
    assert cum_exact == 1
    return lignes

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("service"); p.add_argument("mois", help="duree en mois (fractions admises, ex. 55,27)"); p.add_argument("montant")
    p.add_argument("--cloture", default="12-31", help="MM-JJ, fin d'exercice (lue dans OpenERP)")
    a = p.parse_args()
    mm, jj = map(int, a.cloture.split("-"))
    m = Fraction(a.montant.replace(",", "."))
    mois = Fraction(a.mois.replace(",", "."))
    print("cloture;jours360;pour_1_EUR;dotation;cumul;VNC")
    for c, j, part, dot, cum in table(date.fromisoformat(a.service), mois, m, mm, jj):
        print(f"{c};{float(j):g};{float(part):.6f};{float(dot):.2f};{float(cum):.2f};{float(m - cum):.2f}")
