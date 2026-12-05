import csv
import hashlib
import io
import json
import os
import platform
import statistics
import subprocess
import tempfile
from collections import defaultdict
from datetime import datetime
from html import escape
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SOURCES = {'Iteratif': PROJECT / 'main(iteratif).cpp',
           'Rekursif': PROJECT / 'main(rekursif).cpp'}
DATA = PROJECT / 'facebook_combined.txt'
FLAGS = ['-std=c++11', '-O2', '-Wall', '-Wextra', '-Wpedantic']
SIZES = [10, 25, 50, 100, 200, 400]
EXPECTED = [('prefix', 107, 1684, n, n) for n in SIZES] + [('cek_awal', 0, 1, 347, 17)]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def chart(rows):
    width, height = 1020, 540
    left, right, top, bottom = 104, 946, 108, 438
    data = [r for r in rows if r['kasus'] == 'prefix']
    cap = max(max(r['median_iteratif_us'], r['median_rekursif_us']) for r in data)
    step = next(v * 10 ** p for p in range(-3, 9) for v in (1, 2, 2.5, 5) if 5 * v * 10 ** p >= cap)
    ymax = 5 * step
    x = lambda n: left + (n - SIZES[0]) / (SIZES[-1] - SIZES[0]) * (right - left)
    y = lambda t: bottom - t / ymax * (bottom - top)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="judul deskripsi">',
           '<title id="judul">Running time LCS iteratif dan rekursif</title>',
           '<desc id="deskripsi">Median durasi untuk enam ukuran daftar teman, masing-masing 25 pengukuran per metode.</desc>',
           '<rect width="100%" height="100%" fill="#ffffff"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#172638">']

    def text(px, py, label, size=17, extra=''):
        out.append(f'<text x="{px}" y="{py}" font-size="{size}" {extra}>{escape(str(label))}</text>')

    text(38, 44, 'Running time LCS iteratif dan rekursif', 29, 'font-weight="700"')
    text(38, 73, 'Facebook Ego Network | Akun 107 dan 1684 | Median dari 25 pengukuran per metode', 17)
    text(104, 98, 'Waktu per panggilan LCS (µs)', 15)
    for j in range(6):
        val = j * step
        yy = y(val)
        out.append(f'<path d="M{left},{yy:.2f}H{right}" stroke="#dbe3e8"/>')
        text(left - 12, yy + 5, f'{val:g}', 15, 'text-anchor="end"')
    out.append(f'<path d="M{left},{top}V{bottom}H{right}" fill="none" stroke="#526579"/>')
    for k in SIZES:
        xx = x(k)
        out.append(f'<path d="M{xx:.2f},{bottom}v6" stroke="#526579"/>')
        text(xx, bottom + 24, k, 14, 'text-anchor="middle"')
    for key, label, color, dashed, lx in [('iteratif', 'Iteratif', '#18527e', False, 360),
                                            ('rekursif', 'Rekursif (memoization)', '#a43f1a', True, 493)]:
        points = [(x(r['m']), y(r[f'median_{key}_us'])) for r in data]
        coords = ' '.join(f'{px:.2f},{py:.2f}' for px, py in points)
        dash = ' stroke-dasharray="8 5"' if dashed else ''
        out.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="3"{dash}/>')
        for px, py in points:
            if dashed:
                out.append(f'<rect x="{px - 4:.2f}" y="{py - 4:.2f}" width="8" height="8" fill="{color}"/>')
            else:
                out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="4.5" fill="{color}"/>')
        out.append(f'<path d="M{lx},512h27" stroke="{color}" stroke-width="3"{dash}/>')
        text(lx + 34, 518, label, 16)
    text((left + right) // 2, 491, 'Jumlah teman per daftar (m = n)', 17, 'text-anchor="middle"')
    out.append('</g></svg>')
    return '\n'.join(out)


def main():
    hashes = {p.name: sha256(p) for p in [*SOURCES.values(), DATA, HERE / 'benchmark.cpp']}
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        objects = []
        for label, source in SOURCES.items():
            obj = work / f'{label}.o'
            # Rename symbols at compile time so both originals stay unchanged.
            subprocess.run(['g++', *FLAGS, f'-DLCS=LCS{label}',
                            f'-Dmain=main{label}', f'-DinputDataSet=inputDataSet{label}',
                            '-c', str(source), '-o', str(obj)], check=True)
            objects.append(str(obj))
        exe = work / 'benchmark'
        subprocess.run(['g++', *FLAGS, str(HERE / 'benchmark.cpp'), *objects, '-o', str(exe)], check=True)
        aff = sorted(os.sched_getaffinity(0)) if hasattr(os, 'sched_getaffinity') else []
        selected = aff[0] if aff else None
        if selected is not None:
            os.sched_setaffinity(0, {selected})
        try:
            raw = subprocess.check_output([str(exe), str(DATA)], text=True)
        finally:
            if selected is not None:
                os.sched_setaffinity(0, aff)

    groups = defaultdict(list)
    for r in csv.DictReader(io.StringIO(raw)):
        key = (r['kasus'], *(int(r[c]) for c in ('id_a', 'id_b', 'm', 'n')))
        groups[key].append(r)
    if list(groups) != EXPECTED or any(len(g) != 25 for g in groups.values()):
        raise ValueError('Kasus/ulangan benchmark tidak lengkap')

    rows = []
    for (kasus, id_a, id_b, m, n), g in groups.items():
        lcs = {int(r['panjang_lcs']) for r in g}
        if len(lcs) != 1 or [int(r['ulangan']) for r in g] != list(range(1, 26)):
            raise ValueError('Hasil LCS atau urutan ulangan tidak konsisten')
        row = dict(kasus=kasus, id_a=id_a, id_b=id_b, m=m, n=n, ulangan=len(g), panjang_lcs=lcs.pop())
        for method in ('iteratif', 'rekursif'):
            samples = [float(r[f'{method}_us']) for r in g]
            if not all(0 < t < float('inf') for t in samples):
                raise ValueError('Durasi tidak valid')
            row[f'median_{method}_us'] = statistics.median(samples)
            row[f'min_{method}_us'] = min(samples)
            row[f'max_{method}_us'] = max(samples)
        row['rasio_rekursif_per_iteratif'] = round(row['median_rekursif_us'] / row['median_iteratif_us'], 6)
        rows.append(row)

    cpu = next((line.partition(':')[2].strip() for line in Path('/proc/cpuinfo').read_text().splitlines()
                if line.startswith('model name')), '') if Path('/proc/cpuinfo').exists() else ''
    meta = dict(timestamp=datetime.now().astimezone().isoformat(timespec='seconds'),
                platform=platform.platform(), cpu=cpu, logical_cpu=selected,
                compiler=subprocess.check_output(['g++', '--version'], text=True).splitlines()[0],
                flags=FLAGS, file_sha256=hashes, pemanasan_per_metode=5, ulangan_per_metode=25)
    (HERE / 'hasil_mentah.csv').write_text(raw, encoding='utf-8')
    with (HERE / 'ringkasan.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (HERE / 'grafik_lcs.svg').write_text(chart(rows), encoding='utf-8')
    (HERE / 'lingkungan.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    print(f'{sum(map(len, groups.values()))} ulangan berpasangan; seluruh LCS cocok dengan irisan.')
    for r in rows:
        print(f"{r['m']}x{r['n']} LCS={r['panjang_lcs']} iteratif={r['median_iteratif_us']:.3f} µs rekursif={r['median_rekursif_us']:.3f} µs rasio={r['rasio_rekursif_per_iteratif']:.2f}x")


if __name__ == '__main__':
    main()
