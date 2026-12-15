
import csv
import matplotlib.pyplot as plt
from collections import defaultdict

# Membaca data hasil uji konvergensi
nama_file = "hasil_uji_konvergensi.csv"

data = defaultdict(list)

with open(nama_file, "r", newline="", encoding="utf-8-sig") as file:
    reader = csv.DictReader(file)

    for row in reader:
        dt = float(row["interval_waktu"])

        galat_v = float(
            row["galat_kecepatan_persen"]
        )

        data[dt].append(galat_v)

# Menghitung rata-rata dan maksimum galat
dt_list = sorted(data.keys())

rata_rata = []
maksimum = []

for dt in dt_list:
    rata_rata.append(
        sum(data[dt]) / len(data[dt])
    )

    maksimum.append(max(data[dt]))

# Menyimpan tabel ringkasan
with open(
    "ringkasan_konvergensi.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Interval waktu (s)",
        "Rata-rata galat (%)",
        "Galat maksimum (%)"
    ])

    for i in range(len(dt_list)):
        writer.writerow([
            dt_list[i],
            rata_rata[i],
            maksimum[i]
        ])

# Membuat grafik
plt.figure(figsize=(9, 6))

plt.plot(
    dt_list,
    rata_rata,
    marker="o",
    linewidth=2,
    label="Rata-rata galat"
)

plt.plot(
    dt_list,
    maksimum,
    marker="s",
    linestyle="--",
    linewidth=2,
    label="Galat maksimum"
)

plt.xlabel("Interval Waktu (s)")
plt.ylabel("Galat Kecepatan (%)")

plt.title(
    "Grafik Konvergensi Simulasi Numerik"
)

plt.grid(True, alpha=0.4)
plt.legend()
plt.tight_layout()

plt.savefig(
    "grafik_5_konvergensi.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Grafik konvergensi berhasil dibuat!")
print("Data tersimpan dalam ringkasan_konvergensi.csv")
