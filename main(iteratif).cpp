#include <fstream>
#include <iostream>
#include <vector>
#include <algorithm>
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
		
		while (true) {
			data >> kiri >> kanan;
	
			if (data.fail()) {
				break;
			}
			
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
		    cerr << "ID akun pertama tidak ditemukan" << endl;
		    return false;
		}
		
		if (akunKedua.empty()) {
		    cerr << "ID akun kedua tidak ditemukan" << endl;
		    return false;
		}
		
		return true;
}

int LCS(const vector<int>& A, const vector<int>& B) {
    int m = A.size();
    int n = B.size();

    vector<vector<int>> dp(m + 1, vector<int>(n + 1, 0));

    for (int i = 1; i <= m; i++) {
        for (int j = 1; j <= n; j++) {

            if (A[i - 1] == B[j - 1]) {
                dp[i][j] = dp[i - 1][j - 1] + 1;
            } else {
                dp[i][j] = max(dp[i - 1][j],
                               dp[i][j - 1]);
            }
        }
    }

    return dp[m][n];
}

int main() {
	int jumlahKoneksiAkunPertama, jumlahKoneksiAkunKedua, panjangLCS;
	float persentaseKemiripan;
	vector<int> akunPertama;
	vector<int> akunKedua;
	
	if (inputDataSet(akunPertama, akunKedua)){
		
		jumlahKoneksiAkunPertama = akunPertama.size();
		jumlahKoneksiAkunKedua = akunKedua.size();
		
		sort(akunPertama.begin(), akunPertama.end());
		sort(akunKedua.begin(), akunKedua.end());

		auto mulai = chrono::steady_clock::now();
		panjangLCS = LCS(akunPertama, akunKedua);
		auto selesai = chrono::steady_clock::now();
		chrono::duration<double, micro> durasi = selesai - mulai;
	
		persentaseKemiripan = ((2.0*panjangLCS) / (jumlahKoneksiAkunPertama+jumlahKoneksiAkunKedua)) * 100;
		printf("Persentase Kemiripan Koneksi Akun pertama dengan akun kedua: %.2f%%\n", persentaseKemiripan); 

		cout << "Waktu LCS: " << durasi.count() << " us" << endl;
	} else {
		return 1;
	}
	
	return 0;
}


