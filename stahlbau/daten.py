"""Aufgabendaten je Matrikelnummer (Hausuebung bi3 Grundlagen Stahlbau 2026/27, Variante C).

Gleiches System fuer alle Varianten; es aendern sich nur Masse, Lasten und die Stahlsorte von Pos. 2.
referenz: Werte der offiziellen Ergebnistabelle (Stand 08.11.2026), falls vorhanden.
"""

AUFGABEN = {
    "3909852": dict(
        L1=18.30, a=6.80, L2=8.10, xQ=10.00, h=10.60, eB=4.20,
        g1k=7.4, g2k=11.4, qA=2.0, Q2k=75.0, wA=2.40,
        stahl2="S460",
        referenz=None,
    ),
    "3893733": dict(
        L1=16.10, a=6.70, L2=7.40, xQ=10.20, h=10.40, eB=4.70,
        g1k=7.1, g2k=11.4, qA=2.0, Q2k=75.0, wA=2.30,
        stahl2="S420",
        # Ergebnistabelle Zeile 70
        referenz=dict(Mmax=1156, x0=5.358, MB=-1263, V=359, sigv=290, N4=627, eta4=0.88,
                      N3=193, M3=877, Mcr=3346, lcr=103, bdk_y=0.82, bdk_z=0.50),
    ),
}
