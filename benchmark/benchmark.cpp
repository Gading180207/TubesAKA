#include <algorithm>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <iterator>
#include <string>
#include <utility>
#include <vector>

using namespace std;

int LCSIteratif(const vector<int>& A, const vector<int>& B);
int LCSRekursif(const vector<int>& A, const vector<int>& B);

using FungsiLCS = int (*)(const vector<int>&, const vector<int>&);

pair<int, double> ukur(FungsiLCS fungsi, const vector<int>& A, const vector<int>& B) {
    auto mulai = chrono::steady_clock::now();
    int panjang = fungsi(A, B);
    auto selesai = chrono::steady_clock::now();
    chrono::duration<double, micro> durasi = selesai - mulai;
    return {panjang, durasi.count()};
}

int main(int argc, char *argv[]) {
    if (argc != 2) {
        cerr << "Pemakaian: benchmark <path dataset>\n";
        return 1;
    }
    ifstream data(argv[1]);
    if (!data) {
        cerr << "Dataset tidak bisa dibuka.\n";
        return 1;
    }

    vector<pair<int, int>> edges;
    int kiri, kanan;
    while (data >> kiri) {
        if (!(data >> kanan)) {
            cerr << "Pasangan ID tidak lengkap atau tidak valid.\n";
            return 1;
        }
        edges.push_back({kiri, kanan});
    }
    if (data.bad() || !data.eof()) {
        cerr << "Dataset gagal dibaca.\n";
        return 1;
    }

    struct Kasus { const char *nama; int idA, idB, batas; };
    const Kasus kasus[] = {
        {"prefix", 107, 1684, 10}, {"prefix", 107, 1684, 25},
        {"prefix", 107, 1684, 50}, {"prefix", 107, 1684, 100},
        {"prefix", 107, 1684, 200}, {"prefix", 107, 1684, 400},
        {"cek_awal", 0, 1, 0}
    };
    const int pemanasan = 5, ulangan = 25;
    cout << "kasus,id_a,id_b,m,n,ulangan,urutan,panjang_lcs,iteratif_us,rekursif_us\n";
    cout << fixed << setprecision(6);

    for (const Kasus& k : kasus) {
        vector<int> A, B, irisan;
        for (const auto& edge : edges) {
            if (edge.first == k.idA) A.push_back(edge.second);
            else if (edge.second == k.idA) A.push_back(edge.first);
            if (edge.first == k.idB) B.push_back(edge.second);
            else if (edge.second == k.idB) B.push_back(edge.first);
        }
        sort(A.begin(), A.end());
        sort(B.begin(), B.end());
        A.erase(unique(A.begin(), A.end()), A.end());
        B.erase(unique(B.begin(), B.end()), B.end());
        if (A.empty() || B.empty() || (k.batas > 0 &&
            (A.size() < static_cast<size_t>(k.batas) || B.size() < static_cast<size_t>(k.batas)))) {
            cerr << "Koneksi tidak cukup untuk kasus " << k.nama << ": " << k.batas << '\n';
            return 1;
        }
        if (k.batas > 0) {
            A.resize(k.batas);
            B.resize(k.batas);
        }
        set_intersection(A.begin(), A.end(), B.begin(), B.end(), back_inserter(irisan));
        int acuan = static_cast<int>(irisan.size());

        for (int i = -pemanasan; i < ulangan; i++) {
            pair<int, double> it, rek;
            bool iteratifDulu = i % 2 == 0;
            if (iteratifDulu) {
                it = ukur(LCSIteratif, A, B);
                rek = ukur(LCSRekursif, A, B);
            } else {
                rek = ukur(LCSRekursif, A, B);
                it = ukur(LCSIteratif, A, B);
            }
            if (it.first != acuan || rek.first != acuan) {
                cerr << "Hasil LCS salah untuk " << k.nama << ' ' << A.size() << 'x' << B.size() << '\n';
                return 1;
            }
            if (i >= 0) {
                cout << k.nama << ',' << k.idA << ',' << k.idB << ',' << A.size() << ',' << B.size()
                     << ',' << i + 1 << ',' << (iteratifDulu ? "iteratif_dulu" : "rekursif_dulu")
                     << ',' << acuan << ',' << it.second << ',' << rek.second << '\n';
            }
        }
    }
    return 0;
}
