# Kita butuh numpy karena dia punya alat bantu untuk hitung matriks
import numpy as np

def parse_matrix(text):
    """
    Fungsi ini untuk mengubah teks (yang diisi user) menjadi matriks (array 2 dimensi).

    Misal user nulis:
    1 2 3
    4 5 6

    Akan diubah jadi:
    [[1,2,3],
     [4,5,6]]
    """
    try:
        # 1. Bersihin tiap baris dari spasi berlebih
        lines = [line.strip() for line in text.strip().split('\n') if line.strip()]
        
        # 2. Setiap baris, pisahin angkanya pakai spasi, lalu ubah jadi float (angka pecahan)
        data = [list(map(float, line.split())) for line in lines]
        
        # 3. Kalau tidak ada data yang berhasil di-parse, balikin None
        if not data:
            return None
        
        # 4. Pastikan semua baris punya jumlah kolom yang sama (misal 3 angka semua)
        col_len = len(data[0])
        for row in data:
            if len(row) != col_len:
                return None  # Kalau ada baris yang beda panjang, error
        
        # 5. Akhirnya balikin hasil array
        return np.array(data)
    
    except Exception:
        # Kalau ada error parsing (salah input), langsung balikin None
        return None

def sarrus_determinant_2x2(mat):
    """
    Fungsi untuk menghitung determinan matriks 2x2.

    Kalau bentuknya:
    |a b|
    |c d|

    Rumus hitungnya: (a * d) - (b * c)
    """
    return mat[0,0]*mat[1,1] - mat[0,1]*mat[1,0]

def sarrus_determinant_3x3(mat):
    """
    Fungsi untuk menghitung determinan matriks 3x3 pakai metode Sarrus.

    Misal matriksnya:
    |a b c|
    |d e f|
    |g h i|

    Maka rumusnya:
    = a*(e*i - f*h) - b*(d*i - f*g) + c*(d*h - e*g)

    (Kayak ngelipat matriks dan ngurangin hasilnya)
    """
    a, b, c = mat[0,0], mat[0,1], mat[0,2]
    d, e, f = mat[1,0], mat[1,1], mat[1,2]
    g, h, i = mat[2,0], mat[2,1], mat[2,2]
    return a*(e*i - f*h) - b*(d*i - f*g) + c*(d*h - e*g)

def get_minor(mat, row, col):
    """
    Fungsi ini ngambil minor dari suatu matriks.

    Maksudnya: kita hapus 1 baris dan 1 kolom dari matriks utama.
    Misal kita hapus baris ke-2 dan kolom ke-1, sisa matriks kecilnya disebut MINOR.
    """
    # Hapus baris tertentu
    minor = np.delete(mat, row, axis=0)
    # Hapus kolom tertentu
    minor = np.delete(minor, col, axis=1)
    return minor

def get_cofactor(mat, row, col):
    """
    Fungsi ini menghitung Kofaktor.

    Langkah-langkahnya:
    1. Ambil MINOR dari matriks (hapus baris dan kolom tertentu)
    2. Hitung determinan dari minor tadi
    3. Kasih tanda positif/negatif sesuai posisi baris+kolom:
       Kalau baris+kolom genap => positif
       Kalau ganjil => negatif
    """

    # Ambil minor matriks
    minor = get_minor(mat, row, col)
    det_minor = None

    # Kalau ukuran minor 2x2, pakai aturan determinan 2x2
    if minor.shape == (2,2):
        det_minor = sarrus_determinant_2x2(minor)

    # Kalau minor cuma 1x1 (satu angka), ya tinggal ambil angka itu
    elif minor.shape == (1,1):
        det_minor = minor[0,0]

    else:
        # Kalau ukuran minor aneh (bukan 2x2 atau 1x1), pakai metode numpy (linalg.det)
        try:
            det_minor = round(float(np.linalg.det(minor)),6)
        except:
            det_minor = None  # Kalau error, balik None

    # Hitung tanda kofaktornya (+ atau -)
    sign = (-1) ** (row + col)

    # Kalau hasil determinan minor ketemu, balikin kofaktor
    if det_minor is not None:
        return sign * det_minor
    else:
        return None