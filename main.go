package main

import (
	"embed"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"log"
	"net/http"
	"os"
	"sync"
	"time"
)

//go:embed web
var web embed.FS

type masukan struct {
	A    *int   `json:"id_a"`
	B    *int   `json:"id_b"`
	M    *int   `json:"m"`
	N    *int   `json:"n"`
	Mode string `json:"mode"`
}

func ambil(d map[int][]int, id, batas *int, nama string) ([]int, error) {
	if id == nil || len(d[*id]) == 0 {
		return nil, fmt.Errorf("ID akun %s tidak ditemukan. Cek kembali angkanya.", nama)
	}
	v := d[*id]
	n := len(v)
	if batas != nil {
		n = *batas
	}
	maks := min(len(v), 1500)
	if n < 1 || n > maks {
		return nil, fmt.Errorf("Ukuran daftar %s harus antara 1 dan %d.", nama, maks)
	}
	return v[:n], nil
}
func server(d map[int][]int) http.Handler {
	mux := http.NewServeMux()
	berkas, err := fs.Sub(web, "web")
	if err != nil {
		panic(err)
	}
	mux.Handle("GET /", http.FileServer(http.FS(berkas)))
	var giliran sync.Mutex
	mux.HandleFunc("POST /api/bandingkan", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		enc := json.NewEncoder(w)
		gagal := func(code int, msg string) { w.WriteHeader(code); enc.Encode(map[string]string{"error": msg}) }
		dec := json.NewDecoder(http.MaxBytesReader(w, r.Body, 2048))
		dec.DisallowUnknownFields()
		var q masukan
		if dec.Decode(&q) != nil || dec.Decode(new(any)) != io.EOF {
			gagal(400, "Masukan tidak valid. Periksa ID dan ukuran.")
			return
		}
		a, err := ambil(d, q.A, q.M, "A")
		if err != nil {
			gagal(400, err.Error())
			return
		}
		b, err := ambil(d, q.B, q.N, "B")
		if err != nil {
			gagal(400, err.Error())
			return
		}
		if q.Mode != "iteratif" && q.Mode != "rekursif" && q.Mode != "keduanya" {
			gagal(400, "Metode tidak valid.")
			return
		}
		// Hindari dua pengukuran yang berjalan serentak pada server yang sama.
		giliran.Lock()
		defer giliran.Unlock()
		if r.Context().Err() != nil {
			return
		}
		h, err := ukur(a, b, q.Mode, 11)
		if err != nil {
			gagal(500, err.Error())
			return
		}
		h.A, h.B = *q.A, *q.B
		h.TotalA, h.TotalB = len(d[h.A]), len(d[h.B])
		enc.Encode(h)
	})
	return mux
}

func main() {
	port := flag.Int("port", 8765, "port HTTP lokal")
	ambilData := flag.Bool("unduh", false, "unduh data Stanford SNAP bila belum tersedia")
	uji := flag.Bool("benchmark", false, "cetak CSV benchmark ke stdout")
	flag.Parse()
	if _, err := os.Stat(namaData); os.IsNotExist(err) && *ambilData {
		if err := unduh(); err != nil {
			log.Fatal(err)
		}
	}
	f, err := os.Open(namaData)
	if err != nil {
		log.Fatalf("%v. Jalankan go run . -unduh atau ekstrak %s ke folder ini.", err, sumber)
	}
	d, err := bacaData(f)
	f.Close()
	if err != nil {
		log.Fatal(err)
	}
	if *uji {
		if err := benchmark(os.Stdout, d); err != nil {
			log.Fatal(err)
		}
		return
	}
	alamat := fmt.Sprintf("127.0.0.1:%d", *port)
	srv := http.Server{Addr: alamat, Handler: server(d), ReadHeaderTimeout: 5 * time.Second, ReadTimeout: 10 * time.Second, WriteTimeout: 30 * time.Second}
	fmt.Println("Buka http://" + alamat)
	log.Fatal(srv.ListenAndServe())
}
