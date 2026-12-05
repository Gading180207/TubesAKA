import argparse
import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


APP = Path(__file__).resolve().parent
PROJECT = APP.parent
LIMIT = 1500
METHODS = {'iteratif': (1, ('iteratif',)), 'rekursif': (2, ('rekursif',)),
           'keduanya': (3, ('iteratif', 'rekursif'))}
BENCHMARK_CSV = PROJECT / 'benchmark/ringkasan.csv'
STATIC = {
    '/': (APP / 'index.html', 'text/html; charset=utf-8'),
    '/style.css': (APP / 'style.css', 'text/css; charset=utf-8'),
    '/app.js': (APP / 'app.js', 'text/javascript; charset=utf-8'),
    '/benchmark/grafik.svg': (PROJECT / 'benchmark/grafik_lcs.svg', 'image/svg+xml'),
    '/benchmark/ringkasan.csv': (BENCHMARK_CSV, 'text/csv; charset=utf-8'),
}


def tabel_benchmark():
    baris = []
    with BENCHMARK_CSV.open(encoding='utf-8', newline='') as sumber:
        for data in csv.DictReader(sumber):
            if data['kasus'] != 'prefix':
                continue
            m, n = int(data['m']), int(data['n'])
            it = float(data['median_iteratif_us'])
            rek = float(data['median_rekursif_us'])
            if m < 1 or m != n or not all(math.isfinite(t) and t > 0 for t in (it, rek)):
                raise ValueError('Baris benchmark tidak valid.')
            waktu_it = f'{it:.3f}'.replace('.', ',')
            waktu_rek = f'{rek:.3f}'.replace('.', ',')
            baris.append(f'<tr><th scope="row">{m}</th><td>{waktu_it}</td><td>{waktu_rek}</td></tr>')
    if not baris:
        raise ValueError('Ringkasan benchmark kosong.')
    return '\n'.join(baris)


def baca_dataset():
    akun = defaultdict(set)
    with (PROJECT / 'facebook_combined.txt').open(encoding='utf-8') as file:
        for nomor, baris in enumerate(file, 1):
            if not baris.strip():
                continue
            try:
                kiri, kanan = map(int, baris.split())
                if not (0 <= kiri <= 2147483647 and 0 <= kanan <= 2147483647 and kiri != kanan):
                    raise ValueError
            except ValueError:
                raise ValueError(f'Pasangan ID tidak valid pada baris {nomor} dataset.') from None
            akun[kiri].add(kanan)
            akun[kanan].add(kiri)
    if not akun:
        raise ValueError('Dataset kosong.')
    return {id_akun: tuple(sorted(teman)) for id_akun, teman in akun.items()}


def build(folder):
    flags = ['g++', '-std=c++11', '-O2', '-Wall', '-Wextra', '-Wpedantic']
    objek = []
    for varian in ('Iteratif', 'Rekursif'):
        hasil = folder / (varian + '.o')
        # Nama dibuat unik saat kompilasi, tanpa menyunting source asli.
        subprocess.run([*flags, f'-Dmain=main{varian}', f'-DinputDataSet=inputDataSet{varian}',
                        f'-DLCS=LCS{varian}', '-c', str(PROJECT / f'main({varian.lower()}).cpp'),
                        '-o', str(hasil)], check=True, timeout=30)
        objek.append(str(hasil))
    worker = folder / ('lcs-worker.exe' if os.name == 'nt' else 'lcs-worker')
    subprocess.run([*flags, str(APP / 'worker.cpp'), *objek, '-o', str(worker)],
                   check=True, timeout=30)
    return worker


def bandingkan(data, akun, worker):
    if not isinstance(data, dict):
        raise ValueError('Input perbandingan harus berupa objek JSON.')
    id_a, id_b = data.get('id_a'), data.get('id_b')
    for id_akun, nama in ((id_a, 'A'), (id_b, 'B')):
        if type(id_akun) is not int or not 0 <= id_akun <= 2147483647:
            raise ValueError(f'ID akun {nama} harus bilangan bulat nonnegatif.')
        if id_akun not in akun:
            raise ValueError(f'ID akun {nama} ({id_akun}) tidak ada di dataset.')
    mode = data.get('mode')
    if not isinstance(mode, str) or mode not in METHODS:
        raise ValueError('Pilih iteratif, rekursif, atau keduanya.')

    A, B = akun[id_a], akun[id_b]
    jumlah_a, jumlah_b = len(A), len(B)
    m, n = data.get('m'), data.get('n')
    m = jumlah_a if m is None else m
    n = jumlah_b if n is None else n
    for ukuran, jumlah, nama in ((m, jumlah_a, 'A'), (n, jumlah_b, 'B')):
        batas = min(jumlah, LIMIT)
        if type(ukuran) is not int or not 1 <= ukuran <= batas:
            raise ValueError(f'Ukuran daftar {nama} harus antara 1 dan {batas}.')

    mode_angka, nama_metode = METHODS[mode]
    masukan = ' '.join(str(angka) for angka in (mode_angka, m, n, *A[:m], *B[:n]))
    hasil = subprocess.run([str(worker)], input=masukan, capture_output=True, text=True, timeout=8)
    if hasil.returncode != 0:
        raise RuntimeError(hasil.stderr.strip() or 'Fungsi LCS gagal dijalankan.')
    try:
        panjang, ulangan, *durasi = hasil.stdout.split()
        panjang, ulangan = int(panjang), int(ulangan)
        waktu = [float(nilai) for nilai in durasi]
        if (not 0 <= panjang <= min(m, n) or ulangan != 11 or len(waktu) != len(nama_metode)
                or any(not math.isfinite(nilai) or nilai <= 0 for nilai in waktu)):
            raise ValueError
    except ValueError:
        raise RuntimeError('Keluaran pengukuran tidak valid.') from None
    return dict(id_a=id_a, id_b=id_b, m=m, n=n, jumlah_a=jumlah_a, jumlah_b=jumlah_b,
                panjang_lcs=panjang, skor_persen=200 * panjang / (m + n), ulangan=ulangan,
                waktu_us=dict(zip(nama_metode, waktu)))


class DemoHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def balas(self, status, isi, tipe):
        self.send_response(status)
        self.send_header('Content-Type', tipe)
        self.send_header('Content-Length', str(len(isi)))
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Security-Policy', "default-src 'self'; style-src 'self' 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        if isi:
            self.wfile.write(isi)

    def json(self, status, isi):
        self.balas(status, json.dumps(isi, ensure_ascii=False, allow_nan=False).encode('utf-8'),
                   'application/json; charset=utf-8')

    def host_local(self):
        return self.headers.get('Host') == f'127.0.0.1:{self.server.server_port}'

    def do_GET(self):
        if not self.host_local():
            self.json(403, {'error': 'Buka aplikasi melalui alamat 127.0.0.1 yang tercetak di terminal.'})
            return
        if self.path == '/favicon.ico':
            self.balas(204, b'', 'image/x-icon')
            return
        entry = STATIC.get(self.path)
        if entry is None:
            self.json(404, {'error': 'Halaman tidak ditemukan.'})
            return
        path, tipe = entry
        try:
            isi = path.read_bytes()
        except OSError:
            self.json(404, {'error': 'Berkas tidak ditemukan.'})
            return
        if self.path == '/':
            try:
                tabel = tabel_benchmark()
            except (OSError, csv.Error, ValueError, KeyError, TypeError):
                tabel = '<tr><td colspan="3">Tabel tidak tersedia. Periksa ringkasan.csv di folder benchmark.</td></tr>'
            isi = isi.replace(b'<!-- baris-benchmark -->', tabel.encode('utf-8'), 1)
        self.balas(200, isi, tipe)

    def do_POST(self):
        asal = self.headers.get('Origin')
        if not self.host_local() or (asal is not None and asal != f'http://{self.headers.get("Host")}'):
            self.json(403, {'error': 'Jalankan perbandingan dari halaman demo lokal.'})
            return
        if self.path != '/api/bandingkan':
            self.json(404, {'error': 'Halaman tidak ditemukan.'})
            return
        if self.headers.get_content_type() != 'application/json':
            self.json(415, {'error': 'Gunakan input JSON.'})
            return
        try:
            panjang = int(self.headers.get('Content-Length', '0'))
            if not 1 <= panjang <= 1024:
                raise ValueError
            input_json = json.loads(self.rfile.read(panjang))
        except (ValueError, RecursionError):
            self.json(400, {'error': 'Input JSON tidak valid.'})
            return
        try:
            hasil = bandingkan(input_json, self.server.akun, self.server.worker)
        except ValueError as error:
            self.json(400, {'error': str(error)})
        except subprocess.TimeoutExpired:
            self.json(503, {'error': 'Pengukuran terlalu lama. Coba kurangi ukuran daftar.'})
        except (RuntimeError, OSError) as error:
            print(f'Gagal mengukur LCS: {error}', file=sys.stderr)
            self.json(500, {'error': 'Pengukuran LCS gagal. Lihat pesan di terminal.'})
        else:
            self.json(200, hasil)


def main():
    parser = argparse.ArgumentParser(description='Jalankan demo LCS lokal.')
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error('Port harus di antara 0 dan 65535.')
    try:
        akun = baca_dataset()
        with tempfile.TemporaryDirectory(prefix='aka-lcs-') as folder:
            worker = build(Path(folder))
            with ThreadingHTTPServer(('127.0.0.1', args.port), DemoHandler) as server:
                server.akun = akun
                server.worker = worker
                print(f'Buka http://127.0.0.1:{server.server_port}', flush=True)
                try:
                    server.serve_forever()
                except KeyboardInterrupt:
                    print('\nDemo dihentikan.')
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f'Demo gagal dimulai: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
