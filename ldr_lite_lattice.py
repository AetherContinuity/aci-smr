"""
LDR lite 17x17 lattice - shared definitions + Gd-position tool
==============================================================

Pure Python, NO OpenMC dependency. This is the single source of truth for the
guide-tube map, imported both by the OpenMC model (ldr_lite_openmc.py) and by
this tool, so the two can never drift apart.

USE (once you have the 8 Gd positions from Figure 5 or the Serpent input):

    python ldr_lite_lattice.py 5,5 5,13 13,5 13,13 8,8 8,10 10,8 10,10

It validates the positions (range, duplicates, no collision with guide/
instrument tubes), warns if they are not 4-fold symmetric, regenerates the
map PNG, and prints a ready-to-paste line for GD_TYPE1_PLACEHOLDER.

Positions are 1-indexed (row, col), counted from the TOP-LEFT of the grid.
"""

import sys

PITCH = 1.25984  # pin pitch [cm], Appendix I

# Westinghouse-type 17x17 guide-tube map (1-indexed): 24 GT + 1 instr -> 264 fuel.
GUIDE_TUBES_1IDX = [
    (3, 6), (3, 9), (3, 12), (4, 4), (4, 14),
    (6, 3), (6, 6), (6, 9), (6, 12), (6, 15),
    (9, 3), (9, 6),          (9, 12), (9, 15),
    (12, 3), (12, 6), (12, 9), (12, 12), (12, 15),
    (14, 4), (14, 14), (15, 6), (15, 9), (15, 12),
]
INSTR_TUBE_1IDX = (9, 9)


def validate_gd_positions(positions, n_expected=8):
    """Return (errors, warnings). errors must be empty before you trust the map."""
    errors, warnings = [], []
    nonfuel = set(GUIDE_TUBES_1IDX) | {INSTR_TUBE_1IDX}
    seen = set()
    for p in positions:
        if not (isinstance(p, tuple) and len(p) == 2):
            errors.append(f"{p!r} is not a (row, col) pair")
            continue
        r, c = p
        if not (1 <= r <= 17 and 1 <= c <= 17):
            errors.append(f"{p} is outside the 1..17 grid")
        if p in nonfuel:
            errors.append(f"{p} collides with a guide/instrument tube")
        if p in seen:
            errors.append(f"{p} is duplicated")
        seen.add(p)
    if len(positions) != n_expected:
        warnings.append(f"got {len(positions)} positions, expected {n_expected}")
    s = set(positions)
    if not all((rr, cc) in s
               for (r, c) in positions
               for rr in (r, 18 - r) for cc in (c, 18 - c)):
        warnings.append("positions are not 4-fold symmetric (may still be correct)")
    return errors, warnings


def render_assembly_map(gd_positions, path='ldr_lite_type1_map.png', title=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle, Circle
    from matplotlib.lines import Line2D

    gt = set(GUIDE_TUBES_1IDX)
    gd = set(gd_positions)
    P = PITCH
    fig, ax = plt.subplots(figsize=(6.6, 6.6))
    for r in range(1, 18):
        for c in range(1, 18):
            x = (c - 1) * P
            y = (17 - r) * P
            ax.add_patch(Rectangle((x - P / 2, y - P / 2), P, P, fill=False, ec='0.85', lw=0.5))
            if (r, c) == INSTR_TUBE_1IDX:
                ax.add_patch(Circle((x, y), 0.30, color='#c0392b'))
            elif (r, c) in gt:
                ax.add_patch(Circle((x, y), 0.27, color='#2980b9'))
            elif (r, c) in gd:
                ax.add_patch(Circle((x, y), 0.4095, color='#27ae60'))
                ax.add_patch(Circle((x, y), 0.475, fill=False, ec='0.4', lw=0.4))
            else:
                ax.add_patch(Circle((x, y), 0.4095, color='#7f8c8d'))
                ax.add_patch(Circle((x, y), 0.475, fill=False, ec='0.55', lw=0.4))
    ax.set_xlim(-P, 17 * P)
    ax.set_ylim(-P, 17 * P)
    ax.set_aspect('equal')
    ax.axis('off')
    n_fuel = 289 - len(gt) - 1
    ax.set_title(title or f'LDR lite assembly map\n'
                 f'{n_fuel - len(gd)} UO2 + {len(gd)} Gd + {len(gt)} guide tubes + 1 instr',
                 fontsize=10)
    ax.legend(handles=[
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#7f8c8d', markersize=9, label='UO2 fuel'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#27ae60', markersize=9, label='UO2+Gd'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#2980b9', markersize=9, label='Guide tube'),
        Line2D([0], [0], marker='o', color='w', markerfacecolor='#c0392b', markersize=9, label='Instrument tube'),
    ], loc='upper center', bbox_to_anchor=(0.5, -0.02), ncol=2, frameon=False, fontsize=9)
    plt.tight_layout()
    plt.savefig(path, dpi=130, bbox_inches='tight')
    return path


# ====================================================================== #
#  VERIFIED from LDR-PUB-VTT-10002-R4 figures (read from pixels, not guessed)
# ====================================================================== #

# Gd rod positions, 1-indexed (row, col). Both are 4-fold symmetric and avoid
# all guide/instrument tubes (verified).
GD_POSITIONS_8 = [(5, 7), (5, 11), (7, 5), (7, 13),
                  (11, 5), (11, 13), (13, 7), (13, 11)]   # Fig 6: types 1, 4, 5
GD_POSITIONS_4 = [(5, 5), (5, 13), (13, 5), (13, 13)]     # Fig 7: type 3

# Assembly types from Table 2 (R4). Keys: enrichment wt%, Gd fuel variant
# (matches GD_FUEL keys in the OpenMC model), and the Gd position list.
ASSEMBLY_TYPES = {
    1: dict(enrichment='1.5', gd_variant='1.5/6.0', gd_positions=GD_POSITIONS_8),
    2: dict(enrichment='1.4', gd_variant=None,      gd_positions=[]),
    3: dict(enrichment='1.8', gd_variant='1.8/6.0', gd_positions=GD_POSITIONS_4),
    4: dict(enrichment='2.4', gd_variant='2.4/5.0', gd_positions=GD_POSITIONS_8),
    5: dict(enrichment='2.4', gd_variant='2.4/9.0', gd_positions=GD_POSITIONS_8),
    6: dict(enrichment='1.8', gd_variant=None,      gd_positions=[]),
}

# Initial core loading pattern, Figure 4 (R4). 7x7 grid, 0 = no assembly.
# 37 assemblies; center (row 4, col 4) is type 1.
CORE_LOADING_FIG4 = [
    [0, 0, 4, 6, 4, 0, 0],
    [0, 5, 3, 2, 3, 5, 0],
    [4, 3, 2, 2, 2, 3, 4],
    [6, 2, 2, 1, 2, 2, 6],
    [4, 3, 2, 2, 2, 3, 4],
    [0, 5, 3, 2, 3, 5, 0],
    [0, 0, 4, 6, 4, 0, 0],
]

ASSEMBLY_PITCH = 21.50364  # cm, Table 1


# Radial boundaries from Figure 3 (cm): reflector outer 91.0, model outer 135.0
REFLECTOR_OUTER = 91.00000
MODEL_OUTER = 135.0000

# Control rod GROUP map, Figure 5 (R4): each assembly belongs to one of 8 groups.
# Safety groups: S1, S4, S7, S8.  Regulating groups: R2, R3, R5, R6.
# Same 7x7 mask as the core loading; None = no assembly. Center = S1.
CR_GROUP_MAP = [
    [None, None, 'S7', 'S4', 'S7', None, None],
    [None, 'S8', 'R6', 'R3', 'R6', 'S8', None],
    ['S7', 'R6', 'R5', 'R2', 'R5', 'R6', 'S7'],
    ['S4', 'R3', 'R2', 'S1', 'R2', 'R3', 'S4'],
    ['S7', 'R6', 'R5', 'R2', 'R5', 'R6', 'S7'],
    [None, 'S8', 'R6', 'R3', 'R6', 'S8', None],
    [None, None, 'S7', 'S4', 'S7', None, None],
]
REGULATING_GROUPS = ('R2', 'R3', 'R5', 'R6')
SAFETY_GROUPS = ('S1', 'S4', 'S7', 'S8')

# Absorber section heights (cm): (Inconel-718 lower, B4C upper). Fig 22 / sec 2.3.2.4
CR_SECTIONS = {'regulating': (60.0, 40.0), 'safety': (5.0, 95.0)}

# Axial elevations (cm), Appendix I and Figure 22.
AXIAL = dict(
    support_bottom=-5.000,    # bottom of lower support plate
    support_top=0.000,        # top of lower support plate
    lnozzle_top=10.000,       # bottom of fuel rod
    plug_bot_top=11.748,      # bottom of active fuel (= top of bottom Zr-4 plug)
    active_top=111.748,       # top of active fuel
    plenum_top=115.755,       # top of fuel rod plenum
    plug_top_top=118.295,     # top of upper Zr-4 plug
    unozzle_bottom=121.640,   # bottom of upper nozzle
    top=130.467,              # top of upper nozzle
)
ACTIVE_BOTTOM = 11.748
ACTIVE_HEIGHT = 100.0
# Spacer grid spans (cm), Table 3 (modeled as omitted in v1; listed for reference)
SPACER_GRIDS = [(11.748, 17.463), (61.748, 67.463), (111.748, 115.106)]

# Axial power-evaluation mesh, Appendix I p.43 (19 edges -> 18 cells over the
# active fuel). Non-uniform: cells 1 and 10 are 5.715 cm, the rest 5.535625 cm.
AXIAL_MESH_EDGES = [
    11.748, 17.463, 22.998625, 28.534250, 34.069875, 39.605500, 45.141125,
    50.676750, 56.212375, 61.748, 67.463, 72.998625, 78.534250, 84.069875,
    89.605500, 95.141125, 100.676750, 106.212375, 111.748,
]


def render_core_map(path='ldr_lite_core_map.png', title=None):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    colors = {0: '#ffffff', 1: '#e74c3c', 2: '#27ae60', 3: '#8aa9d6',
              4: '#f1c40f', 5: '#e67e22', 6: '#5d7fb0'}
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    n = len(CORE_LOADING_FIG4)
    for r in range(n):
        for c in range(n):
            t = CORE_LOADING_FIG4[r][c]
            if t == 0:
                continue
            ax.add_patch(Rectangle((c, n - 1 - r), 1, 1, facecolor=colors[t],
                                   edgecolor='0.3', lw=1))
            ax.text(c + 0.5, n - 1 - r + 0.5, str(t), ha='center', va='center',
                    fontsize=12, color='white', fontweight='bold')
    ax.set_xlim(-0.3, n + 0.3)
    ax.set_ylim(-0.3, n + 0.3)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title or 'LDR lite initial core loading (Fig 4)\n37 assemblies, 6 types',
                 fontsize=11)
    plt.tight_layout()
    plt.savefig(path, dpi=130, bbox_inches='tight')
    return path


def _parse_args(argv):
    pos = []
    for tok in argv:
        r, c = tok.split(',')
        pos.append((int(r), int(c)))
    return pos


if __name__ == '__main__':
    if len(sys.argv) > 1:
        positions = _parse_args(sys.argv[1:])
    else:
        # demo: the UNVERIFIED placeholder
        positions = [(5, 5), (5, 13), (13, 5), (13, 13),
                     (8, 8), (8, 10), (10, 8), (10, 10)]
        print("No positions given on the command line - using PLACEHOLDER demo.\n")

    errors, warnings = validate_gd_positions(positions)
    for w in warnings:
        print("WARNING:", w)
    if errors:
        for e in errors:
            print("ERROR:", e)
        print("\nFix the errors above before trusting the map.")
        sys.exit(1)

    out = render_assembly_map(positions)
    print(f"OK - {len(positions)} Gd positions valid. Map written to {out}")
    print("\nPaste this into ldr_lite_openmc.py:")
    print("GD_TYPE1_PLACEHOLDER = [")
    line = "    " + ", ".join(f"({r}, {c})" for r, c in positions)
    print(line)
    print("]")
