"""
LDR lite benchmark - OpenMC model (phases 1-4)
==============================================

Source: R. Komu, R. Tuominen, V. Valtavirta. "LDR lite benchmark specifications."
        LDR-PUB-VTT-10002-R4, VTT, 2025. Geometry/materials from Appendix I and
        Tables 1-2. Gd rod positions read from Figures 6 and 7.

Builds:
    PHASE 1  build_pincell(enr)        single pin, infinite lattice -> k-inf
    PHASE 2  build_assembly(type_id)   one real assembly type (1-6) -> k-inf
    PHASE 3  build_core()              full 37-assembly initial core, 2D radial

Cold state (300 K), corresponding to Task 3 (cold zero power initial core analysis).

Atom densities are atom/(b*cm); add_nuclide(...,'ao') + set_density('sum') makes
OpenMC treat them as ABSOLUTE atom densities, as in the Serpent/Ants reference.

Run (needs OpenMC >= 0.14 and OPENMC_CROSS_SECTIONS incl. c_H_in_H2O at 300 K;
ENDF/B-VIII.0 recommended -- see CARBON_NATURAL flag if using VII.1):
    python ldr_lite_openmc.py --model pincell
    python ldr_lite_openmc.py --model assembly --type 5
    python ldr_lite_openmc.py --model core
"""

import argparse
import openmc

from ldr_lite_lattice import (
    PITCH, GUIDE_TUBES_1IDX, INSTR_TUBE_1IDX,
    ASSEMBLY_TYPES, CORE_LOADING_FIG4, ASSEMBLY_PITCH,
    REFLECTOR_OUTER, MODEL_OUTER,
    CR_GROUP_MAP, REGULATING_GROUPS, CR_SECTIONS,
    AXIAL, ACTIVE_BOTTOM, ACTIVE_HEIGHT, AXIAL_MESH_EDGES, SPACER_GRIDS,
)


# ======================================================================
# 1. MATERIALS  (Appendix I, atom/(b*cm))
# ======================================================================
GD_FUEL = {
    '1.5/6.0': dict(U234=2.63401e-05, U235=3.27846e-04, U238=2.12307e-02, O16=4.62484e-02,
                    Gd152=4.10474e-06, Gd154=4.47417e-05, Gd155=3.03751e-04, Gd156=4.20121e-04,
                    Gd157=3.21196e-04, Gd158=5.09808e-04, Gd160=4.48650e-04),
    '1.8/6.0': dict(U234=3.16079e-05, U235=3.93413e-04, U238=2.11607e-02, O16=4.62500e-02,
                    Gd152=4.10474e-06, Gd154=4.47417e-05, Gd155=3.03751e-04, Gd156=4.20121e-04,
                    Gd157=3.21196e-04, Gd158=5.09808e-04, Gd160=4.48650e-04),
    '2.4/5.0': dict(U234=4.25918e-05, U235=5.30126e-04, U238=2.12443e-02, O16=4.61995e-02,
                    Gd152=3.42062e-06, Gd154=3.72847e-05, Gd155=2.53126e-04, Gd156=3.50101e-04,
                    Gd157=2.67664e-04, Gd158=4.24840e-04, Gd160=3.73875e-04),
    '2.4/9.0': dict(U234=4.07985e-05, U235=5.07805e-04, U238=2.03498e-02, O16=4.64146e-02,
                    Gd152=6.15711e-06, Gd154=6.71125e-05, Gd155=4.55627e-04, Gd156=6.30182e-04,
                    Gd157=4.81795e-04, Gd158=7.64712e-04, Gd160=6.72974e-04),
}
PLAIN_FUEL = {
    '1.4': dict(U234=2.61533e-05, U235=3.25521e-04, U238=2.26107e-02, O16=4.59248e-02),
    '1.5': dict(U234=2.80214e-05, U235=3.48772e-04, U238=2.25859e-02, O16=4.59253e-02),
    '1.8': dict(U234=3.36255e-05, U235=4.18525e-04, U238=2.25114e-02, O16=4.59271e-02),
    '2.4': dict(U234=4.48335e-05, U235=5.58027e-04, U238=2.23624e-02, O16=4.59305e-02),
}


CORE_HALF = 3.5 * ASSEMBLY_PITCH   # 75.26 cm: half-width of the 7x7 assembly grid


# Carbon handling: the spec gives natural carbon ('C0'). ENDF/B-VII.1 provides
# C0, but ENDF/B-VIII.0 provides only C12/C13. With the recommended VIII.0
# library keep this False (C0 is split by natural abundance); set True for VII.1.
CARBON_NATURAL = False
_C12_FRAC, _C13_FRAC = 0.9893, 0.0107


_LIB = None


def _library():
    global _LIB
    if _LIB is None:
        try:
            _LIB = openmc.data.DataLibrary.from_xml()
        except Exception:
            _LIB = False
    return _LIB


def _lib_has(name):
    lib = _library()
    return bool(lib) and lib.get_by_material(name) is not None


def _sab_name(preferred='c_H_in_H2O'):
    """S(a,b) table name: the preferred one if present, else the first library
    entry starting with it (naming differs between libraries, e.g. JEFF 3.2)."""
    if _lib_has(preferred):
        return preferred
    lib = _library()
    if lib:
        for e in lib.libraries:
            for n in e['materials']:
                if n.startswith(preferred):
                    print(f'NOTE: using S(a,b) table {n} instead of {preferred}')
                    return n
    return preferred


def _mat(name, atoms, sab=None):
    m = openmc.Material(name=name)
    # natural carbon: use C0 if the library has it (JEFF 3.2, ENDF/B-VII.1),
    # otherwise split into C12/C13 (ENDF/B-VIII.0)
    split_c = (not CARBON_NATURAL) and not _lib_has('C0')
    for nuc, ad in atoms.items():
        if nuc == 'C0' and split_c:
            m.add_nuclide('C12', ad * _C12_FRAC, 'ao')
            m.add_nuclide('C13', ad * _C13_FRAC, 'ao')
        else:
            m.add_nuclide(nuc, ad, 'ao')
    if sab:
        m.add_s_alpha_beta(_sab_name(sab))
    m.set_density('sum')
    return m


def build_materials():
    m = {}
    for k, a in PLAIN_FUEL.items():
        m[f'fuel_{k}'] = _mat(f'UO2 {k} wt%', a)
    m['fuel_gd'] = {k: _mat(f'UO2+Gd {k}', a) for k, a in GD_FUEL.items()}
    m['water'] = _mat('Water 300 K', dict(
        H1=6.66172e-02, H2=7.66186e-06, O16=3.32315e-02, O17=1.26587e-05, O18=6.82905e-05),
        sab='c_H_in_H2O')
    # CORRECTED in R4: pellet-clad gap is HELIUM (Fig 10), not air.
    m['gap'] = _mat('Helium gap', dict(He3=4.80890e-10, He4=2.40440e-04))
    m['clad'] = _mat('Zircaloy-4', dict(
        O16=3.07430e-04, O17=1.17110e-07,
        Cr50=3.29620e-06, Cr52=6.35640e-05, Cr53=7.20760e-06, Cr54=1.79410e-06,
        Fe54=8.66990e-06, Fe56=1.36100e-04, Fe57=3.14310e-06, Fe58=4.18290e-07,
        Zr90=2.18270e-02, Zr91=4.76000e-03, Zr92=7.27580e-03, Zr94=7.37340e-03, Zr96=1.18790e-03,
        Sn112=4.67350e-06, Sn114=3.17990e-06, Sn115=1.63810e-06, Sn116=7.00550e-05,
        Sn117=3.70030e-05, Sn118=1.16690e-04, Sn119=4.13870e-05, Sn120=1.56970e-04,
        Sn122=2.23080e-05, Sn124=2.78970e-05))
    # Stainless steel 304 for the radial reflector (Appendix I). C0 may need 'C12'.
    m['ss'] = _mat('Stainless steel 304', dict(
        C0=1.60571e-04, Si28=7.90951e-04, Si29=4.01809e-05, Si30=2.65192e-05,
        P31=3.57736e-05, S32=2.14077e-05, S33=1.69026e-07, S34=9.57813e-07, S36=2.25368e-09,
        Cr50=7.64894e-04, Cr52=1.47502e-02, Cr53=1.67256e-03, Cr54=4.16335e-04,
        Mn55=8.76912e-04, Fe54=3.53833e-03, Fe56=5.55443e-02, Fe57=1.28276e-03, Fe58=1.70711e-04,
        Ni58=5.16868e-03, Ni60=1.99098e-03, Ni61=8.65460e-05, Ni62=2.75949e-04, Ni64=7.02755e-05))
    # Inconel-718 (control rod lower absorber + structure), Appendix I
    m['inconel'] = _mat('Inconel-718', dict(
        C0=3.00006e-04, B10=4.53924e-06, B11=1.82711e-05, Al27=9.13968e-04,
        Si28=5.14997e-04, Si29=2.61622e-05, Si30=1.72669e-05, P31=2.22926e-05,
        S32=2.04552e-05, S33=1.61506e-07, S34=9.15200e-07, S36=2.15341e-09,
        Ti46=7.65049e-05, Ti47=6.89942e-05, Ti48=6.83630e-04, Ti49=5.01687e-05, Ti50=4.80359e-05,
        Cr50=7.83068e-04, Cr52=1.51007e-02, Cr53=1.71230e-03, Cr54=4.26227e-04, Mn55=2.85484e-04,
        Fe54=8.77557e-04, Fe56=1.37758e-02, Fe57=3.18143e-04, Fe58=4.23389e-05, Co59=7.61569e-04,
        Ni58=3.00327e-02, Ni60=1.15686e-02, Ni61=5.02878e-04, Ni62=1.60341e-03, Ni64=4.08338e-04,
        Cu63=1.46519e-04, Cu65=6.53667e-05, Nb93=2.72076e-03,
        Mo92=2.31589e-04, Mo94=1.44724e-04, Mo95=2.49308e-04, Mo96=2.61538e-04,
        Mo97=1.49898e-04, Mo98=3.79293e-04, Mo100=1.51623e-04))
    # B4C (control rod upper absorber), Appendix I
    m['b4c'] = _mat('B4C', dict(C0=2.74893e-02, B10=1.06751e-01, B11=1.07878e-02))
    return m


def materials_collection(m):
    used = [m['water'], m['clad'], m['gap'], m['ss'], m['inconel'], m['b4c']]
    used += [m[f'fuel_{k}'] for k in PLAIN_FUEL]
    used += list(m['fuel_gd'].values())
    return openmc.Materials(used)


# ======================================================================
# 2. PIN AND ASSEMBLY UNIVERSES
# ======================================================================
R_FUEL, R_GAP, R_CLAD = 0.40950, 0.41790, 0.47500   # Fig 10
R_GT_IN, R_GT_OUT = 0.50419, 0.54610                # Fig 12


def pin_universe(fuel_mat, m, name='pin'):
    s1 = openmc.ZCylinder(r=R_FUEL); s2 = openmc.ZCylinder(r=R_GAP); s3 = openmc.ZCylinder(r=R_CLAD)
    return openmc.Universe(name=name, cells=[
        openmc.Cell(fill=fuel_mat,   region=-s1),
        openmc.Cell(fill=m['gap'],   region=+s1 & -s2),
        openmc.Cell(fill=m['clad'],  region=+s2 & -s3),
        openmc.Cell(fill=m['water'], region=+s3)])


def guide_tube_universe(m):
    s1 = openmc.ZCylinder(r=R_GT_IN); s2 = openmc.ZCylinder(r=R_GT_OUT)
    return openmc.Universe(name='guide_tube', cells=[
        openmc.Cell(fill=m['water'], region=-s1),
        openmc.Cell(fill=m['clad'],  region=+s1 & -s2),
        openmc.Cell(fill=m['water'], region=+s2)])


def water_universe(m):
    return openmc.Universe(cells=[openmc.Cell(fill=m['water'])])


def assembly_universe(type_id, m):
    """A real assembly type (1-6) as a Universe. The 17x17 pin lattice is
    surrounded by coolant (lattice.outer) so it tiles into a 21.50364 cm
    core cell with the correct inter-assembly water gap."""
    spec = ASSEMBLY_TYPES[type_id]
    base = pin_universe(m[f'fuel_{spec["enrichment"]}'], m, name=f'A{type_id}_fuel')
    gt = guide_tube_universe(m)
    gd = (pin_universe(m['fuel_gd'][spec['gd_variant']], m, name=f'A{type_id}_gd')
          if spec['gd_variant'] else None)

    grid = [[base for _ in range(17)] for _ in range(17)]
    for (r, c) in GUIDE_TUBES_1IDX:
        grid[r - 1][c - 1] = gt
    grid[INSTR_TUBE_1IDX[0] - 1][INSTR_TUBE_1IDX[1] - 1] = gt
    for (r, c) in spec['gd_positions']:
        grid[r - 1][c - 1] = gd

    lat = openmc.RectLattice(name=f'assembly_{type_id}')
    lat.lower_left = (-17 * PITCH / 2.0, -17 * PITCH / 2.0)
    lat.pitch = (PITCH, PITCH)
    lat.universes = grid
    lat.outer = water_universe(m)
    return openmc.Universe(cells=[openmc.Cell(fill=lat)])


# ======================================================================
# 3. MODELS
# ======================================================================

def _fissionable_source(lower_left, upper_right):
    """Uniform box source restricted to fissionable material.
    OpenMC 0.14.0: Box(..., only_fissionable=True). Newer versions:
    IndependentSource(constraints={'fissionable': True})."""
    try:
        box = openmc.stats.Box(lower_left, upper_right, only_fissionable=True)
        return openmc.IndependentSource(space=box)
    except TypeError:
        box = openmc.stats.Box(lower_left, upper_right)
        return openmc.IndependentSource(space=box, constraints={'fissionable': True})


def _entropy_mesh(half, z_lo, z_hi, nz=6):
    """Shannon-entropy mesh over the core (7x7 assemblies x nz axial layers),
    used to judge source convergence (inactive batches)."""
    mesh = openmc.RegularMesh()
    mesh.dimension = [7, 7, nz]
    mesh.lower_left = (-half, -half, z_lo)
    mesh.upper_right = (half, half, z_hi)
    return mesh


def _settings(particles=20000, batches=150, inactive=30):
    s = openmc.Settings()
    s.particles = particles
    s.batches = batches
    s.inactive = inactive
    s.temperature = {'default': 300.0, 'method': 'interpolation'}
    return s


def build_pincell(enrichment='2.4'):
    m = build_materials()
    pin = pin_universe(m[f'fuel_{enrichment}'], m)
    box = openmc.model.RectangularPrism(PITCH, PITCH, boundary_type='reflective')
    geom = openmc.Geometry([openmc.Cell(fill=pin, region=-box)])
    s = _settings(); s.source = openmc.IndependentSource(space=openmc.stats.Point((0, 0, 0)))
    return openmc.Model(geom, materials_collection(m), s)


def build_assembly(type_id=1):
    m = build_materials()
    asm = assembly_universe(type_id, m)
    box = openmc.model.RectangularPrism(17 * PITCH, 17 * PITCH, boundary_type='reflective')
    geom = openmc.Geometry([openmc.Cell(fill=asm, region=-box)])
    s = _settings()
    s.source = _fissionable_source((-8 * PITCH, -8 * PITCH, -1), (8 * PITCH, 8 * PITCH, 1))
    return openmc.Model(geom, materials_collection(m), s)


def build_core():
    """Full 37-assembly initial core, 2D radial (axially reflective slice).
    SIMPLIFICATIONS (clearly flagged): reflector is an SS304 cylinder out to
    91 cm, then a water downcomer to 135 cm; the real model has a stepped
    reflector boundary. No axial structure / spacers / control rods yet."""
    m = build_materials()
    asm = {t: assembly_universe(t, m) for t in ASSEMBLY_TYPES}
    refl = openmc.Universe(cells=[openmc.Cell(fill=m['ss'])])

    n = len(CORE_LOADING_FIG4)  # 7
    grid = [[asm[t] if t else refl for t in row] for row in CORE_LOADING_FIG4]
    core_lat = openmc.RectLattice(name='core')
    core_lat.lower_left = (-n * ASSEMBLY_PITCH / 2.0, -n * ASSEMBLY_PITCH / 2.0)
    core_lat.pitch = (ASSEMBLY_PITCH, ASSEMBLY_PITCH)
    core_lat.universes = grid
    core_lat.outer = refl

    cyl_refl = openmc.ZCylinder(r=REFLECTOR_OUTER)
    cyl_out = openmc.ZCylinder(r=MODEL_OUTER, boundary_type='vacuum')
    zb = openmc.ZPlane(z0=0.0, boundary_type='reflective')
    zt = openmc.ZPlane(z0=100.0, boundary_type='reflective')   # active-fuel slice

    core_cell = openmc.Cell(fill=core_lat, region=-cyl_refl & +zb & -zt)
    down_cell = openmc.Cell(fill=m['water'], region=+cyl_refl & -cyl_out & +zb & -zt)
    geom = openmc.Geometry([core_cell, down_cell])

    s = _settings(particles=40000, batches=200, inactive=50)
    s.source = _fissionable_source((-CORE_HALF, -CORE_HALF, 0), (CORE_HALF, CORE_HALF, 100))
    return openmc.Model(geom, materials_collection(m), s)


# ======================================================================
# 3b. 3D AXIAL GEOMETRY (Task 3 cold core, ARO and rodded)
# ======================================================================
R_STEEL_PIN = 0.30967   # nozzle/support-plate steel pin radius (Fig 8)
R_PLENUM_SPRING = 0.06459  # plenum steel spring radius (Fig 11)
R_B4C = 0.43310         # B4C pellet radius (Fig 15)
R_B4C_GAP = 0.43688     # helium gap outer radius (Fig 15)
R_ROD = 0.48387         # control rod outer radius (Figs 13-15); coolant annulus to R_GT_IN

# SIMPLIFICATIONS in this 3D model (flagged honestly):
#  - Control rod radial structure follows Figs 13-15 (B4C 0.4331, He to 0.43688, steel
#    to 0.48387, coolant annulus to 0.50419; Inconel and upper steel solid to 0.48387).
#  - Nozzle/support-plate regions use steel pins (Fig 8) in coolant (as in the spec).
# Spacer grids (Table 3, Figs 16-19) ARE modeled: per-pin egg-crates + assembly sleeve.

# Spacer grids (R4 sec 2.3.1.5). SPACER_GRIDS gives (z_bottom, z_top); the first
# two are Zircaloy, the top one Inconel egg-crate with a stainless-steel sleeve.
GRID_KIND = ['zr', 'zr', 'inconel']
R_GRID_HOLE = {'zr': 0.61049, 'inconel': 0.61015}   # coolant square half-width in the egg-crate (Figs 16, 17)
R_SLEEVE_IN, R_SLEEVE_OUT = 10.70864, 10.74798      # sleeve half-widths (Fig 18)


def _grid_material(kind, m):
    return m['clad'] if kind == 'zr' else m['inconel']


def _sleeve_material(kind, m):
    return m['clad'] if kind == 'zr' else m['ss']


def _z_subbands(zlo, zhi):
    """Split [zlo, zhi] at spacer-grid boundaries. Returns [(lo, hi, grid_index|None)]."""
    cuts = {zlo, zhi}
    for (g0, g1) in SPACER_GRIDS:
        for z in (g0, g1):
            if zlo < z < zhi:
                cuts.add(z)
    zs = sorted(cuts)
    out = []
    for lo, hi in zip(zs, zs[1:]):
        mid = 0.5 * (lo + hi)
        gi = next((i for i, (g0, g1) in enumerate(SPACER_GRIDS) if g0 <= mid <= g1), None)
        out.append((lo, hi, gi))
    return out


def _zone_cells(inner_layers, outer_region, zlo, zhi, m, zp, holes):
    """Cells for one axial zone. inner_layers: [(material, radial_region)];
    outer_region: radial region of the surrounding coolant (None = whole cell).
    In a spacer-grid sub-band the coolant is limited to the egg-crate square and
    the rest of the pin cell (to the lattice cell boundary) is grid material
    (a thin square strap)."""
    cells = []
    for lo, hi, gi in _z_subbands(zlo, zhi):
        band = +zp(lo) & -zp(hi)
        for mat, reg in inner_layers:
            cells.append(openmc.Cell(fill=mat, region=reg & band))
        if gi is None:
            reg = band if outer_region is None else outer_region & band
            cells.append(openmc.Cell(fill=m['water'], region=reg))
        else:
            hole = holes[GRID_KIND[gi]]
            wreg = -hole if outer_region is None else outer_region & -hole
            cells.append(openmc.Cell(fill=m['water'], region=wreg & band))
            cells.append(openmc.Cell(fill=_grid_material(GRID_KIND[gi], m), region=+hole & band))
    return cells


def _plane_factory():
    cache = {}
    def zp(z):
        key = round(z, 6)
        if key not in cache:
            cache[key] = openmc.ZPlane(z0=z)
        return cache[key]
    return zp


def _holes():
    # The egg-crate is a thin SQUARE strap (Figs 16, 17): coolant inside a square
    # of half-width R_GRID_HOLE, grid material from there to the cell boundary
    # (half-pitch 0.62992). The circle drawn in the figures is the pin outline.
    return {k: openmc.model.RectangularPrism(2 * v, 2 * v) for k, v in R_GRID_HOLE.items()}


def axial_fuel_pin(fuel_mat, m, name='fpin'):
    """Fuel pin spanning the whole model height with z-zoned composition,
    including spacer-grid egg-crates."""
    A = AXIAL
    rf, rg, rc = openmc.ZCylinder(r=R_FUEL), openmc.ZCylinder(r=R_GAP), openmc.ZCylinder(r=R_CLAD)
    rsp = openmc.ZCylinder(r=R_STEEL_PIN)
    rspring = openmc.ZCylinder(r=R_PLENUM_SPRING)
    zp = _plane_factory()
    holes = _holes()
    cells = []

    def zone(zlo, zhi, layers, outer):
        cells.extend(_zone_cells(layers, outer, zlo, zhi, m, zp, holes))

    # support plate + lower nozzle: steel pin in coolant  [-5 .. 10]
    zone(A['support_bottom'], A['lnozzle_top'], [(m['ss'], -rsp)], +rsp)
    # bottom Zr-4 plug (solid Zr to clad OD)  [10 .. 11.748]
    zone(A['lnozzle_top'], A['plug_bot_top'], [(m['clad'], -rc)], +rc)
    # active fuel  [11.748 .. 111.748]
    zone(A['plug_bot_top'], A['active_top'],
         [(fuel_mat, -rf), (m['gap'], +rf & -rg), (m['clad'], +rg & -rc)], +rc)
    # plenum (steel spring + He inside clad)  [111.748 .. 115.755]
    zone(A['active_top'], A['plenum_top'],
         [(m['ss'], -rspring), (m['gap'], +rspring & -rg), (m['clad'], +rg & -rc)], +rc)
    # top Zr-4 plug  [115.755 .. 118.295]
    zone(A['plenum_top'], A['plug_top_top'], [(m['clad'], -rc)], +rc)
    # coolant gap  [118.295 .. 121.640]
    zone(A['plug_top_top'], A['unozzle_bottom'], [], None)
    # top nozzle: steel pin in coolant  [121.640 .. 130.467]
    zone(A['unozzle_bottom'], A['top'], [(m['ss'], -rsp)], +rsp)
    return openmc.Universe(name=name, cells=cells)


def axial_tube(m, insertion=None, section='regulating', name='tube'):
    """Guide/instrumentation tube over the whole height (with spacer-grid
    egg-crates around it).
    insertion=None -> empty (coolant) tube (instrument tube only).
    insertion in [0,1] -> control rod inserted that fraction; 0.0 = fully
    extracted, with the Inconel bottom at the top of the active fuel
    (R4 2.3.2.4), 1.0 = fully inserted. section selects the absorber heights
    (regulating or safety)."""
    A = AXIAL
    r_in = openmc.ZCylinder(r=R_GT_IN)
    r_out = openmc.ZCylinder(r=R_GT_OUT)
    r_b4c = openmc.ZCylinder(r=R_B4C)
    zp = _plane_factory()
    holes = _holes()
    zb = zp(A['support_bottom'])
    zt = zp(A['top'])
    cells = [openmc.Cell(fill=m['clad'], region=+r_in & -r_out & +zb & -zt)]
    # coolant outside the tube wall, split at the spacer grids
    cells += _zone_cells([], +r_out, A['support_bottom'], A['top'], m, zp, holes)

    if insertion is None:
        cells.append(openmc.Cell(fill=m['water'], region=-r_in & +zb & -zt))
        return openmc.Universe(name=name, cells=cells)

    L_inc, L_b4c = CR_SECTIONS[section]
    z_inc_bot = ACTIVE_BOTTOM + (1.0 - insertion) * ACTIVE_HEIGHT
    z_inc_top = z_inc_bot + L_inc
    z_b4c_top = z_inc_top + L_b4c
    p_incb = openmc.ZPlane(z0=z_inc_bot)
    p_inct = openmc.ZPlane(z0=z_inc_top)
    p_b4ct = openmc.ZPlane(z0=z_b4c_top)
    bore = -r_in
    rod = openmc.ZCylinder(r=R_ROD)
    r_gap = openmc.ZCylinder(r=R_B4C_GAP)
    # whole bore is coolant outside the rod (annulus) and below the absorber
    cells.append(openmc.Cell(fill=m['water'], region=bore & +zb & -p_incb))
    # Inconel-718 lower section: solid to R_ROD, coolant annulus outside
    cells.append(openmc.Cell(fill=m['inconel'], region=-rod & +p_incb & -p_inct))
    cells.append(openmc.Cell(fill=m['water'], region=bore & +rod & +p_incb & -p_inct))
    # B4C upper section: B4C, helium gap, steel clad, coolant annulus
    cells.append(openmc.Cell(fill=m['b4c'],  region=-r_b4c & +p_inct & -p_b4ct))
    cells.append(openmc.Cell(fill=m['gap'],  region=+r_b4c & -r_gap & +p_inct & -p_b4ct))
    cells.append(openmc.Cell(fill=m['ss'],   region=+r_gap & -rod & +p_inct & -p_b4ct))
    cells.append(openmc.Cell(fill=m['water'], region=bore & +rod & +p_inct & -p_b4ct))
    # steel above absorber, up to top: solid to R_ROD, coolant annulus
    cells.append(openmc.Cell(fill=m['ss'],   region=-rod & +p_b4ct & -zt))
    cells.append(openmc.Cell(fill=m['water'], region=bore & +rod & +p_b4ct & -zt))
    return openmc.Universe(name=name, cells=cells)


def axial_assembly_universe(type_id, m, rod_insertion=None, section='regulating'):
    """3D assembly with spacer grids. rod_insertion: None=ARO; else fraction (0,1].
    The 17x17 pin lattice sits inside |x|,|y| < 10.70864; the grid sleeve
    occupies 10.70864..10.74798 (Zircaloy, steel for the top grid) and the rest
    out to the 10.75182 half-pitch is coolant."""
    spec = ASSEMBLY_TYPES[type_id]
    fuel = axial_fuel_pin(m[f'fuel_{spec["enrichment"]}'], m, name=f'A{type_id}_f')
    gd = (axial_fuel_pin(m['fuel_gd'][spec['gd_variant']], m, name=f'A{type_id}_gd')
          if spec['gd_variant'] else None)
    instr = axial_tube(m, insertion=None, name=f'A{type_id}_instr')
    # guide tubes: coolant if ARO, else control rod of the active section type
    if rod_insertion is not None:
        gt = axial_tube(m, insertion=rod_insertion,
                        section=section, name=f'A{type_id}_gt')
    else:
        gt = axial_tube(m, insertion=None, name=f'A{type_id}_gt')

    grid = [[fuel for _ in range(17)] for _ in range(17)]
    for (r, c) in GUIDE_TUBES_1IDX:
        grid[r - 1][c - 1] = gt
    grid[INSTR_TUBE_1IDX[0] - 1][INSTR_TUBE_1IDX[1] - 1] = instr
    for (r, c) in spec['gd_positions']:
        grid[r - 1][c - 1] = gd

    coolant = openmc.Universe(cells=[openmc.Cell(fill=m['water'])])
    lat = openmc.RectLattice(name=f'asm3d_{type_id}')
    lat.lower_left = (-17 * PITCH / 2.0, -17 * PITCH / 2.0)
    lat.pitch = (PITCH, PITCH)
    lat.universes = grid
    lat.outer = coolant

    # assembly-level structure: pin lattice, grid sleeve, coolant around it
    inner = openmc.model.RectangularPrism(2 * R_SLEEVE_IN, 2 * R_SLEEVE_IN)
    outer = openmc.model.RectangularPrism(2 * R_SLEEVE_OUT, 2 * R_SLEEVE_OUT)
    zp = _plane_factory()
    cells = [openmc.Cell(fill=lat, region=-inner, name=f'asm3d_{type_id}'),
             openmc.Cell(fill=m['water'], region=+outer)]
    ring = +inner & -outer
    zlo, zhi = AXIAL['support_bottom'] - 1.0, AXIAL['top'] + 1.0
    for lo, hi, gi in _z_subbands(zlo, zhi):
        band = +zp(lo) & -zp(hi)
        fill = m['water'] if gi is None else _sleeve_material(GRID_KIND[gi], m)
        cells.append(openmc.Cell(fill=fill, region=ring & band))
    return openmc.Universe(cells=cells)


def add_task3_tallies(model):
    """Task 3 outputs: assembly powers (7x7), radial pin power map (fine x-y),
    and the axial power distribution on the benchmark's 18-cell mesh.
    Uses kappa-fission (recoverable fission energy = power)."""
    half = 3.5 * ASSEMBLY_PITCH          # 75.26274 cm = reflector inner boundary
    R = REFLECTOR_OUTER

    # 1. Assembly powers: 7x7 mesh aligned to the assembly grid (37 + zero corners)
    m_asm = openmc.RegularMesh()
    m_asm.dimension = [7, 7]
    m_asm.lower_left = (-half, -half)
    m_asm.upper_right = (half, half)
    t_asm = openmc.Tally(name='assembly_power')
    t_asm.filters = [openmc.MeshFilter(m_asm)]
    t_asm.scores = ['kappa-fission']

    # 2. Radial pin-power map: fine 119x119 mesh (17 pins x 7 assemblies)
    m_pin = openmc.RegularMesh()
    m_pin.dimension = [119, 119]
    m_pin.lower_left = (-half, -half)
    m_pin.upper_right = (half, half)
    t_pin = openmc.Tally(name='radial_pin_power')
    t_pin.filters = [openmc.MeshFilter(m_pin)]
    t_pin.scores = ['kappa-fission']

    # 3. Axial power distribution: 1x1x18 on the exact benchmark z-edges
    m_ax = openmc.RectilinearMesh()
    m_ax.x_grid = [-R, R]
    m_ax.y_grid = [-R, R]
    m_ax.z_grid = AXIAL_MESH_EDGES
    t_ax = openmc.Tally(name='axial_power')
    t_ax.filters = [openmc.MeshFilter(m_ax)]
    t_ax.scores = ['kappa-fission']

    model.tallies = openmc.Tallies([t_asm, t_pin, t_ax])
    return model


def parse_rods(spec):
    """'R6' -> {'R6': 1.0}; 'R2=0.7,R3=1,R5=0.98' -> dict of insertion fractions."""
    if not spec:
        return None
    out = {}
    for tok in spec.split(','):
        name, _, val = tok.strip().partition('=')
        if name not in CR_GROUP_MAP_NAMES:
            raise SystemExit(f'unknown control rod group {name!r}')
        f = float(val) if val else 1.0
        if not 0.0 <= f <= 1.0:
            raise SystemExit(f'insertion fraction out of range for {name}: {f}')
        out[name] = f
    return out


CR_GROUP_MAP_NAMES = {g for row in CR_GROUP_MAP for g in row if g}

# Task 3 critically rodded cold state, Table 6 (fractions of full insertion)
CRITICAL_ROD_STATE = 'R2=0.7,R3=1.0,R5=0.98,R6=0.98'


def build_core_3d(rod_insertions=None):
    """Full 37-assembly initial core in 3D (Task 3).
    rod_insertions: dict {group_name: fraction}. Every assembly carries a control
    rod cluster; groups not listed are fully extracted (fraction 0.0), i.e. parked
    with the Inconel bottom at the top of the active fuel (R4 2.3.2.4). ARO is
    therefore build_core_3d(); rod worth of R3: build_core_3d({'R3': 1.0})."""
    rod_insertions = rod_insertions or {}
    m = build_materials()

    # Build one 3D assembly universe per (type, rod-state) needed.
    def asm_for(row, col, type_id):
        group = CR_GROUP_MAP[row][col]
        frac = rod_insertions.get(group, 0.0)
        section = 'regulating' if group in REGULATING_GROUPS else 'safety'
        return axial_assembly_universe(type_id, m, rod_insertion=frac, section=section)

    n = len(CORE_LOADING_FIG4)
    refl = openmc.Universe(cells=[openmc.Cell(fill=m['ss'])])
    grid = [[asm_for(r, c, CORE_LOADING_FIG4[r][c]) if CORE_LOADING_FIG4[r][c] else refl
             for c in range(n)] for r in range(n)]
    core_lat = openmc.RectLattice(name='core3d')
    core_lat.lower_left = (-n * ASSEMBLY_PITCH / 2.0, -n * ASSEMBLY_PITCH / 2.0)
    core_lat.pitch = (ASSEMBLY_PITCH, ASSEMBLY_PITCH)
    core_lat.universes = grid
    core_lat.outer = refl

    cyl_refl = openmc.ZCylinder(r=REFLECTOR_OUTER)
    cyl_out = openmc.ZCylinder(r=MODEL_OUTER, boundary_type='vacuum')
    zb = openmc.ZPlane(z0=AXIAL['support_bottom'], boundary_type='vacuum')
    zt = openmc.ZPlane(z0=AXIAL['top'], boundary_type='vacuum')

    core_cell = openmc.Cell(fill=core_lat, region=-cyl_refl & +zb & -zt)
    down_cell = openmc.Cell(fill=m['water'], region=+cyl_refl & -cyl_out & +zb & -zt)
    geom = openmc.Geometry([core_cell, down_cell])

    s = _settings(particles=40000, batches=250, inactive=60)
    # Source box must cover ALL 37 assemblies (half-width 3.5 pitches = 75.26 cm).
    # A +-60 cm box left the outer ring (centres at +-64.5 cm) without initial
    # source, which slows convergence of the edge assemblies' power.
    s.source = _fissionable_source((-CORE_HALF, -CORE_HALF, ACTIVE_BOTTOM),
                                   (CORE_HALF, CORE_HALF, ACTIVE_BOTTOM + ACTIVE_HEIGHT))
    s.entropy_mesh = _entropy_mesh(CORE_HALF, ACTIVE_BOTTOM, ACTIVE_BOTTOM + ACTIVE_HEIGHT)
    model = openmc.Model(geom, materials_collection(m), s)
    add_task3_tallies(model)
    return model


# ======================================================================
# 3c. VALIDATION TARGETS (cold 300 K, Task 3)
# ======================================================================
# Reference values: VTT Serpent (continuous-energy MC, JEFF-3.2, spec revision R2),
# Task 3 output of the benchmark results package (LDR_lite_Task_1_to_4_VTT_results.zip);
# full data (assembly/axial powers, Ants 2-group) in reference/vtt_task3_results.json.
# The earlier values 1.08117 / 2175.8 ... (Ants, Kraken slides 21/04/2024) differ from
# the official VTT Ants output (keff 1.09188) and are NOT the benchmark reference.
REFERENCE_300K = dict(
    keff_aro=1.09395,
    keff_critical=1.00083,
    rod_worth_pcm={
        'R2': (2154.6,), 'R3': (2140.8,), 'R5': (2422.6,), 'R6': (3122.7,),
        'S1': (847.6,), 'S4': (1299.2,), 'S7': (1570.6,), 'S8': (1149.0,),
    },
)


def rod_worth_pcm(k_aro, k_rodded):
    """Group rod worth in pcm = reactivity(ARO) - reactivity(group inserted).
    Spec definition: absolute difference in system reactivity between ARO and
    the state where the group is fully inserted."""
    return (1.0 / k_rodded - 1.0 / k_aro) * 1e5


# ======================================================================
# 4. ENTRY POINT
# ======================================================================
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', default='core3d',
                    choices=['pincell', 'assembly', 'core', 'core3d'])
    ap.add_argument('--type', type=int, default=1, help='assembly type 1-6')
    ap.add_argument('--enr', default='2.4', help='pincell enrichment')
    ap.add_argument('--rod', default=None,
                    help="insert one CR group fully for rod worth, e.g. --rod R3 (core3d)")
    ap.add_argument('--particles', type=int, default=None, help='override particles/batch')
    ap.add_argument('--batches', type=int, default=None, help='override total batches')
    ap.add_argument('--inactive', type=int, default=None, help='override inactive batches')
    ap.add_argument('--seed', type=int, default=None, help='random seed (default: OpenMC default)')
    ap.add_argument('--run', action='store_true')
    args = ap.parse_args()

    if args.model == 'pincell':
        model = build_pincell(args.enr)
    elif args.model == 'assembly':
        model = build_assembly(args.type)
    elif args.model == 'core':
        model = build_core()
    else:
        insertions = parse_rods(args.rod)
        model = build_core_3d(insertions)

    if args.particles: model.settings.particles = args.particles
    if args.batches: model.settings.batches = args.batches
    if args.inactive is not None: model.settings.inactive = args.inactive
    if args.seed is not None: model.settings.seed = args.seed
    model.export_to_model_xml()
    print(f'Exported {args.model} model to model.xml')
    if args.run:
        model.run()
