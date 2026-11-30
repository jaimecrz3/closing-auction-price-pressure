"""Replay the frozen study in a disposable workspace; never rebuild raw sources.

Run: python -I -B reproduce_project2_results.py --report <receipt.json>
Requires the delivered delivery_manifest.csv and installed requirements.txt.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
RTOL, ATOL = 1e-10, 1e-12


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, required=True,
                        help='Write a receipt outside the immutable delivery directory.')
    args = parser.parse_args()
    if args.report.resolve().is_relative_to(BASE):
        parser.error('Receipt must be outside the delivered bundle.')
    receipt = {'status': 'FAIL', 'bundle': str(BASE), 'rtol': RTOL, 'atol': ATOL}
    try:
        import numpy as np
        import pandas as pd
        from PIL import Image
        import matplotlib
        receipt['versions'] = {k: v for k, v in [
            ('python', sys.version), ('numpy', np.__version__),
            ('pandas', pd.__version__), ('matplotlib', matplotlib.__version__)]}
        with (BASE / 'delivery_manifest.csv').open(newline='', encoding='utf-8') as stream:
            records = list(csv.DictReader(stream))
        if not records or len({r['relative_path'] for r in records}) != len(records):
            raise ValueError('Empty or duplicate manifest entries')
        for row in records:
            path = (BASE / row['relative_path']).resolve()
            if not path.is_relative_to(BASE) or not path.is_file():
                raise ValueError(f'Missing or unsafe manifest path: {path}')
            if path.stat().st_size != int(row['size_bytes']) or sha(path) != row['sha256']:
                raise ValueError(f'Integrity mismatch: {row["relative_path"]}')
        # Drive Desktop creates desktop.ini metadata asynchronously in folders.
        actual = {p.relative_to(BASE).as_posix() for p in BASE.rglob('*')
                  if p.is_file() and p.name.lower() != 'desktop.ini'}
        if actual != {r['relative_path'] for r in records} | {'delivery_manifest.csv'}:
            raise ValueError('Unmanifested or missing bundle files')
        receipt['manifest_files_verified'] = len(records)
        reference = BASE / 'outputs/empirical'
        saved = json.loads((reference / 'estimation_run.json').read_text())
        for rel, key in [('data/analytic/full_analytical_panel.csv', 'panel_sha256'),
                         ('reports/final_empirical_specification.md', 'spec_sha256')]:
            if sha(BASE / rel) != saved[key]:
                raise ValueError(f'Frozen input hash mismatch: {rel}')
        frame = pd.read_csv(BASE / 'data/analytic/full_analytical_panel.csv')
        equities = frame[frame.eligible_primary & frame.asset_type.eq('equity')]
        spy = frame[frame.eligible_primary & frame.symbol.eq('SPY')]
        assert len(equities) == 37160 and equities.symbol.nunique() == 15
        assert len(spy) == 2427
        assert equities.date.min() == '2016-01-04' and equities.date.max() == '2025-12-31'
        assert (saved['replicates_main'], saved['replicates_spy'], saved['seed'],
                saved['block_length'], saved['models']) == (499, 499, 20261121, 20, 41)
        receipt['sample'] = {'equity_days': len(equities), 'equities': 15,
                             'spy_days': len(spy), 'start': equities.date.min(),
                             'end': equities.date.max()}
        work = Path(tempfile.mkdtemp(prefix='project2_estimation_')).resolve()
        receipt['estimation_workspace'] = str(work)
        # All research code and inputs come from this delivery, not cwd/PYTHONPATH.
        for directory in ['src', 'scripts']:
            shutil.copytree(BASE / directory, work / directory)
        required = ['data/analytic/full_analytical_panel.csv',
                    'reports/final_empirical_specification.md',
                    'reports/timing_diagnostics/exchange_sessions_2010_2025.csv']
        for rel in required:
            target = work / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(BASE / rel, target)
        env = os.environ.copy()
        for variable in ['PYTHONPATH', 'PYTHONHOME', 'RISKLAB_DATA_ROOT']:
            env.pop(variable, None)
        env['MPLCONFIGDIR'] = str(work / 'matplotlib_config')
        for script in ['test_empirical_analysis.py', 'estimate_empirical_models.py']:
            launcher = ('import runpy,sys;sys.dont_write_bytecode=True;'
                        f'sys.path.insert(0,{str(work / "src")!r});'
                        f'runpy.run_path({str(work / "src" / script)!r},run_name="__main__")')
            command = [sys.executable, '-I', '-B', '-c', launcher]
            result = subprocess.run(command, cwd=work, env=env, text=True,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            (work / (script + '.log')).write_text(result.stdout, encoding='utf-8')
            print(result.stdout, end='', flush=True)
            if result.returncode:
                raise RuntimeError(f'{script} exit {result.returncode}; see {work}')
        generated = work / 'outputs/empirical'
        compared = []
        for filename in ['regression_coefficients.csv', 'block_bootstrap_intervals.csv',
                         'marginal_slopes.csv']:
            expected = pd.read_csv(reference / filename)
            observed = pd.read_csv(generated / filename)
            pd.testing.assert_frame_equal(expected, observed, check_exact=False,
                                          rtol=RTOL, atol=ATOL)
            compared.append(filename)
        for filename in ['main_bootstrap_coefficients.npy', 'spy_bootstrap_coefficients.npy']:
            np.testing.assert_allclose(np.load(generated / filename),
                                       np.load(reference / filename), rtol=RTOL, atol=ATOL)
            compared.append(filename)
        if json.loads((generated / 'estimation_run.json').read_text()) != saved:
            raise ValueError('Estimation settings/input metadata differ')
        # PNG metadata may differ; validate the actual plotted pixels.
        for filename in ['reversal_heterogeneity.png', 'auction_moderation.png', 'robustness.png']:
            with Image.open(reference / 'figures' / filename) as a, Image.open(generated / 'figures' / filename) as b:
                np.testing.assert_array_equal(np.asarray(a), np.asarray(b))
            compared.append('figures/' + filename)
        coeff = pd.read_csv(generated / 'regression_coefficients.csv')
        intervals = pd.read_csv(generated / 'block_bootstrap_intervals.csv')
        receipt.update(status='PASS', models=41, tests_passed=5,
                       compared_outputs=compared, missing_dependency_count=0,
                       primary_coefficients=coeff[coeff.model.eq('Primary_10m_split_only')].to_dict('records'),
                       bootstrap_intervals=intervals.to_dict('records'),
                       raw_source_reconstruction_tested=False)
    except Exception as error:
        receipt['error'] = f'{type(error).__name__}: {error}'
        print(receipt['error'], file=sys.stderr)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(f"{receipt['status']}: receipt {args.report}")
    return 0 if receipt['status'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
