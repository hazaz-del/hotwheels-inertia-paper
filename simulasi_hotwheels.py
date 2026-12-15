
import math
import csv
from pathlib import Path
import matplotlib.pyplot as plt

# =====================================================
# SIMULASI DINAMIKA ROTASI MOBIL HOT WHEELS
# Metode: Euler Semi-Implicit
# Model: 4 roda silinder pejal
# =====================================================

# 1. PARAMETER UTAMA

M_TOTAL = 0.040
R_RODA = 0.0055
JUMLAH_RODA = 4
PANJANG_LINTASAN = 1.0
G = 9.81
DT = 0.00025

SUDUT_LIST = [15, 30, 45]
MASSA_RODA_LIST_G = [0.9, 1.1, 1.3]

FOLDER = Path(__file__).resolve().parent


# 2. PERHITUNGAN PARAMETER FISIKA

def hitung_parameter(theta_deg, massa_roda_g):

    theta = math.radians(theta_deg)
    m_roda = massa_roda_g / 1000

    # Momen inersia total empat roda
    I_total = (
        0.5 * JUMLAH_RODA * m_roda * R_RODA**2
    )

    # Massa badan mobil
    massa_badan = M_TOTAL - JUMLAH_RODA * m_roda

    # Percepatan analitik
    a = (
        G * math.sin(theta)
        / (1 + I_total / (M_TOTAL * R_RODA**2))
    )

    # Kecepatan akhir analitik
    v_analitik = math.sqrt(
        2 * a * PANJANG_LINTASAN
    )

    # Waktu tempuh analitik
    t_analitik = math.sqrt(
        2 * PANJANG_LINTASAN / a
    )

    # Kecepatan dan percepatan sudut
    omega = v_analitik / R_RODA
    alpha = a / R_RODA

    # Koefisien gesek statis minimum
    mu_min = (
        I_total /
        (M_TOTAL * R_RODA**2 + I_total)
    ) * math.tan(theta)

    return {
        "sudut": theta_deg,
        "massa_roda": massa_roda_g,
        "massa_badan": massa_badan,
        "inersia": I_total,
        "percepatan": a,
        "kecepatan": v_analitik,
        "waktu": t_analitik,
        "omega": omega,
        "alpha": alpha,
        "mu_min": mu_min
    }


# 3. SIMULASI EULER SEMI-IMPLICIT

def simulasi(theta_deg, massa_roda_g):

    p = hitung_parameter(theta_deg, massa_roda_g)

    a = p["percepatan"]

    x = 0.0
    v = 0.0
    t = 0.0

    data = []

    data.append({
        "waktu": t,
        "posisi": x,
        "kecepatan": v,
        "kecepatan_sudut": 0.0,
        "energi_kinetik": 0.0,
        "energi_potensial": 0.0,
        "galat_energi": 0.0
    })

    # Perhitungan sampai mobil mencapai 1 meter
    while x < PANJANG_LINTASAN - 1e-12:

        sisa = PANJANG_LINTASAN - x

        dt_step = DT

        x_pred = x + (v + a * dt_step) * dt_step

        # Menyesuaikan langkah terakhir
        # agar posisi akhir tepat 1 meter
        if x_pred > PANJANG_LINTASAN:

            dt_step = (
                -v + math.sqrt(v**2 + 4*a*sisa)
            ) / (2*a)

        # Euler semi-implicit
        v_baru = v + a * dt_step

        x_baru = x + v_baru * dt_step

        t_baru = t + dt_step

        if abs(x_baru - PANJANG_LINTASAN) < 1e-10:
            x_baru = PANJANG_LINTASAN

        # Kecepatan sudut
        omega = v_baru / R_RODA

        # Energi kinetik total
        Ek = (
            0.5 * M_TOTAL * v_baru**2
            + 0.5 * p["inersia"] * omega**2
        )

        # Energi potensial yang hilang
        Ep = (
            M_TOTAL * G * x_baru
            * math.sin(math.radians(theta_deg))
        )

        # Pemeriksaan energi
        E_awal = (
            M_TOTAL * G * PANJANG_LINTASAN
            * math.sin(math.radians(theta_deg))
        )

        galat = (
            (Ek - Ep) / E_awal * 100
        )

        x = x_baru
        v = v_baru
        t = t_baru

        data.append({
            "waktu": t,
            "posisi": x,
            "kecepatan": v,
            "kecepatan_sudut": omega,
            "energi_kinetik": Ek,
            "energi_potensial": Ep,
            "galat_energi": galat
        })

    # Membandingkan hasil numerik dengan analitik
    galat_v = abs(
        (v - p["kecepatan"]) / p["kecepatan"]
    ) * 100

    galat_t = abs(
        (t - p["waktu"]) / p["waktu"]
    ) * 100

    hasil = {
        **p,
        "waktu_numerik": t,
        "kecepatan_numerik": v,
        "galat_kecepatan": galat_v,
        "galat_waktu": galat_t,
        "galat_energi_maks": max(
            abs(d["galat_energi"]) for d in data
        )
    }

    return hasil, data


# 4. MENYIMPAN DATA CSV

def simpan_csv(nama_file, data):

    if not data:
        return

    with open(
        FOLDER / nama_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=data[0].keys()
        )

        writer.writeheader()
        writer.writerows(data)


# 5. MENJALANKAN SEMUA VARIASI

def jalankan_simulasi():

    hasil_semua = []
    data_semua = []

    for sudut in SUDUT_LIST:

        for massa in MASSA_RODA_LIST_G:

            hasil, data = simulasi(sudut, massa)

            hasil_semua.append(hasil)

            for row in data:

                data_semua.append({
                    "sudut": sudut,
                    "massa_roda": massa,
                    **row
                })

    simpan_csv(
        "hasil_ringkasan.csv",
        hasil_semua
    )

    simpan_csv(
        "data_kurva_waktu.csv",
        data_semua
    )

    return hasil_semua


# 6. GRAFIK 1
# Percepatan terhadap massa roda

def grafik_percepatan(hasil):

    plt.figure(figsize=(8, 5))

    for sudut in SUDUT_LIST:

        subset = [
            r for r in hasil
            if r["sudut"] == sudut
        ]

        subset.sort(key=lambda r: r["massa_roda"])

        plt.plot(
            [r["massa_roda"] for r in subset],
            [r["percepatan"] for r in subset],
            marker="o",
            label=f"{sudut} derajat"
        )

    plt.xlabel("Massa roda (gram)")
    plt.ylabel("Percepatan (m/s²)")
    plt.title("Pengaruh Massa Roda terhadap Percepatan")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FOLDER / "grafik_1_percepatan_vs_massa.png"
    )

    plt.show()


# 7. GRAFIK 2
# Kecepatan akhir terhadap sudut

def grafik_kecepatan(hasil):

    plt.figure(figsize=(8, 5))

    for massa in MASSA_RODA_LIST_G:

        subset = [
            r for r in hasil
            if r["massa_roda"] == massa
        ]

        subset.sort(key=lambda r: r["sudut"])

        plt.plot(
            [r["sudut"] for r in subset],
            [r["kecepatan"] for r in subset],
            marker="o",
            label=f"{massa} gram"
        )

    plt.xlabel("Sudut kemiringan (derajat)")
    plt.ylabel("Kecepatan akhir (m/s)")
    plt.title("Pengaruh Sudut terhadap Kecepatan Akhir")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FOLDER / "grafik_2_kecepatan_akhir_vs_sudut.png"
    )

    plt.show()


# 8. GRAFIK 3
# Kecepatan terhadap waktu

def grafik_waktu():

    plt.figure(figsize=(8, 5))

    massa = 1.1

    for sudut in SUDUT_LIST:

        _, data = simulasi(sudut, massa)

        plt.plot(
            [d["waktu"] for d in data],
            [d["kecepatan"] for d in data],
            label=f"{sudut} derajat"
        )

    plt.xlabel("Waktu (s)")
    plt.ylabel("Kecepatan (m/s)")
    plt.title("Kecepatan Mobil terhadap Waktu")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FOLDER / "grafik_3_kecepatan_vs_waktu.png"
    )

    plt.show()


# 9. GRAFIK 4
# Pemeriksaan kekekalan energi

def grafik_energi():

    plt.figure(figsize=(8, 5))

    massa = 1.1

    for sudut in SUDUT_LIST:

        _, data = simulasi(sudut, massa)

        plt.plot(
            [d["waktu"] for d in data[1:]],
            [d["galat_energi"] for d in data[1:]],
            label=f"{sudut} derajat"
        )

    plt.xlabel("Waktu (s)")
    plt.ylabel("Penyimpangan energi (%)")
    plt.title("Pemeriksaan Kekekalan Energi")
    plt.legend()
    plt.grid(True)
    plt.tight_layout()

    plt.savefig(
        FOLDER / "grafik_4_galat_energi.png"
    )

    plt.show()



# =====================================================
# 10. UJI KONVERGENSI
# =====================================================

def uji_konvergensi():

    global DT

    daftar_dt = [0.001, 0.0005, 0.00025]
    dt_awal = DT

    hasil_konvergensi = []

    print("\nHASIL UJI KONVERGENSI")
    print("=" * 90)

    for sudut in SUDUT_LIST:

        for massa in MASSA_RODA_LIST_G:

            for dt in daftar_dt:

                DT = dt

                hasil, data = simulasi(sudut, massa)

                hasil_konvergensi.append({

                    "sudut_derajat": sudut,
                    "massa_roda_gram": massa,
                    "interval_waktu": dt,

                    "kecepatan_numerik":
                        hasil["kecepatan_numerik"],

                    "kecepatan_analitik":
                        hasil["kecepatan"],

                    "galat_kecepatan_persen":
                        hasil["galat_kecepatan"],

                    "waktu_numerik":
                        hasil["waktu_numerik"],

                    "waktu_analitik":
                        hasil["waktu"],

                    "galat_waktu_persen":
                        hasil["galat_waktu"],

                    "galat_energi_maks_persen":
                        hasil["galat_energi_maks"]
                })

                print(
                    f"Sudut {sudut}° | "
                    f"Massa {massa} g | "
                    f"DT {dt} s | "
                    f"Galat v "
                    f"{hasil['galat_kecepatan']:.6f}%"
                )

    DT = dt_awal

    simpan_csv(
        "hasil_uji_konvergensi.csv",
        hasil_konvergensi
    )

    print("\nUJI KONVERGENSI SELESAI!")

    return hasil_konvergensi


# =====================================================
# 11. PROGRAM UTAMA
# =====================================================

if __name__ == "__main__":

    hasil = jalankan_simulasi()

    print("\nHASIL SIMULASI HOT WHEELS")
    print("=" * 100)

    for r in hasil:

        print(
            f"Sudut: {r['sudut']}° | "
            f"Massa roda: {r['massa_roda']} g | "
            f"I: {r['inersia']:.4e} kg m2 | "
            f"a: {r['percepatan']:.5f} m/s2 | "
            f"v: {r['kecepatan_numerik']:.5f} m/s | "
            f"t: {r['waktu_numerik']:.5f} s | "
            f"Galat v: {r['galat_kecepatan']:.5f}%"
        )

    # Menjalankan uji konvergensi
    uji_konvergensi()

    # Membuat grafik
    grafik_percepatan(hasil)
    grafik_kecepatan(hasil)
    grafik_waktu()
    grafik_energi()

    print("\nSIMULASI SELESAI!")
    print("Semua grafik dan file CSV tersimpan.")
