"""
LDR lite - OpenMC statepoint post-processing (Task 3)
=====================================================

Run AFTER an OpenMC run. Reads the newest statepoint.*.h5 in the working
directory and reports:
  - keff vs the reference ARO value (1.08117);
  - the 37 assembly powers (normalized) as a 7x7 map;
  - the radial pin-power map (PNG);
  - the axial power distribution on the 18-cell benchmark mesh (PNG + values).

For a rod-worth run, pass the ARO keff so the worth is computed and compared:
    python ldr_postprocess.py --aro 1.0812 --group R3
(the script reads the rodded keff from the current statepoint).

Requires: openmc (for StatePoint), numpy, matplotlib. Runs inside the same
Termux OpenMC python environment used for the calculation.
"""

import argparse
import glob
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


def mesh_2d(tally, nx, ny):
    """Return a (ny, nx) array from a 2D mesh tally (x varies fastest)."""
    data = tally.mean.ravel()
    return data.reshape((ny, nx))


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

    ref = REFERENCE_300K['keff_aro']
    if args.critical:
        rho = (kn - 1.0) / kn * 1e5
        print(f'critically rodded state: reactivity vs k=1 = {rho:+.0f} pcm '
              '(spec Table 6 state should be near critical; no reference keff given)')
    elif args.aro is None:
        # treat this as the ARO run: compare to reference keff
        diff_pcm = (kn - ref) / (kn * ref) * 1e5
        print(f'reference ARO keff = {ref:.5f}  (UNVERIFIED source)')
        print(f'difference         = {diff_pcm:+.0f} pcm')
        print('note: with spacer grids and ENDF/B-VIII.0 the offset was ~+1000 pcm; '
              'JEFF-3.2 gave ~+1100 pcm, so the library does not explain it. '
              'Reference 1.08117 is a VTT Ants (nodal) tutorial value, not the MC reference.')
    else:
        worth = rod_worth_pcm(args.aro, kn)
        print(f'ARO keff (given)   = {args.aro:.5f}')
        print(f'rod worth          = {worth:.0f} pcm')
        if args.group and args.group in REFERENCE_300K['rod_worth_pcm']:
            vals = REFERENCE_300K['rod_worth_pcm'][args.group]
            print(f'reference {args.group} worth = {vals} pcm (VTT Ants nodal, '
                  'tutorial slides 2024; not the MC benchmark reference)')
            print(f'difference vs 1st   = {worth - vals[0]:+.0f} pcm')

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
            z_norm = z / z.mean()
            print('\nAxial power per unit height (bottom -> top, normalized to mean):')
            print('  ' + ' '.join(f'{v:.2f}' for v in z_norm))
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
