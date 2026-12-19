package main

import (
	"bufio"
	"compress/gzip"
	"crypto/sha256"
	"fmt"
	"io"
	"net/http"
	"os"
	"slices"
	"strconv"
	"strings"
	"time"
)

const namaData = "facebook_combined.txt"
const sumber = "https://snap.stanford.edu/data/facebook_combined.txt.gz"
const sidikData = "f41c026ed8af3cc3359f1ca5573d0605fb09ae0eefa34544b820fd8c6e2ef296"

func unduh() error {
	klien := http.Client{Timeout: 45 * time.Second}
	res, err := klien.Get(sumber)
	if err != nil {
		return err
	}
	defer res.Body.Close()
	if res.StatusCode != 200 {
		return fmt.Errorf("SNAP: %s", res.Status)
	}
	z, err := gzip.NewReader(res.Body)
	if err != nil {
		return err
	}
	defer z.Close()
	data, err := io.ReadAll(io.LimitReader(z, 2<<20))
	if err != nil {
		return err
	}
	if fmt.Sprintf("%x", sha256.Sum256(data)) != sidikData {
		return fmt.Errorf("isi unduhan berbeda dari dataset benchmark")
	}
	f, err := os.OpenFile(namaData, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0644)
	if err != nil {
		return err
	}
	_, err = f.Write(data)
	closeErr := f.Close()
	if err != nil {
		os.Remove(namaData)
		return err
	}
	return closeErr
}

func bacaData(r io.Reader) (map[int][]int, error) {
	teman := make(map[int][]int)
	scan := bufio.NewScanner(r)
	baris := 0
	for scan.Scan() {
		baris++
		kolom := strings.Fields(scan.Text())
		if len(kolom) == 0 {
			continue
		}
		if len(kolom) != 2 {
			return nil, fmt.Errorf("baris %d harus memuat dua ID", baris)
		}
		a, errA := strconv.Atoi(kolom[0])
		b, errB := strconv.Atoi(kolom[1])
		if errA != nil || errB != nil || a < 0 || b < 0 || a == b {
			return nil, fmt.Errorf("pasangan ID tidak valid di baris %d", baris)
		}
		teman[a] = append(teman[a], b)
		teman[b] = append(teman[b], a)
	}
	if err := scan.Err(); err != nil {
		return nil, err
	}
	if len(teman) == 0 {
		return nil, fmt.Errorf("dataset kosong")
	}
	for id, daftar := range teman {
		slices.Sort(daftar)
		teman[id] = slices.Compact(daftar)
	}
	return teman, nil
}
