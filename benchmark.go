package main

import (
	"fmt"
	"io"
)

func benchmark(w io.Writer, d map[int][]int) error {
	if _, err := fmt.Fprintln(w, "akun_a,akun_b,m,n,lcs,iteratif_us,rekursif_us"); err != nil {
		return err
	}
	kasus := [][4]int{}
	for _, k := range []int{50, 100, 200, 300, 400, 500, 600, 700} {
		kasus = append(kasus, [4]int{107, 1684, k, k})
	}
	kasus = append(kasus, [4]int{2123, 2275, 25, 25}, [4]int{1962, 2615, 25, 25}, [4]int{107, 686, 25, 25}, [4]int{0, 1, len(d[0]), len(d[1])})
	for _, uji := range kasus {
		i, j, m, n := uji[0], uji[1], uji[2], uji[3]
		if m < 1 || n < 1 || m > len(d[i]) || n > len(d[j]) {
			return fmt.Errorf("data tidak cukup untuk %v", uji)
		}
		h, err := ukur(d[i][:m], d[j][:n], "keduanya", 25)
		if err != nil {
			return err
		}
		_, err = fmt.Fprintf(w, "%d,%d,%d,%d,%d,%.3f,%.3f\n", i, j, m, n, h.Panjang, h.Waktu["iteratif"], h.Waktu["rekursif"])
		if err != nil {
			return err
		}
	}
	return nil
}
