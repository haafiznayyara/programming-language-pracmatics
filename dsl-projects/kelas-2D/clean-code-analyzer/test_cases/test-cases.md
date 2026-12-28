# Test Case CleanCheck DSL

Kolom hasil adalah hasil yang **diharapkan**; dijalankan pada Tahap 6 setelah `main.py` selesai.

| No   | Input                                                                                          | Hasil diharapkan                             |
| ---- | ---------------------------------------------------------------------------------------------- | -------------------------------------------- |
| TC01 | `module toko { class OrderItem {} }`                                                           | VALID                                        |
| TC02 | `module toko { class user_service {} }`                                                        | INVALID (CC01)                               |
| TC03 | `module toko { function hitung_total() { lines: 10 nesting: 1 } }`                             | VALID                                        |
| TC04 | `module toko { function HitungTotal() { lines: 10 nesting: 1 } }`                              | INVALID (CC02)                               |
| TC05 | `module toko { function hitung_total() { lines: 10 nesting: 1 vars: total_harga } }`           | VALID                                        |
| TC06 | `module toko { function hitung_total() { lines: 10 nesting: 1 vars: data } }`                  | INVALID (CC03)                               |
| TC07 | `module toko { function hitung_total(harga, jumlah, diskon) { lines: 10 nesting: 1 } }`        | VALID                                        |
| TC08 | `module toko { function hitung_total(harga, jumlah, diskon, pajak) { lines: 10 nesting: 1 } }` | INVALID (CC04)                               |
| TC09 | `module toko { function hitung_total() { lines: 20 nesting: 1 } }`                             | VALID                                        |
| TC10 | `module toko { function hitung_total() { lines: 21 nesting: 1 } }`                             | INVALID (CC05)                               |
| TC11 | `module toko { function hitung_total() { lines: 10 nesting: 3 } }`                             | VALID                                        |
| TC12 | `module toko { function hitung_total() { lines: 10 nesting: 4 } }`                             | INVALID (CC06)                               |
| TC13 | `module toko { function hitung_total() { lines: 10 nesting: 1 literals: 0, 1 } }`              | VALID                                        |
| TC14 | `module toko { function hitung_total() { lines: 10 nesting: 1 literals: 50 } }`                | INVALID (CC07)                               |
| TC15 | `module toko { class OrderItem {}`                                                             | SYNTAX ERROR (kurung kurawal penutup hilang) |
| TC16 | `module toko { function hitung_total() { lines: abc nesting: 1 } }`                            | SYNTAX ERROR (nilai lines bukan angka)       |
