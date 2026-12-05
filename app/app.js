'use strict';

const byId = (id) => document.getElementById(id);
const form = byId('form-lcs');
const fields = [byId('id-a'), byId('id-b'), byId('ukuran-a'), byId('ukuran-b')];
const controls = form.querySelectorAll('input, select, button');
const status = byId('status-lcs');
const error = byId('pesan-error');
const result = byId('isi-hasil');
const runButton = byId('jalankan');
const percent = new Intl.NumberFormat('id-ID', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const time = new Intl.NumberFormat('id-ID', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
let busy = false;

function resetResult(message) {
    fields.forEach((field) => field.removeAttribute('aria-invalid'));
    error.hidden = true;
    error.textContent = '';
    result.hidden = true;
    status.textContent = message;
}

function showError(message, field) {
    status.textContent = 'Belum ada hasil untuk pengaturan ini.';
    error.hidden = false;
    error.textContent = message;
    if (field) {
        field.setAttribute('aria-invalid', 'true');
        field.focus();
    }
}

function setBusy(value) {
    busy = value;
    controls.forEach((control) => { control.disabled = value; });
    form.setAttribute('aria-busy', String(value));
    runButton.textContent = value ? 'Mengukur LCS…' : 'Hitung LCS';
}

function loadExample(a, b, m, n, message) {
    fields[0].value = a;
    fields[1].value = b;
    fields[2].value = m;
    fields[3].value = n;
    byId('mode').value = 'keduanya';
    resetResult(message);
}

byId('contoh-awal').addEventListener('click', () => {
    loadExample(0, 1, '', '', 'Akun 0 dan 1 siap diuji dengan daftar lengkap.');
});
byId('contoh-besar').addEventListener('click', () => {
    loadExample(107, 1684, 400, 400, 'Akun 107 dan 1684 siap diuji dengan 400 teman per daftar.');
});
form.addEventListener('input', () => {
    resetResult('Pengaturan diubah. Tekan Hitung LCS untuk hasil baru.');
});

function readInputs() {
    const values = {};
    const labels = ['ID akun A', 'ID akun B', 'Ukuran daftar A', 'Ukuran daftar B'];
    for (let i = 0; i < fields.length; i++) {
        const field = fields[i];
        const text = field.value.trim();
        const isSize = i >= 2;
        if (isSize && text === '') {
            values[field.name] = null;
            continue;
        }
        const value = Number(text);
        if (!/^[0-9]+$/.test(text) || value < (isSize ? 1 : 0) || value > (isSize ? 1500 : 2147483647)) {
            const rule = isSize ? 'harus bilangan bulat antara 1 dan 1500, atau dikosongkan.' :
                'harus bilangan bulat nonnegatif yang valid.';
            showError(`${labels[i]} ${rule}`, field);
            return null;
        }
        values[field.name] = value;
    }
    values.mode = byId('mode').value;
    return values;
}

function renderResult(data) {
    byId('panjang-lcs').textContent = data.panjang_lcs;
    byId('skor-persen').textContent = `${percent.format(data.skor_persen)}%`;
    byId('ukuran-hasil').textContent = `Akun ${data.id_a}: ${data.m} dari ${data.jumlah_a} teman. Akun ${data.id_b}: ${data.n} dari ${data.jumlah_b} teman.`;
    byId('metode-hasil').textContent = `Median ${data.ulangan} pengukuran setelah pemanasan. Waktu mencakup tabel DP atau memo, tanpa pembacaan file atau sorting.`;

    const entries = Object.entries(data.waktu_us);
    const scale = Math.max(...entries.map(([, value]) => value));
    const description = [];
    for (const [key, label] of [['iteratif', 'Iteratif'], ['rekursif', 'Rekursif']]) {
        const value = data.waktu_us[key];
        const measured = Number.isFinite(value);
        byId(`waktu-${key}`).textContent = measured ? time.format(value) : 'Tidak diukur';
        byId(`baris-${key}`).hidden = !measured;
        if (measured) {
            byId(`bar-${key}`).setAttribute('width', String(100 * value / scale));
            description.push(`${label} ${time.format(value)} mikrodetik`);
        }
    }
    byId('batas-grafik').textContent = `${time.format(scale)} µs`;
    byId('grafik-langsung').setAttribute('aria-label', description.join('. '));
    status.textContent = `Hasil untuk akun ${data.id_a} dan ${data.id_b}.`;
    result.hidden = false;
}

form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (busy) return;
    resetResult('Belum ada hasil untuk pengaturan ini.');
    const values = readInputs();
    if (!values) return;
    status.textContent = 'Menjalankan fungsi C++ dan mengukur waktu LCS…';
    setBusy(true);
    let failure = '';
    try {
        const response = await fetch('/api/bandingkan', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(values),
        });
        const data = await response.json();
        if (response.ok) renderResult(data);
        else failure = data.error || 'Perbandingan gagal. Coba lagi.';
    } catch {
        failure = 'Demo lokal tidak merespons. Pastikan server masih berjalan, lalu coba lagi.';
    } finally {
        setBusy(false);
        if (failure) showError(failure);
        if (document.activeElement === document.body) runButton.focus();
    }
});

const chart = byId('grafik-benchmark');
const note = byId('status-benchmark');
function finishChart() {
    if (chart.naturalWidth > 0) {
        note.textContent = 'Sumbu X: jumlah teman per daftar. Sumbu Y: median waktu dalam mikrodetik.';
    } else {
        chart.hidden = true;
        note.textContent = 'Grafik tidak dapat dimuat. Periksa berkas grafik di folder benchmark.';
    }
}
chart.addEventListener('load', finishChart);
chart.addEventListener('error', finishChart);
if (chart.complete) finishChart();
