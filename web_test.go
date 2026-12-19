package main

import (
	"encoding/json"
	"net/http/httptest"
	"os"
	"strings"
	"testing"
)

func TestData(t *testing.T) {
	d, err := bacaData(strings.NewReader("1 0\n0 1\n0 2\n1 2\n"))
	if err != nil || len(d[0]) != 2 || d[0][0] != 1 || d[2][1] != 1 {
		t.Fatal(d, err)
	}
	for _, s := range []string{"", "0 1\n2", "0 xxx", "0 1 2", "-2 3"} {
		if _, err := bacaData(strings.NewReader(s)); err == nil {
			t.Errorf("data tidak sah diterima: %q", s)
		}
	}
}

func TestWeb(t *testing.T) {
	d := map[int][]int{0: {1, 2, 3}, 1: {1, 3, 4}}
	h := server(d)
	for _, tc := range []struct {
		body    string
		code, l int
		key     string
	}{
		{`{"id_a":0,"id_b":1,"mode":"keduanya"}`, 200, 2, "rekursif"},
		{`{"id_a":0,"id_b":1,"mode":"iteratif","m":1,"n":2}`, 200, 1, "iteratif"},
		{`{"id_a":0,"id_b":1,"mode":"rekursif"}`, 200, 2, "rekursif"},
		{`{"id_a":0,"id_b":1,"mode":"rekursif","m":0}`, 400, 0, ""},
		{`{"id_a":0,"id_b":1,"mode":"rekursif","n":4}`, 400, 0, ""},
		{`{"id_a":0,"id_b":3,"mode":"iteratif"}`, 400, 0, ""},
		{`{"id_b":1,"mode":"iteratif"}`, 400, 0, ""},
		{`{"id_a":0,"id_b":1,"mode":"lain"}`, 400, 0, ""},
		{`{}`, 400, 0, ""},
	} {
		w := httptest.NewRecorder()
		h.ServeHTTP(w, httptest.NewRequest("POST", "/api/bandingkan", strings.NewReader(tc.body)))
		if w.Code != tc.code {
			t.Fatal(tc.body, w.Code, w.Body.String())
		}
		if tc.code == 200 {
			var got Hasil
			if err := json.Unmarshal(w.Body.Bytes(), &got); err != nil || got.Panjang != tc.l || got.Waktu[tc.key] < 0 || got.Ulangan != 11 {
				t.Fatal(w.Body.String(), err)
			}
			_, ada := got.Waktu[tc.key]
			jumlah := 1
			if strings.Contains(tc.body, "keduanya") {
				jumlah = 2
			}
			if !ada || len(got.Waktu) != jumlah {
				t.Fatal(got)
			}
		}
	}
}

func TestFacebook(t *testing.T) {
	f, err := os.Open("facebook_combined.txt")
	if os.IsNotExist(err) {
		t.Skip("Dataset belum diunduh")
	}
	if err != nil {
		t.Fatal(err)
	}
	defer f.Close()
	d, err := bacaData(f)
	if err != nil {
		t.Fatal(err)
	}
	for _, tc := range []struct{ i, j, m, n, l int }{{0, 1, 347, 17, 16}, {107, 1684, 400, 400, 4}, {2123, 2275, 25, 25, 25}, {1962, 2615, 25, 25, 20}, {107, 686, 25, 25, 0}} {
		a, b := d[tc.i][:tc.m], d[tc.j][:tc.n]
		x := LCSIteratif(a, b)
		y := LCSRekursif(a, b)
		if x != y || x != tc.l {
			t.Fatal(tc, x, y)
		}
	}
}
