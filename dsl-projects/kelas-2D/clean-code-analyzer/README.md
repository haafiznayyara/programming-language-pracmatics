# CleanCheck DSL - Clean Code Analyzer

## 1. Identitas Proyek

- Nama DSL: CleanCheck DSL
- Nama Kelompok: Tim CleanCheck
- Anggota Kelompok:
  - Febiana Afra Nabila Rachman - 251524099
  - Mohammad Haafiz Mawla Nayyara - 251524112
- Kelas: 2D - D4 Teknik Informatika
- Topik DSL: CLEAN CODE ANALYZER DSL - Memvalidasi aturan penulisan kode berdasarkan prinsip Clean Code

## 2. Latar Belakang dan Tujuan

Pelanggaran prinsip _Clean Code_ seperti penamaan yang tidak konsisten, fungsi yang terlalu panjang, parameter berlebihan, blok bersarang (_nesting_) yang terlalu dalam, dan penggunaan _magic numbers_ sering menurunkan keterbacaan serta menyulitkan pemeliharaan kode.

Tujuan pengembangan **CleanCheck DSL** adalah menyediakan bahasa deklaratif sederhana untuk mendeskripsikan struktur kode beserta konfigurasi batas aturan, lalu memvalidasi kepatuhannya terhadap prinsip _Clean Code_ secara otomatis menggunakan parser **Lark** dan _semantic analyzer_ **Python**.

## 3. Praktik atau Standar Acuan

- Nama standar/praktik: Prinsip _Clean Code_
- Sumber referensi: Robert C. Martin, _Clean Code: A Handbook of Agile Software Craftsmanship_ (Prentice Hall, 2008).
- Ketentuan yang digunakan:
  - **Bab 2 (_Meaningful Names_):** Penamaan class (`PascalCase`), penamaan fungsi/variabel (`snake_case`), konstanta (`UPPER_SNAKE_CASE`), serta nama yang bermakna dan deskriptif.
  - **Bab 3 (_Functions_):** Ukuran fungsi ringkas (`<= 20` baris), batas parameter (`<= 3`), dan kedalaman nesting (`<= 3`).
  - **Bab 17 (_Smells and Heuristics_, G25):** Mengganti _magic numbers_ dengan konstanta bernama.
- Alasan pemilihan acuan: Buku ini menjadi acuan yang banyak dikenal praktisi. Survei Ljung & Gonzalez-Huerta (2022) terhadap 39 praktisi menunjukkan mereka umumnya setuju dengan sebagian besar prinsip _Clean Code_. Sampelnya kecil, sehingga hasil ini tidak digeneralisasi sebagai standar resmi industri. Aturannya juga dapat diubah menjadi metrik yang bisa divalidasi otomatis.

## 4. Rancangan DSL

- **Karakteristik:** DSL deklaratif (berbasis teks) yang merepresentasikan struktur kode (`module`, `const`, `class`, `function`, `lines`, `nesting`, `vars`, `literals`) serta blok `config` opsional untuk batas aturan.
- **Pengguna:** Mahasiswa, pengembang pemula, dan pengajar yang ingin memvalidasi struktur kode berdasarkan prinsip _Clean Code_.
- **Ruang Lingkup:** Validasi 7 aturan _Clean Code_ (`CC01-CC07`) dengan konvensi `snake_case` untuk fungsi, parameter, dan variabel. Rincian arsitektur dan spesifikasi lengkap tersedia di [docs/rancangan-dsl.md](docs/rancangan-dsl.md).

Kami mempertimbangkan 10 kandidat aturan dan mengimplementasikan 7 (`CC01-CC07`), yaitu aturan yang dapat dinilai dari informasi yang direpresentasikan DSL (nama, jumlah, dan angka). Tiga kandidat di luar cakupan:

| Kandidat                                           | Alasan tidak diimplementasikan                   |
| -------------------------------------------------- | ------------------------------------------------ |
| Fungsi hanya mengerjakan satu hal (_Do One Thing_) | Perlu memahami isi dan maksud fungsi             |
| Tidak ada duplikasi kode (DRY)                     | Perlu membandingkan isi fungsi                   |
| Kualitas komentar                                  | DSL tidak merepresentasikan komentar kode sumber |

## 5. Grammar DSL

Grammar DSL didefinisikan di [grammar.lark](grammar.lark) menggunakan format Lark EBNF (`LALR(1)`).

Secara rancangan bahasa, token `IDENT` sengaja menerima seluruh format identifier yang valid secara umum agar pelanggaran penamaan (`CC01`, `CC02`, `CC03`) terdeteksi pada tahap _semantic analysis_, sedangkan parser Lark fokus memvalidasi struktur sintaks (`config`, `module`, `const`, `class`, `function`, `lines`, `nesting`, `vars`, `literals`).

```lark
// CleanCheck DSL Grammar (Lark EBNF)
// Memisahkan validasi struktur (sintaks) dari validasi aturan Clean Code (semantik CC01-CC07).

start: config_block? module_decl+

config_block: "config" "{" config_item+ "}"
config_item: CONFIG_KEY ":" INT
CONFIG_KEY: "max_params" | "max_lines" | "max_nesting"

module_decl: "module" IDENT "{" module_member* "}"
?module_member: const_decl
              | class_decl
              | function_decl

const_decl: "const" IDENT "=" SIGNED_NUMBER

class_decl: "class" IDENT "{" class_member* "}"
?class_member: const_decl
             | function_decl

function_decl: "function" IDENT "(" param_list? ")" "{" function_prop+ "}"
param_list: IDENT ("," IDENT)*

?function_prop: lines_prop
              | nesting_prop
              | vars_prop
              | literals_prop

lines_prop: "lines" ":" INT
nesting_prop: "nesting" ":" INT
vars_prop: "vars" ":" ident_list
literals_prop: "literals" ":" number_list

ident_list: IDENT ("," IDENT)*
number_list: SIGNED_NUMBER ("," SIGNED_NUMBER)*

IDENT: /[A-Za-z_][A-Za-z0-9_]*/
COMMENT: /#[^\n]*/

%import common.INT
%import common.SIGNED_NUMBER
%import common.WS
%ignore WS
%ignore COMMENT
```

## 6. Rules dan Semantic Analysis

CleanCheck DSL menerapkan 7 aturan validasi pada tahap _semantic analysis_ (`CC01-CC07`):

1. `CC01`: Class Naming (`PascalCase`)
2. `CC02`: Function & Variable Naming (`snake_case`, konstanta `UPPER_SNAKE_CASE`)
3. `CC03`: Meaningful Names (minimal 3 karakter kecuali `i`/`j`/`k`, serta melarang nama generik seperti `temp`, `data`, `foo`, `bar`, `obj`)
4. `CC04`: Max Function Parameters (`<= 3`, dapat dikonfigurasi)
5. `CC05`: Small Function (`<= 20` baris, dapat dikonfigurasi)
6. `CC06`: Max Nesting Depth (`<= 3` level, dapat dikonfigurasi)
7. `CC07`: No Magic Numbers (hanya `0`, `1`, `-1` yang diperbolehkan langsung; angka khusus wajib menjadi konstanta bernama)

Detail ketentuan dan contoh valid/tidak valid terdapat di [docs/rancangan-dsl.md](docs/rancangan-dsl.md). _(Implementasi semantic analysis akan dilengkapi pada Tahap 5.)_

## 7. Implementasi

Implementasi ada di [main.py](main.py) (Python + Lark) dengan alur:

1. **Parser:** Lark membaca `grammar.lark` dan membentuk _parse tree_.
2. **Transformer:** kelas `ToData` mengubah _parse tree_ menjadi list dan dictionary Python.
3. **Semantic analyzer:** fungsi `analyze` menerapkan `config`, lalu memeriksa `CC01-CC07`. Fungsi tanpa tepat satu `lines` dan `nesting` dilaporkan sebagai `STRUKTUR`.
4. **Laporan:** `VALID`, daftar pelanggaran (`INVALID`), atau `SYNTAX ERROR` beserta baris dan kolomnya.

Cara menjalankan:

```bash
pip install lark
python3 main.py contoh.dsl
```

## 8. Pengujian

Daftar input ada di [test-cases.md](test_cases/test-cases.md). Dijalankan dengan `python3 test_cases/run_tests.py`.

| Kelompok uji | Test case | Hasil |
|---|---|---|
| Valid | TC01, 03, 05, 07, 09, 11, 13 | Sesuai |
| Pelanggaran CC01-CC07 | TC02, 04, 06, 08, 10, 12, 14 | Sesuai |
| Syntax error | TC15, TC16 | Sesuai |

Hasil: **16 dari 16 test case sesuai**.

## 9. Kesimpulan

CleanCheck DSL berhasil memvalidasi deskripsi struktur kode terhadap tujuh aturan (CC01-CC07) menggunakan parser Lark dan semantic analyzer berbasis Python. Sintaks yang salah ditolak parser, sedangkan pelanggaran aturan dilaporkan oleh semantic analyzer. Seluruh 16 test case memberikan hasil sesuai harapan.

Keterbatasannya, CleanCheck belum menganalisis kode sumber asli: informasi seperti jumlah baris dan kedalaman nesting masih ditulis manual oleh pengguna. Pengembangan berikutnya dapat mengekstrak informasi tersebut secara otomatis dari kode sumber.

## 10. Referensi

1. Martin, R. C. (2008). _Clean Code: A Handbook of Agile Software Craftsmanship_. Prentice Hall.
2. Lark Parser Documentation. https://lark-parser.readthedocs.io/
3. Ljung, K., & Gonzalez-Huerta, J. (2022). "To Clean-Code or Not To Clean-Code": A Survey among Practitioners. https://arxiv.org/abs/2208.07056
