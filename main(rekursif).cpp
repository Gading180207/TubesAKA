
#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cstdio>
#include <chrono>
using namespace std;

bool inputDataSet(vector<int> &akunPertama, vector<int> &akunKedua) {
    int kiri, kanan;
    int idAkunPertama, idAkunKedua;

    cout << "Masukkan ID akun pertama: ";
    cin >> idAkunPertama;

    if (cin.fail()) {
        cerr << "ID akun pertama harus berupa angka." << endl;
        return false;
    }

    cout << "Masukkan ID akun kedua: ";
    cin >> idAkunKedua;

    if (cin.fail()) {
        cerr << "ID akun kedua harus berupa angka." << endl;
        return false;
    }

    ifstream data("facebook_combined.txt");

    if (!data) {
        cerr << "File tidak bisa dibuka." << endl;
        return false;
    }

    while (data >> kiri >> kanan) {

        if (kiri == idAkunPertama) {
            akunPertama.push_back(kanan);
        } else if (kanan == idAkunPertama) {
            akunPertama.push_back(kiri);
        }

        if (kiri == idAkunKedua) {
            akunKedua.push_back(kanan);
        } else if (kanan == idAkunKedua) {
            akunKedua.push_back(kiri);
        }
    }

    if (akunPertama.empty()) {
        cerr << "ID akun pertama tidak ditemukan." << endl;
        return false;
    }

    if (akunKedua.empty()) {
        cerr << "ID akun kedua tidak ditemukan." << endl;
        return false;
    }

    return true;
}

int hitungLCSRekursif(
    const vector<int>& A,
    const vector<int>& B,
    int i,
    int j,
    vector<vector<int>>& memo
) {
    if (i == 0 || j == 0) {
        return 0;
    }

    if (memo[i][j] != -1) {
        return memo[i][j];
    }

    if (A[i - 1] == B[j - 1]) {
        memo[i][j] = 1 + hitungLCSRekursif(A, B, i - 1, j - 1, memo);
    } else {
        int pilihan1 = hitungLCSRekursif(A, B, i - 1, j, memo);
        int pilihan2 = hitungLCSRekursif(A, B, i, j - 1, memo);

        memo[i][j] = max(pilihan1, pilihan2);
    }

    return memo[i][j];
}

int LCS(const vector<int>& A, const vector<int>& B) {
    int m = A.size();
    int n = B.size();

    vector<vector<int>> memo(m + 1, vector<int>(n + 1, -1));

    return hitungLCSRekursif(A, B, m, n, memo);
}

int main() {
    int jumlahKoneksiAkunPertama;
    int jumlahKoneksiAkunKedua;
    int panjangLCS;
    float persentaseKemiripan;
    vector<int> akunPertama;
    vector<int> akunKedua;

    if (inputDataSet(akunPertama, akunKedua)) {

        jumlahKoneksiAkunPertama = akunPertama.size();
        jumlahKoneksiAkunKedua = akunKedua.size();

        sort(akunPertama.begin(), akunPertama.end());
        sort(akunKedua.begin(), akunKedua.end());

        auto mulai = chrono::steady_clock::now();
        panjangLCS = LCS(akunPertama, akunKedua);
        auto selesai = chrono::steady_clock::now();
        
        chrono::duration<double, micro> durasi = selesai - mulai;
        
        persentaseKemiripan = ((2.0 * panjangLCS) /(jumlahKoneksiAkunPertama + jumlahKoneksiAkunKedua)) * 100;

        printf("Persentase Kemiripan Koneksi Akun pertama dengan akun kedua: %.2f%%\n", persentaseKemiripan);
		cout << "Waktu LCS: " << durasi.count() << " us" << endl;
    } else {
        return 1;
    }

    return 0;
}
