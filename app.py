# Import dulu library Flask
# Flask ini buat bikin web server kecil-kecilan (jadi kita bisa buka di browser)
from flask import Flask, render_template, request, redirect, url_for

# Import numpy buat operasi matematika yang ada hubungannya sama matriks
import numpy as np

# Import beberapa fungsi yang sudah kita buat di file lain
# Ini fungsi bantu buat parsing matriks dari teks, hitung determinan, cari minor, cari kofaktor
from matrix_utils import parse_matrix, sarrus_determinant_2x2, sarrus_determinant_3x3, get_minor, get_cofactor

# Buat objek aplikasi Flask
app = Flask(__name__)  # Ini kayak manggil 'mesin' web-nya

# ------------------------------------------
# BAGIAN ROUTING (atur jalan web-nya)
# ------------------------------------------

# Ini halaman utama (kalau orang buka "/")
@app.route("/")
def home():
    # Baca file templates/home.html dan tampilkan isinya
    return render_template("home.html")

# Ini halaman inputan matriks berdasarkan operasi apa yang dipilih
@app.route("/input/<operation>", methods=["GET", "POST"])
def matrix_input(operation):
    # Ubah nama operasi jadi huruf kecil semua
    operation = operation.lower()

    # Ini buat nyambungin 'kata' di URL ke nama yang lebih enak dibaca di halaman
    operations_map = {
        "addition": "Penjumlahan",
        "subtraction": "Pengurangan",
        "multiplication": "Perkalian",
        "determinant": "Determinan 2x2 & 3x3 (Sarrus)",
        "elementary": "Transformasi Elementer",
        "minor_cofactor": "Minor dan Kofaktor"
    }

    # Kalau orang ngetik URL yang aneh-aneh (gak ada di list), balikin ke home
    if operation not in operations_map:
        return redirect(url_for('home'))

    # Cek apakah operasi ini butuh 2 buah matriks
    needs_two = operation in ["addition", "subtraction", "multiplication"]

    # Siapin dulu semua variabel kosong buat isi data
    error = None
    result = None
    is_scalar = False  # Ini buat nandain apakah hasilnya angka biasa doang
    matrix1_txt = ""
    matrix2_txt = ""
    row_minor = ''
    col_minor = ''

    # Kalau user ngisi form dan klik submit
    if request.method == "POST":
        # Ambil isian matriks pertama
        matrix1_txt = request.form.get("matrix1","")
        matrix1 = parse_matrix(matrix1_txt)

        matrix2 = None
        if needs_two:
            # Kalau butuh 2 matriks, ambil juga inputan kedua
            matrix2_txt = request.form.get("matrix2", "")
            matrix2 = parse_matrix(matrix2_txt)

        # Kalau operasi minor-kofaktor, ambil juga inputan baris dan kolom yang mau dicari
        if operation == "minor_cofactor":
            try:
                row_minor = int(request.form.get("row_minor",""))
                col_minor = int(request.form.get("col_minor",""))
            except Exception:
                error = "Baris dan kolom elemennya harus bilangan bulat positif."

        # Validasi input: cek apakah matriks berhasil diparse atau enggak
        if matrix1 is None or (needs_two and matrix2 is None):
            error = "Format matriks salah. Pisahkan angka dengan spasi dan baris dengan enter."
        else:
            try:
                if needs_two:
                    # Kalau operasinya butuh 2 matriks
                    if operation == "multiplication":
                        # PERKALIAN MATRKS
                        # Syarat: kolom matriks1 harus sama dengan baris matriks2
                        if matrix1.shape[1] != matrix2.shape[0]:
                            error = "Untuk perkalian, jumlah kolom matriks pertama harus sama dengan jumlah baris matriks kedua."
                            res = None
                        else:
                            # Kalau bener, kalikan pakai np.matmul
                            # np.matmul → fungsi dari numpy buat mengalikan dua matriks.
                            res = np.matmul(matrix1, matrix2)
                    else:
                        # PENJUMLAHAN atau PENGURANGAN
                        # Syarat: ukuran (dimensi) dua-duanya harus sama persis
                        if matrix1.shape != matrix2.shape:
                            error = "Untuk operasi ini, ukuran kedua matriks harus sama."
                            res = None
                        else:
                            if operation == "addition":
                                res = matrix1 + matrix2
                            elif operation == "subtraction":
                                res = matrix1 - matrix2
                            else:
                                error = "Operasi tidak dikenali."
                                res = None
                else:
                    # Kalau operasi cuma butuh 1 matriks
                    if operation == "determinant":
                        # DETERMINAN
                        if matrix1.shape[0] != matrix1.shape[1]:
                            error = "Determinan hanya bisa dihitung untuk matriks kotak (persegi)."
                        elif matrix1.shape not in [(2,2),(3,3)]:
                            error = "Metode Sarrus cuma bisa untuk matriks 2x2 atau 3x3."
                        else:
                            # Hitung determinannya
                            if matrix1.shape == (2,2):
                                val = sarrus_determinant_2x2(matrix1)
                            else:
                                val = sarrus_determinant_3x3(matrix1)
                            val = round(val,6)  # Bulatin hasilnya 6 angka di belakang koma
                            is_scalar = True
                            res = val
                    elif operation == "elementary":
                        # TRANSFORMASI ELEMENTER
                        if matrix1.shape[0] < 1:
                            error = "Matriks minimal harus punya 1 baris."
                            res = None
                        else:
                            n_rows = matrix1.shape[0]
                            etype = request.form.get("etype","")  # Jenis transformasi
                            res = np.copy(matrix1)  # Salin dulu matriks biar aslinya gak berubah
                            try:
                                if etype == "swap":
                                    # TUKAR BARIS
                                    r1 = int(request.form.get("swap_r1","")) - 1
                                    r2 = int(request.form.get("swap_r2","")) - 1
                                    if not (0 <= r1 < n_rows and 0 <= r2 < n_rows):
                                        error = "Baris yang dipilih salah."
                                        res = None
                                    else:
                                        res[[r1,r2]] = res[[r2,r1]]
                                elif etype == "scale":
                                    # KALI BARIS DENGAN ANGKA
                                    r = int(request.form.get("scale_r","")) - 1
                                    val = float(request.form.get("scale_val",""))
                                    if not (0 <= r < n_rows):
                                        error = "Baris yang dipilih salah."
                                        res = None
                                    else:
                                        res[r] = val * res[r]
                                elif etype == "add":
                                    # TAMBAH BARIS DENGAN BARIS LAIN
                                    src = int(request.form.get("add_src","")) - 1
                                    dst = int(request.form.get("add_dst","")) - 1
                                    val = float(request.form.get("add_val",""))
                                    if not (0 <= src < n_rows and 0 <= dst < n_rows):
                                        error = "Baris sumber/tujuan salah."
                                        res = None
                                    else:
                                        res[dst] = res[dst] + val * res[src]
                                else:
                                    error = "Jenis transformasi tidak dikenali."
                                    res = None
                            except Exception as e:
                                error = f"Terjadi error saat transformasi: {e}"
                                res = None
                    elif operation == "minor_cofactor":
                        # CARI MINOR & KOFAKTOR
                        if matrix1.shape[0] != matrix1.shape[1]:
                            error = "Minor dan kofaktor hanya buat matriks persegi."
                        else:
                            n = matrix1.shape[0]
                            if not (1 <= row_minor <= n and 1 <= col_minor <= n):
                                error = f"Baris dan kolom harus antara 1 dan {n}."
                            else:
                                r0 = row_minor - 1  # Karena komputer hitung dari 0
                                c0 = col_minor - 1
                                minor_mat = get_minor(matrix1, r0, c0)
                                cofactor_val = get_cofactor(matrix1, r0, c0)
                                # Bulatin hasil minor dan kofaktor
                                minor_mat_rounded = np.round(minor_mat,6).tolist()
                                cofactor_val_rounded = round(cofactor_val,6) if cofactor_val is not None else None
                                res = {
                                    "Minor": minor_mat_rounded,
                                    "Kofaktor": cofactor_val_rounded
                                }
                    else:
                        error = "Operasi tidak dikenali."
                        res = None

                # Simpan hasil akhirnya
                if error is None and res is not None:
                    if isinstance(res, dict):
                        result = res
                    elif is_scalar:
                        result = res
                    else:
                        res = np.round(res,6)
                        result = res.tolist()
                else:
                    result = None
            except Exception as e:
                error = "Terjadi error saat proses hitung: " + str(e)
                result = None

    # Terakhir, tampilkan halaman input.html
    return render_template("input.html",
                                  operation_name=operations_map[operation],
                                  needs_two_matrices=needs_two,
                                  error=error,
                                  result=result,
                                  is_scalar=is_scalar,
                                  matrix1=matrix1_txt,
                                  matrix2=matrix2_txt,
                                  operation=operation,
                                  row_minor=row_minor,
                                  col_minor=col_minor)

# ------------------------------------------
# BAGIAN MENJALANKAN SERVER
# ------------------------------------------
# Kalau file ini dijalankan (bukan diimport), maka jalankan server Flask-nya
if __name__ == "__main__":
    app.run(debug=True)  # Debug=True biar kalau error langsung kelihatan
