"""
LDR lite - OpenMC statepoint post-processing (Task 3)
=====================================================

Run AFTER an OpenMC run. Reads the newest statepoint.*.h5 in the working
directory and reports:
  - keff vs the VTT Serpent reference (ARO 1.09395, critical state 1.00083);
  - the 37 assembly powers (normalized) as a 7x7 map, compared to VTT Serpent;
  - the radial pin-power map (PNG);
  - the axial power distribution on the 18-cell benchmark mesh (PNG + values),
    compared to VTT Serpent.

For a rod-worth run, pass the ARO keff so the worth is computed and compared:
    python ldr_postprocess.py --aro 1.0937 --group R3
(the script reads the rodded keff from the current statepoint).

Requires: openmc (for StatePoint), numpy, matplotlib (installed by the Actions workflow).
"""

import argparse
import glob
import json
import os
import numpy as np

import openmc

from ldr_lite_openmc import REFERENCE_300K, rod_worth_pcm
from ldr_lite_lattice import CORE_LOADING_FIG4


def newest_statepoint(path='.'):
    files = glob.glob(os.path.join(path, 'statepoint.*.h5'))
    if not files:
        raise FileNotFoundError('No statepoint.*.h5 found in ' + os.path.abspath(path))
    return max(files, key=os.path.getmtime)


def load_reference():
    here = os.path.dirname(os.path.abspath(__file__))
    for d in (os.path.join(here, 'reference'), os.path.join(here, '..', 'reference')):
        f = os.path.join(d, 'vtt_task3_results.json')
        if os.path.exists(f):
            with open(f) as fh:
                return json.load(fh)['serpent']
    return None


def compare_assembly(a_norm, fuel, ref_list):
    """Compare to VTT Serpent assembly powers (37, row-major over the loading mask)."""
    mine = [a_norm[r, c] for r in range(7) for c in range(7) if fuel[r, c]]
    ref = np.array(ref_list)
    mine = np.array(mine)
    d = (mine / ref - 1.0) * 100.0
    print(f'  vs VTT Serpent: RMS {np.sqrt((d ** 2).mean()):.2f} %, '
          f'max |diff| {np.abs(d).max():.2f} % (assembly {int(np.abs(d).argmax()) + 1})')


def mesh_2d(tally, nx, ny):
    """Return a (ny, nx) array from a 2D mesh tally (x varies fastest)."""
    data = tally.mean.ravel()
    return data.reshape((ny, nx))


def report_entropy(sp):
    """Shannon entropy: source-convergence check. A drift of the active-batch
    entropy (or an inactive phase still moving at its end) means the power
    distribution is not converged even if keff looks stable."""
    try:
        h = np.array(sp.entropy, dtype=float)
    except Exception:
        h = np.array([])
    if h.size < 20:
        print('\nShannon entropy: not available')
        return
    n_in = int(sp.n_inactive)
    act = h[n_in:]
    half = len(act) // 2
    tail = h[max(0, n_in - 20):n_in]
    print(f'\nShannon entropy: batch 1 {h[0]:.4f}; last 20 inactive {tail.mean():.4f}; '
          f'active 1st half {act[:half].mean():.4f}, 2nd half {act[half:].mean():.4f}; '
          f'active std {act.std():.4f}')
    drift = abs(act[half:].mean() - act[:half].mean())
    flag = 'OK' if drift < 3 * act.std() / np.sqrt(max(half, 1)) * np.sqrt(2) else 'DRIFT: source not converged'
    print(f'  active-batch half-to-half drift {drift:.4f} -> {flag}')
    gap = abs(act[:half].mean() - tail.mean())
    if gap > 3 * act.std():
        print(f'  WARNING: entropy still {gap:.4f} away from its active level at the end of '
              f'the inactive phase; inactive batches too few')


def symmetry_check(a_norm, fuel):
    """The loading and rod map have 4-fold symmetry, so a converged power map
    must too. Report the largest deviation from the 4-fold average."""
    sym = (a_norm + np.rot90(a_norm) + np.rot90(a_norm, 2) + np.rot90(a_norm, 3)) / 4.0
    dev = np.where(fuel > 0, (a_norm / np.where(sym > 0, sym, 1.0) - 1.0) * 100.0, 0.0)
    print(f'  4-fold symmetry: max deviation from symmetric average {np.abs(dev).max():.2f} % '
          f'(statistical noise alone should be well below 1 %)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default=None, help='statepoint file (default: newest)')
    ap.add_argument('--aro', type=float, default=None,
                    help='ARO keff, to compute rod worth from this rodded run')
    ap.add_argument('--group', default=None, help='CR group name for worth comparison')
    ap.add_argument('--critical', action='store_true',
                    help='critically rodded state (Table 6): report reactivity vs k=1')
    args = ap.parse_args()

    sp_file = args.file or newest_statepoint()
    print(f'Reading {sp_file}')
    sp = openmc.StatePoint(sp_file)

    k = sp.keff
    kn, ks = float(k.nominal_value), float(k.std_dev)
    print(f'\nkeff = {kn:.5f} +/- {ks:.5f}')

    report_entropy(sp)

    state = 'critical' if args.critical else 'aro'
    # power distributions are compared only for the ARO and critically rodded states
    ref_all = load_reference() if (args.critical or args.aro is None) else None
    if args.critical:
        refk = REFERENCE_300K['keff_critical']
        dk = (kn - refk) / (kn * refk) * 1e5
        print(f'critically rodded state (Table 6): VTT Serpent keff = {refk:.5f}')
        print(f'difference         = {dk:+.0f} pcm (OpenMC statistical error '
              f'~{ks / kn ** 2 * 1e5:.0f} pcm; Serpent error not given)')
    elif args.aro is None:
        refk = REFERENCE_300K['keff_aro']
        dk = (kn - refk) / (kn * refk) * 1e5
        print(f'VTT Serpent ARO keff = {refk:.5f} (JEFF-3.2, spec R2)')
        print(f'difference         = {dk:+.0f} pcm (OpenMC statistical error '
              f'~{ks / kn ** 2 * 1e5:.0f} pcm; Serpent error not given)')
    else:
        worth = rod_worth_pcm(args.aro, kn)
        print(f'ARO keff (given)   = {args.aro:.5f}')
        print(f'rod worth          = {worth:.0f} pcm')
        if args.group and args.group in REFERENCE_300K['rod_worth_pcm']:
            vals = REFERENCE_300K['rod_worth_pcm'][args.group]
            print(f'VTT Serpent {args.group} worth = {vals[0]:.1f} pcm')
            print(f'difference vs Serpent = {worth - vals[0]:+.0f} pcm')

    # ----- tallies -----
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except Exception:
        plt = None

    # assembly powers (7x7)
    try:
        t = sp.get_tally(name='assembly_power')
        a = mesh_2d(t, 7, 7)
        fuel = np.array([[1.0 if CORE_LOADING_FIG4[r][c] else 0.0 for c in range(7)]
                         for r in range(7)])
        a = a * fuel
        if a.sum() > 0:
            a_norm = a / a[fuel > 0].mean()
            print('\nAssembly power (normalized to mean, row 0 = top):')
            for r in range(7):
                print('  ' + ' '.join(f'{a_norm[r, c]:5.2f}' if fuel[r, c] else '  .  '
                                      for c in range(7)))
            symmetry_check(a_norm, fuel)
            if ref_all:
                compare_assembly(a_norm, fuel, ref_all['assembly_norm_' + state])
            if plt:
                fig, ax = plt.subplots(figsize=(5, 5))
                im = ax.imshow(np.ma.masked_where(fuel == 0, a_norm), cmap='inferno')
                ax.set_title('Assembly power (normalized)')
                fig.colorbar(im); ax.axis('off')
                fig.savefig('post_assembly_power.png', dpi=130, bbox_inches='tight')
                print('  -> post_assembly_power.png')
    except Exception as e:
        print('assembly_power tally not read:', e)

    # radial pin power (119x119)
    try:
        t = sp.get_tally(name='radial_pin_power')
        p = mesh_2d(t, 119, 119)
        if plt and p.sum() > 0:
            pm = np.ma.masked_where(p <= 0, p / p[p > 0].mean())
            fig, ax = plt.subplots(figsize=(5.5, 5))
            im = ax.imshow(pm, cmap='inferno')
            ax.set_title('Radial pin power (normalized)')
            fig.colorbar(im); ax.axis('off')
            fig.savefig('post_radial_pin_power.png', dpi=140, bbox_inches='tight')
            print('  -> post_radial_pin_power.png')
    except Exception as e:
        print('radial_pin_power tally not read:', e)

    # axial power (18)
    try:
        t = sp.get_tally(name='axial_power')
        z = t.mean.ravel()
        if z.sum() > 0:
            # The benchmark mesh is non-uniform (cells 1 and 10 are 5.715 cm,
            # the rest 5.535625 cm), so normalize per unit height.
            from ldr_lite_lattice import AXIAL_MESH_EDGES as _E
            widths = np.diff(np.array(_E))
            z = z / widths
            z_norm = z / (z * widths).sum() * widths.sum()
            print('\nAxial power per unit height (bottom -> top, normalized to mean):')
            print('  ' + ' '.join(f'{v:.2f}' for v in z_norm))
            if ref_all:
                zr = np.array(ref_all['axial_norm_' + state])
                dz = (z_norm / zr - 1.0) * 100.0
                print(f'  vs VTT Serpent: RMS {np.sqrt((dz ** 2).mean()):.2f} %, '
                      f'max |diff| {np.abs(dz).max():.2f} % (cell {int(np.abs(dz).argmax()) + 1})')
                print('  per-cell diff % : ' + ' '.join(f'{v:+.1f}' for v in dz))
            if plt:
                from ldr_lite_lattice import AXIAL_MESH_EDGES
                centers = [(AXIAL_MESH_EDGES[i] + AXIAL_MESH_EDGES[i + 1]) / 2
                           for i in range(len(z_norm))]
                fig, ax = plt.subplots(figsize=(4.5, 5))
                ax.plot(z_norm, centers, '-o')
                ax.set_xlabel('relative power'); ax.set_ylabel('height (cm)')
                ax.set_title('Axial power distribution')
                ax.grid(alpha=0.3)
                fig.savefig('post_axial_power.png', dpi=130, bbox_inches='tight')
                print('  -> post_axial_power.png')
    except Exception as e:
        print('axial_power tally not read:', e)

    print('\nReminder: ARO (no rods) gives a near-symmetric cosine axial shape, '
          'NOT the bottom-peaked Fig 7 profile (that is HFP with rods partly in).')


if __name__ == '__main__':
    main()
