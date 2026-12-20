# LCS pada daftar teman Facebook

Akun 0 dan 1 punya **16 teman bersama**. Seberapa cepat dua algoritma menemukan hasil yang sama dari daftar berisi 347 dan 17 ID?

Aplikasi web ini membandingkan waktu eksekusi *Longest Common Subsequence* (LCS) iteratif dan rekursif dengan *memoization* menggunakan Go dan data [Stanford SNAP](https://snap.stanford.edu/data/ego-Facebook.html).

[Jalankan aplikasi](#menjalankan-aplikasi) · [Hasil benchmark](#hasil-benchmark) · [Kode LCS](lcs.go) · [Referensi](#referensi)

![Uji langsung akun 0 dan 1: diagram menunjukkan 331 teman hanya di A, 16 teman bersama, dan 1 teman hanya di B. Skor Dice 8,79%.](docs/images/uji-langsung.png)

## Menjalankan aplikasi

Siapkan Git, [Go 1.22 atau lebih baru](https://go.dev/doc/install), dan koneksi internet untuk unduhan pertama. Aplikasi hanya memakai pustaka standar Go.

```sh
git clone https://github.com/Gading180207/TubesAKA.git
cd TubesAKA
go run . -unduh
```

Buka <http://127.0.0.1:8765> di browser. Tekan `Ctrl+C` di terminal untuk menghentikan server. Setelah dataset tersedia, jalankan `go run .` dari folder yang sama tanpa koneksi internet.

<details>
<summary>Jika port 8765 sudah dipakai atau unduhan otomatis gagal</summary>

- **Ganti port.** Jalankan `go run . -unduh -port 8766`, lalu buka <http://127.0.0.1:8766>.
- **Unduh manual.** Ekstrak [facebook_combined.txt.gz](https://snap.stanford.edu/data/facebook_combined.txt.gz) dan letakkan `facebook_combined.txt` di sebelah `go.mod`. Jalankan `go run .`.

Opsi `-unduh` hanya mengambil dataset jika berkasnya belum ada.

</details>

### Coba dua akun

Di tab **Uji langsung**, pilih **Daftar lengkap · 0 dan 1**, pilih **Keduanya**, lalu klik **Hitung LCS**.

Untuk mencoba akun lain, pilih **Masukkan sendiri**. Kosongkan batas A dan B untuk memakai seluruh daftar, atau isi `m` dan `n` untuk mengambil sejumlah ID pertama dari tiap daftar terurut.

| Hasil untuk akun 0 dan 1 | Nilai |
| --- | ---: |
| Jumlah teman A | 347 |
| Jumlah teman B | 17 |
| Panjang LCS | 16 |
| Kemiripan Dice | 8,79% |

**Mengapa hanya 8,79%?** Meski 16 dari 17 teman B juga berteman dengan A, skor Dice memperhitungkan 331 teman yang hanya ada di A. Baca jumlah teman dari angka pada diagram, bukan luas lingkaran.

`Dice = 2 × LCS / (m + n) × 100% = 2 × 16 / (347 + 17) × 100% ≈ 8,79%`

## Hasil benchmark

Untuk akun **107 dan 1684**, metode iteratif lebih cepat pada delapan ukuran yang diuji. Pada 700 ID per daftar, median waktu rekursi **4,86 kali** waktu iterasi (6,083 ms dibanding 1,252 ms).

![Grafik dan tabel median waktu untuk 50 hingga 700 ID per daftar. Selisih waktu antara kedua metode membesar seiring bertambahnya ukuran input.](docs/images/benchmark.png)

Hasilnya berbalik ketika 25 ID pertama dari akun **2123 dan 2275** identik. Rekursi hanya mengikuti diagonal tabel. Median waktunya **4,068 µs**, lebih singkat daripada iterasi yang mengisi seluruh tabel (5,540 µs).

Tab **Benchmark** dan poster memakai [hasil pengukuran tersimpan untuk 12 kasus](web/benchmark.csv). Tab **Uji langsung** mengukur ulang di komputer pengguna, jadi durasinya bisa berbeda dari gambar.

<details>
<summary>Metode pengukuran dan cara mengulang benchmark</summary>

Di [ukur.go](ukur.go), `time.Now()` dan `time.Since()` mengapit pemanggilan fungsi LCS. Waktu ini mencakup alokasi dan pengisian tabel. Program membaca dan mengurutkan data, memvalidasi hasil, serta menampilkan keluaran di luar pengukuran.

Setiap metode menjalani tiga pemanasan. Saat kedua metode diuji, urutan eksekusinya bergantian. Aplikasi mengambil median dari 11 pengukuran untuk uji langsung dan 25 untuk benchmark. CSV menyimpan mikrodetik (µs), sedangkan grafik menampilkan milidetik (ms).

Lingkungan pengukuran tersimpan: Go 1.27.4, Linux amd64, AMD Ryzen 7 5800H, satu CPU logis.

Setelah dataset tersedia, jalankan dari direktori proyek:

```sh
go test -v ./...
go run . -benchmark
```

Tanpa dataset, Go melewati `TestFacebook`. Perintah kedua mencetak hasil baru ke terminal tanpa menimpa CSV. Untuk memeriksa hasil, cocokkan ID akun, ukuran daftar, dan panjang LCS. Waktu eksekusi bergantung pada perangkat dan beban sistem.

</details>

## Cara kerja LCS

Program menghapus ID duplikat dan mengurutkan kedua daftar dengan aturan yang sama. Semua ID bersama muncul dalam urutan yang sama, sehingga panjang LCS sama dengan jumlah anggota irisan. Untuk urutan sembarang, sifat ini tidak selalu berlaku.

| Aspek | Iteratif | Rekursif |
| --- | --- | --- |
| Pendekatan | *Bottom-up* | *Top-down* dengan memo |
| Urutan perhitungan | Dari awalan terpendek | Dari dua daftar lengkap |
| Submasalah | Semua sel | Hanya yang dibutuhkan |
| Waktu total | Θ(mn) | Θ(mn) |
| Ruang tabel | Θ(mn) | Θ(mn) |

Jika dua ID sama, kedua metode menambah satu pada hasil diagonal. Jika berbeda, operator `>` membandingkan **panjang dua subsolusi**, bukan nilai ID. Untuk `m, n ≥ 1`, kedua fungsi tetap menyiapkan tabel penuh, meski rekursi hanya menelusuri diagonal pada daftar identik.

## Struktur proyek

| Berkas | Fungsi |
| --- | --- |
| [main.go](main.go) | Menjalankan server lokal dan menerima masukan dari browser. |
| [data.go](data.go) | Mengunduh dataset dan menyusun daftar teman. |
| [lcs.go](lcs.go) | Menghitung panjang LCS dengan kedua metode. |
| [ukur.go](ukur.go) | Mengukur durasi, memeriksa hasil, dan menghitung skor Dice. |
| [benchmark.go](benchmark.go) | Menjalankan kasus pembanding dan mencetak CSV. |
| [web/](web/) | Memuat antarmuka, grafik, dan data benchmark tersimpan. |
| [lcs_test.go](lcs_test.go), [web_test.go](web_test.go) | Menguji algoritma, pembacaan data, API, dan contoh akun. |

## Kelompok 2

Tugas Besar Analisis Kompleksitas Algoritma · Telkom University · IF-49-10 · Topik 172

| Anggota | Tanggung jawab algoritma |
| --- | --- |
| Rafi Putra Effendi | LCS iteratif |
| Gading Huga Pranata | LCS rekursif dengan memoization |

## Referensi

- J. McAuley dan J. Leskovec (2012). [Learning to Discover Social Circles in Ego Networks](https://snap.stanford.edu/data/ego-Facebook.html). Sumber data Facebook Ego Network.
- MIT 6.006. [Lecture 16: Dynamic Programming Subproblems](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/28461a74f81101874a13d9679a40584d_MIT6_006S20_lec16.pdf). Pembahasan LCS.
- Go. [Paket `time`](https://pkg.go.dev/time#Since). Pengukuran durasi eksekusi.
- [Kelompok 1 IF-49-10](https://github.com/AlthafTM/TubesAKA_Kelompok1_IF-49-10). Referensi format pseudocode dan perbandingan LCS pada teks sastra.
