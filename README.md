[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25083604.svg)](https://doi.org/10.5281/zenodo.25083604) [![Concept DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25083603.svg)](https://doi.org/10.5281/zenodo.25083603)

C!iE!i — Base-21 Fano-Octonion Quantum Chess & Symmetry Tower (504 -> 168 -> 24 -> 21)

Zero-dependency quantum-topological chess engine and interactive web board built on pure x86-64 assembly (NASM), implementing the symmetry cascade 504 -> 168 -> 24 -> 21 (|PSL(2,8)| -> |PSL(2,7)| -> |S4| -> PG(2,2) Flags) and the involution-like horizon reflection operator !i.

Mathematical Tower Architecture

• 21 (PG(2,2) Flags / Fibonacci F8): 21 (line, point) incident flags of the oriented Fano plane (7 points x 3 incident lines), uniform degree 5 = F5 (2 collinear rays, 2 concurrent vortices, 1 conjugate !i reflection).
• 63 (3 x 21 = F4 x F8): 3-layer Fibonacci 3D projective tower with spiral lifts (±Z) and Möbius jumps.
• 168 (8 x 21 = |PSL(2,7)|): Full 8-layer octonion tower (e0..e7), isomorphic to the automorphism group of the Fano plane and the Klein quartic.
• 504 (3 x 168 = 24 x 21 = |PSL(2,8)|): Triality-extended 3D octonion manifold across three sectors (S0, S1, S2) with global !i horizon reflection (cell_id <-> 503 - cell_id).

Quick Start

bash make PYTHONPATH=. python3 -c 'from ciei.tower504 import FanoTower504Game; g = FanoTower504Game(); print(g.make_move(*g.choose_ai_move()))' open web/index.html 

Dedication

To the memory of my grandpa — Mikhail Vasilyevich Goryunov, a mechanic with absolute pitch, my pedantic romantic, an archive of meaning.