# Tubes AKA Kelompok 2: LCS pada daftar pertemanan Facebook

Topik 172. Aplikasi membandingkan daftar teman dua akun anonim dengan Longest Common Subsequence (LCS) iteratif dan rekursif dengan memoization. Setelah kedua daftar ID unik diurutkan, panjang LCS sama dengan jumlah teman bersama. Skor Sørensen–Dice dihitung dari panjang LCS dan ukuran kedua daftar yang dipakai.

## Menjalankan demo

Butuh Python 3.8+ dan `g++` dengan dukungan C++11. Tidak perlu `pip install` atau Node.js. Jalankan dari folder utama proyek.

1. Kalau `facebook_combined.txt` belum ada, unduh [arsip resmi Stanford SNAP](https://snap.stanford.edu/data/facebook_combined.txt.gz), lalu ekstrak file `.txt` ke folder yang sama dengan `README.md`. Untuk Linux:

   ```sh
   curl -fsSL -o facebook_combined.txt.gz https://snap.stanford.edu/data/facebook_combined.txt.gz && gzip -d facebook_combined.txt.gz
   ```

2. Jalankan `python app/server.py`, lalu buka [http://127.0.0.1:8765](http://127.0.0.1:8765). Jika port itu sudah dipakai, jalankan `python app/server.py --port 8766` dan buka alamat yang tercetak di terminal.
3. Pilih **Akun 0 dan 1**, biarkan ukuran daftar kosong, lalu pilih **Bandingkan keduanya** dan klik **Hitung LCS**. Hasilnya **LCS 16** dan **Dice 8,79%**. Preset **400 × 400** memakai potongan daftar akun 107 dan 1684, dengan hasil **LCS 4** dan **Dice 1,00%**.

Demo berjalan lokal dan tidak perlu internet setelah dataset tersedia. Hentikan server dengan `Ctrl+C`.

## Source code dan hasil eksperimen

- `main(iteratif).cpp` dan `main(rekursif).cpp` berisi implementasi asli. Aplikasi memanggil kedua fungsi C++ dari `app/worker.cpp` tanpa menulis ulang algoritmanya.
- `app/` berisi antarmuka dengan pilihan metode dan ukuran input, tabel waktu, grafik uji langsung, dan tampilan benchmark tersimpan. Uji langsung menampilkan median 11 pengukuran setelah 3 pemanasan.
- [`benchmark/ringkasan.csv`](benchmark/ringkasan.csv) dan [`benchmark/grafik_lcs.svg`](benchmark/grafik_lcs.svg) adalah snapshot yang sama untuk poster. Akun 107 dan 1684 diuji dengan 10, 25, 50, 100, 200, dan 400 ID pertama dari masing-masing daftar terurut. Data ulangan ada di [`hasil_mentah.csv`](benchmark/hasil_mentah.csv); konfigurasi dan hash ada di [`lingkungan.json`](benchmark/lingkungan.json).

Benchmark mengukur durasi pemanggilan LCS, termasuk alokasi, inisialisasi, dan pelepasan tabel, tetapi tidak termasuk baca dataset atau sorting. Kedua metode menerima input yang sama dan dikompilasi dengan opsi yang sama (`g++ -std=c++11 -O2`). Setelah 5 pemanasan, tiap metode diukur 25 kali dengan urutan bergantian; grafik memakai median. Pada keenam ukuran yang diuji, median iteratif lebih rendah. Pada 400 × 400, mediannya 140,555 µs (iteratif) dan 1.177,062 µs (rekursif). Itu hasil pada input dan lingkungan uji ini, bukan klaim bahwa iteratif selalu lebih cepat.

Kompleksitas waktu kedua implementasi adalah `O(m × n)` untuk panjang daftar `m` dan `n`. Iteratif mengisi `m × n` sel. Rekursif menyimpan hasil tiap state yang dihitung agar tidak menghitungnya ulang, tetapi tetap menginisialisasi seluruh tabel memo.

Untuk mengulang eksperimen, jalankan `python benchmark/jalankan.py` dari folder utama. Gunakan salinan kerja jika ingin mempertahankan angka untuk poster, karena perintah ini memperbarui CSV, SVG, dan metadata benchmark.

**Sumber data:** [Stanford SNAP: Social Circles: Facebook](https://snap.stanford.edu/data/ego-Facebook.html), J. McAuley dan J. Leskovec, *Learning to Discover Social Circles in Ego Networks*, NIPS 2012.
