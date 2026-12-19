package main

func LCSIteratif(A, B []int) int {
	m, n := len(A), len(B)
	dp := make([][]int, m+1)
	for i := range dp {
		dp[i] = make([]int, n+1)
	}
	for i := 1; i <= m; i++ {
		for j := 1; j <= n; j++ {
			if A[i-1] == B[j-1] {
				dp[i][j] = dp[i-1][j-1] + 1
			} else if dp[i-1][j] > dp[i][j-1] {
				dp[i][j] = dp[i-1][j]
			} else {
				dp[i][j] = dp[i][j-1]
			}
		}
	}
	return dp[m][n]
}

func LCSRekursif(A, B []int) int {
	m, n := len(A), len(B)
	memo := make([][]int, m+1)
	for i := range memo {
		memo[i] = make([]int, n+1)
		for j := range memo[i] {
			memo[i][j] = -1
		}
	}
	return hitungLCS(A, B, m, n, memo)
}

func hitungLCS(A, B []int, i, j int, memo [][]int) int {
	if i == 0 || j == 0 {
		return 0
	}
	if memo[i][j] != -1 {
		return memo[i][j]
	}
	if A[i-1] == B[j-1] {
		memo[i][j] = 1 + hitungLCS(A, B, i-1, j-1, memo)
	} else {
		atas := hitungLCS(A, B, i-1, j, memo)
		kiri := hitungLCS(A, B, i, j-1, memo)
		if atas > kiri {
			memo[i][j] = atas
		} else {
			memo[i][j] = kiri
		}
	}
	return memo[i][j]
}
