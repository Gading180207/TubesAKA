#include <algorithm>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <vector>

using namespace std;

int LCSIteratif(const vector<int>& A, const vector<int>& B);
int LCSRekursif(const vector<int>& A, const vector<int>& B);

using FungsiLCS = int (*)(const vector<int>&, const vector<int>&);

int ukur(FungsiLCS fungsi, const vector<int>& A, const vector<int>& B, double& waktu) {
    auto mulai = chrono::steady_clock::now();
    int panjang = fungsi(A, B);
    auto selesai = chrono::steady_clock::now();
    waktu = chrono::duration<double, micro>(selesai - mulai).count();
    return panjang;
}

double median(vector<double>& waktu) {
    sort(waktu.begin(), waktu.end());
    return waktu[waktu.size() / 2];
}

int main() {
    int mode, m, n;
    if (!(cin >> mode >> m >> n) || mode < 1 || mode > 3 ||
        m < 1 || n < 1 || m > 1500 || n > 1500) {
        return 1;
    }

    vector<int> A(m), B(n);
    for (int i = 0; i < m; i++) {
        if (!(cin >> A[i])) return 1;
    }
    for (int j = 0; j < n; j++) {
        if (!(cin >> B[j])) return 1;
    }

    vector<double> waktuIteratif, waktuRekursif;
    const int pemanasan = 3;
    const int ulangan = 11;
    int panjang = -1;

    for (int k = -pemanasan; k < ulangan; k++) {
        int hasilIteratif = -1, hasilRekursif = -1;
        double it = 0, rek = 0;

        if (mode == 3 && k % 2 != 0) {
            hasilRekursif = ukur(LCSRekursif, A, B, rek);
            hasilIteratif = ukur(LCSIteratif, A, B, it);
        } else {
            if (mode != 2) hasilIteratif = ukur(LCSIteratif, A, B, it);
            if (mode != 1) hasilRekursif = ukur(LCSRekursif, A, B, rek);
        }

        if (mode == 3 && hasilIteratif != hasilRekursif) {
            cerr << "Hasil LCS kedua fungsi berbeda.\n";
            return 2;
        }
        int hasil = mode == 2 ? hasilRekursif : hasilIteratif;
        if (hasil < 0 || hasil > min(m, n) || (panjang != -1 && hasil != panjang)) {
            cerr << "Hasil LCS tidak konsisten.\n";
            return 2;
        }
        panjang = hasil;
        if (k < 0) continue;
        if (mode != 2) waktuIteratif.push_back(it);
        if (mode != 1) waktuRekursif.push_back(rek);
    }

    cout << fixed << setprecision(6) << panjang << ' ' << ulangan;
    if (mode != 2) cout << ' ' << median(waktuIteratif);
    if (mode != 1) cout << ' ' << median(waktuRekursif);
    cout << '\n';
    return 0;
}
