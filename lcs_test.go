package main

import "testing"

func TestLCS(t *testing.T) {
	for _, tc := range []struct {
		a, b []int
		lcs  int
	}{
		{nil, []int{3}, 0},
		{[]int{3, 5}, []int{5, 3}, 1},
		{[]int{1, 2, 3}, []int{1, 3, 4}, 2},
		{[]int{1, 2, 3}, []int{1, 2, 3}, 3},
		{[]int{1, 2, 3}, []int{4, 5, 6}, 0},
		{[]int{2, 2}, []int{2}, 1},
	} {
		l := LCSIteratif(tc.a, tc.b)
		r := LCSRekursif(tc.a, tc.b)
		if l != tc.lcs || r != l {
			t.Fatalf("%v vs %v: iteratif %d, rekursif %d, ingin %d", tc.a, tc.b, l, r, tc.lcs)
		}
	}
}
