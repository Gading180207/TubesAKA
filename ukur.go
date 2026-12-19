package main

import (
	"fmt"
	"slices"
	"time"
)

type Hasil struct {
	A       int                `json:"id_a"`
	B       int                `json:"id_b"`
	TotalA  int                `json:"jumlah_a"`
	TotalB  int                `json:"jumlah_b"`
	M       int                `json:"m"`
	N       int                `json:"n"`
	Panjang int                `json:"panjang_lcs"`
	Skor    float64            `json:"skor_persen"`
	Ulangan int                `json:"ulangan"`
	Waktu   map[string]float64 `json:"waktu_us"`
}

func ukur(a, b []int, mode string, ulangan int) (Hasil, error) {
	h := Hasil{M: len(a), N: len(b), Ulangan: ulangan, Waktu: map[string]float64{}}
	urutan := []string{"iteratif", "rekursif"}
	if mode == "iteratif" || mode == "rekursif" {
		urutan = []string{mode}
	} else if mode != "keduanya" {
		return h, fmt.Errorf("pilih metode LCS")
	}
	sampel := map[string][]int64{}
	acuan := 0
	for i, j := 0, 0; i < len(a) && j < len(b); {
		if a[i] == b[j] {
			acuan++
			i++
			j++
		} else if a[i] < b[j] {
			i++
		} else {
			j++
		}
	}
	for k := -3; k < ulangan; k++ {
		slices.Reverse(urutan)
		for _, nama := range urutan {
			fungsi := LCSIteratif
			if nama == "rekursif" {
				fungsi = LCSRekursif
			}
			mulai := time.Now()
			lcs := fungsi(a, b)
			ns := time.Since(mulai).Nanoseconds()
			if lcs != acuan {
				return h, fmt.Errorf("hasil LCS tidak sesuai irisan ID terurut")
			}
			if k >= 0 {
				sampel[nama] = append(sampel[nama], ns)
			}
			h.Panjang = lcs
		}
	}
	for nama, ns := range sampel {
		slices.Sort(ns)
		h.Waktu[nama] = float64(ns[len(ns)/2]) / 1000
	}
	h.Skor = 200 * float64(h.Panjang) / float64(h.M+h.N)
	return h, nil
}
