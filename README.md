# LCS pada daftar teman Facebook

Analisis Kompleksitas Algoritma, IF-49-10, Kelompok 2, Topik 172. Rafi Putra Effendi dan Gading Huga Pranata.

## Menjalankan aplikasi

Gunakan Go 1.22 atau lebih baru dari folder yang memuat `go.mod`. Semua dependensi ada di standard library. Di terminal, jalankan:

```sh
go run . -unduh
```

Buka http://127.0.0.1:8765. Bila port sudah terpakai, jalankan `go run . -unduh -port 8766` dan buka http://127.0.0.1:8766. Hentikan dengan Ctrl+C.

`-unduh` hanya mengambil data jika belum tersedia. Alternatif manual: unduh [facebook_combined.txt.gz](https://snap.stanford.edu/data/facebook_combined.txt.gz), ekstrak `facebook_combined.txt` di sebelah `go.mod`. Selanjutnya `go run .` dapat digunakan tanpa internet.

## Uji langsung

Pilih contoh atau masukkan dua ID. Batas m dan n mengambil ID pertama dari daftar teman unik yang diurutkan. Kosongkan untuk memakai seluruh daftar. Pilih kedua metode atau salah satunya, lalu klik **Hitung LCS**. Diagram menunjukkan anggota tiap bagian, bukan perbandingan luas.

Pada akun 0 dan 1, daftar lengkap berukuran 347 dan 17. Panjang LCS = 16 dan Dice = 2 × 16 / (347 + 17) × 100% = 8,79%. Karena kedua daftar unik dan terurut, panjang LCS sama dengan ukuran irisan. Validasi ini tidak berlaku untuk urutan sembarang.

`lcs.go` berisi iterasi bottom-up dan rekursi top-down dengan memo. Saat dua ID berbeda, `>` membandingkan panjang dua subsolusi. Iterasi mengisi seluruh tabel. Rekursi menghitung submasalah saat dibutuhkan dan menyimpan hasilnya. Untuk dua daftar identik, rekursi mengikuti diagonal. Kedua implementasi tetap menyiapkan tabel penuh, sehingga waktu total dan ruang tabel Θ(mn) untuk m,n positif.

## Benchmark

`ukur.go` menggunakan `time.Now()` dan `time.Since()` di sekitar pemanggilan fungsi LCS. Durasi mencakup pembuatan dan pengisian tabel, tanpa pembacaan, pengurutan, validasi, atau tampilan. Setelah tiga pemanasan per metode, program mengambil median dari 11 ulangan pada uji langsung (µs) atau 25 ulangan pada benchmark. Urutan metode bergantian. Hasil berubah mengikuti komputer dan beban sistem.

Grafik dan tabel membaca `web/benchmark.csv`, dengan satuan dikonversi dari µs ke ms. Poster memakai pengukuran yang sama: Go 1.27.4, Linux amd64, Ryzen 7 5800H, satu CPU logis. Pada akun 107 dan 1684, iterasi lebih cepat di delapan ukuran yang diuji. Tiga pasangan dengan 25 ID dan satu pasangan daftar penuh disertakan di CSV sebagai pembanding.

```sh
go test -v ./...
go run . -benchmark
```

Pengujian `TestFacebook` dilewati bila data belum tersedia. Perintah terakhir mencetak hasil baru tanpa menimpa CSV poster.

## Referensi

- J. McAuley dan J. Leskovec, [Learning to Discover Social Circles in Ego Networks](https://snap.stanford.edu/data/ego-Facebook.html), 2012.
- [MIT 6.006, Lecture 16: Dynamic Programming Subproblems, bagian LCS](https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/28461a74f81101874a13d9679a40584d_MIT6_006S20_lec16.pdf).
- [Go: paket time](https://pkg.go.dev/time#Since).
- [Kelompok 1 IF-49-10](https://github.com/AlthafTM/TubesAKA_Kelompok1_IF-49-10), referensi format pseudocode dan pembanding LCS pada teks.
