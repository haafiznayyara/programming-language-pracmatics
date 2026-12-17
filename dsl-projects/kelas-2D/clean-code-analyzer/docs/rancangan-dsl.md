# Rancangan CleanCheck DSL (Clean Code Analyzer DSL)

## 1. Identitas Proyek

- **Nama DSL:** CleanCheck DSL
- **Nama Kelompok:**
- **Anggota Kelompok:**
  - Febiana Afra Nabila Rachman - 251524099
  - Mohammad Haafiz Mawla Nayyara - 251524112
- **Kelas:** 2D - D4 Teknik Informatika
- **Topik DSL:** Clean Code Analyzer - Memvalidasi aturan penulisan kode berdasarkan prinsip Clean Code

## 2. Latar Belakang dan Tujuan

Kualitas kode tidak hanya diukur dari program yang berhasil berjalan, tetapi juga dari keterbacaan, kemudahan pemeliharaan (_maintainability_), dan kejelasan struktur. Dalam pengembangan perangkat lunak, pelanggaran prinsip _Clean Code_, seperti penamaan yang tidak konsisten, fungsi terlalu panjang, parameter berlebihan, blok bersarang (_nesting_) yang terlalu dalam, dan penggunaan angka literal tanpa makna (_magic numbers_), sering terjadi dan menyulitkan kolaborasi tim.

**CleanCheck DSL** dikembangkan untuk:

1. Menyediakan bahasa deklaratif sederhana untuk merepresentasikan struktur kode (modul, class, konstanta, fungsi, parameter, variabel, metrik baris/nesting, dan literal angka) beserta konfigurasi batas aturan.
2. Memisahkan tahap analisis sintaks (_parsing_ menggunakan Lark) dan validasi prinsip _Clean Code_ (_semantic analysis_ menggunakan Python).
3. Memberikan laporan pelanggaran yang spesifik dan terstruktur berdasarkan kode aturan (`CC01-CC07`).

## 3. Standar Acuan

- **Nama Standar / Praktik:** Prinsip _Clean Code_
- **Sumber Referensi:** Robert C. Martin, _Clean Code: A Handbook of Agile Software Craftsmanship_ (Prentice Hall, 2008).
- **Bab yang Dirujuk:**
  - **Bab 2 (_Meaningful Names_):** Aturan penamaan class (`PascalCase`), konvensi penamaan fungsi/variabel (`snake_case`) dan konstanta (`UPPER_SNAKE_CASE`), serta pemilihan nama yang bermakna (_intention-revealing names_).
  - **Bab 3 (_Functions_):** Ukuran fungsi yang ringkas (_Small!_), batas jumlah argumen fungsi (_Function Arguments_), dan kedalaman blok/indentasi (_Blocks and Indenting_).
  - **Bab 17 (_Smells and Heuristics_, G25):** Mengganti _magic numbers_ dengan konstanta bernama (_Replace Magic Numbers with Named Constants_).
- **Alasan Pemilihan Acuan:** Buku _Clean Code_ merupakan standar industri yang diakui luas, memiliki aturan konkret yang dapat dirumuskan menjadi parameter terukur (panjang nama, pola penamaan, jumlah parameter, jumlah baris, kedalaman nesting, dan literal angka), serta relevan untuk pembelajaran _static analysis_ berbasis DSL.

## 4. Pendekatan dan Ruang Lingkup DSL

- **Pendekatan (Opsi A):** CleanCheck DSL adalah **DSL deklaratif untuk mendeskripsikan struktur kode** (`module`, `class`, `constant`, `function`, `params`, `vars`, `lines`, `nesting`, dan literal angka yang digunakan) beserta blok konfigurasi opsional untuk menyesuaikan batas aturan tertentu (`max_params`, `max_lines`, `max_nesting`).
- **Pengguna Target:** Mahasiswa, pengembang pemula, dan pengajar yang ingin memodelkan serta memvalidasi kepatuhan struktur kode terhadap prinsip _Clean Code_ secara ringkas tanpa bergantung pada parser bahasa pemrograman penuh.
- **Ruang Lingkup:**
  - Validasi 7 aturan _Clean Code_ (`CC01-CC07`) pada tingkat deklarasi modul, class, konstanta, dan fungsi.
  - Konvensi penamaan fungsi, parameter, dan variabel menggunakan **`snake_case`**.
  - Pelaporan status hasil analisis (`VALID` atau `INVALID`) beserta kode aturan dan detail elemen yang melanggar.
- **Batasan (_Non-Goals_):**
  - Bukan _compiler_ atau _interpreter_ untuk mengeksekusi kode program.
  - Tidak mem-parse sintaks penuh bahasa pemrograman umum seperti Python, Java, atau C++ secara langsung, melainkan representasi strukturnya dalam sintaks CleanCheck DSL.

## 5. Daftar 7 Aturan Validasi Clean Code (`CC01-CC07`)

| Kode   | Nama Aturan                               | Acuan Bab                                 | Ketentuan Validasi                                                                                                                                                                                                                           | Contoh Valid                                             | Contoh Tidak Valid                                            |
| ------ | ----------------------------------------- | ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ------------------------------------------------------------- |
| `CC01` | Class Naming (`PascalCase`)               | Bab 2: _Meaningful Names (Class Names)_   | Nama class harus berformat `PascalCase` (diawali huruf kapital, hanya alfanumerik, tanpa underscore).                                                                                                                                        | `UserService`, `OrderItem`                               | `user_service`, `userService`, `User_Service`                 |
| `CC02` | Function & Variable Naming (`snake_case`) | Bab 2: _Meaningful Names_                 | Nama fungsi, parameter, dan variabel harus berformat `snake_case` (huruf kecil, angka, pemisah underscore tunggal, tidak diawali/diakhiri underscore). Konstanta menggunakan `UPPER_SNAKE_CASE`.                                             | `calculate_total`, `user_id`, `MAX_RETRY`                | `calculateTotal`, `UserName`, `_temp`, `max__retry`           |
| `CC03` | Meaningful Names                          | Bab 2: _Use Intention-Revealing Names_    | Nama fungsi, variabel, dan parameter minimal 3 karakter (pengecualian indeks loop standar `i`, `j`, `k`) dan dilarang memakai nama generik/tidak bermakna (`temp`, `tmp`, `data`, `info`, `foo`, `bar`, `obj`, `val`, `var`, `x`, `y`, `z`). | `item_price`, `total_score`, `i`                         | `a`, `ab`, `temp`, `data`, `foo`, `obj`                       |
| `CC04` | Max Function Parameters                   | Bab 3: _Functions (Function Arguments)_   | Jumlah parameter per fungsi maksimal `3` (default `3`, dapat dikonfigurasi).                                                                                                                                                                 | `params(order_id, discount_rate)`                        | `params(a, b, c, d)` (4 parameter)                            |
| `CC05` | Small Function                            | Bab 3: _Functions (Small!)_               | Panjang fungsi maksimal `20` baris (default `20`, dapat dikonfigurasi).                                                                                                                                                                      | `lines 15`                                               | `lines 35`                                                    |
| `CC06` | Max Nesting Depth                         | Bab 3: _Functions (Blocks and Indenting)_ | Kedalaman blok bersarang (_nesting_) maksimal `3` level (default `3`, dapat dikonfigurasi).                                                                                                                                                  | `nesting 2`                                              | `nesting 5`                                                   |
| `CC07` | No Magic Numbers                          | Bab 17: _Smells and Heuristics (G25)_     | Angka literal tidak boleh dipakai langsung di dalam fungsi/ekspresi kecuali nilai umum yang diperbolehkan (`0`, `1`, `-1`). Angka khusus harus dideklarasikan sebagai konstanta bernama (`UPPER_SNAKE_CASE`).                                | `constant MAX_DISCOUNT = 50` lalu merujuk `MAX_DISCOUNT` | Menggunakan literal `50` atau `3.14` langsung di dalam fungsi |

## 6. Rancangan Arsitektur Alur Pemrosesan

Alur pemrosesan CleanCheck DSL dirancang dalam empat tahap berurutan:

```text
Teks Input CleanCheck DSL
        │
        ▼
[1] Lexer & Parser (Lark + grammar.lark)
        │  └─ Mengecek validitas sintaks & menghasilkan Parse Tree
        ▼
[2] Transformer / AST Builder (main.py)
        │  └─ Mengubah Parse Tree menjadi struktur data Python terstruktur
        ▼
[3] Semantic Analyzer (main.py)
        │  └─ Menjalankan validasi aturan CC01-CC07 terhadap AST & konfigurasi
        ▼
[4] Laporan Validasi
           └─ Menampilkan status VALID / INVALID dan daftar pelanggaran
```

## 7. Rencana Tahap Selanjutnya

- **Tahap 3 (Desain Contoh Sintaks DSL):** Membuat contoh nyata input CleanCheck DSL untuk kasus valid dan kasus yang melanggar aturan `CC01-CC07`.
- **Tahap 4 (Pembuatan Grammar `grammar.lark`):** Menuliskan aturan sintaks dan token EBNF dalam format Lark agar seluruh contoh sintaks dapat di-parse tanpa syntax error.
- **Tahap 5 (Implementasi Parser & Semantic Analyzer `main.py`):** Mengimplementasikan `Lark`, `Transformer`, logika pemeriksaan `CC01-CC07`, dan format laporan output.
- **Tahap 6 (Pengujian `test_cases/`):** Menyusun dan menjalankan test case valid, test case pelanggaran semantik per aturan, serta test case syntax error.
- **Tahap 7 (Finalisasi Dokumentasi & Pull Request):** Melengkapi seluruh bagian di `README.md` dan mengajukan Pull Request ke repository utama.
