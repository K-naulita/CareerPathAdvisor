# career path.

Website peta karier untuk mahasiswa S1 Teknik Informatika ITS. Sistem menyimpulkan kecocokan profesi, kesenjangan kompetensi, kelayakan mengambil mata kuliah, dan rekomendasi mata kuliah pilihan, lengkap dengan jejak penjelasan untuk setiap kesimpulan.

Proyek ini disusun untuk memenuhi Final Project mata kuliah Rekayasa Sistem Berbasis Pengetahuan (EF234505), Departemen Teknik Informatika, Institut Teknologi Sepuluh Nopember.

**Demo:** (isi dengan tautan setelah deploy)

## Fitur

- **Halaman publik**: pilihan bidang karier beserta tahapan dari pemula sampai pemimpin, cerita praktisi, dan newsletter.
- **Akun**: daftar dan masuk sebagai pengguna atau admin.
- **Dasbor pengguna**: mengisi profil (nama, NRP atau ID, program studi, semester, target profesi, minat) dan riwayat studi. Kompetensi dihitung otomatis dari mata kuliah yang lulus.
- **Dasbor admin**: memantau 32 mahasiswa contoh dari tiga program studi (TI, RPL, RKA), memasukkan data secara manual, dan menelusuri penalaran sistem lewat sepuluh tab:

| Tab                         | Isi                                                                                  |
| --------------------------- | ------------------------------------------------------------------------------------ |
| Kecocokan profesi           | Peringkat 26 profesi (CQ2)                                                           |
| Kesenjangan dan rekomendasi | Kompetensi yang kurang, rekomendasi mata kuliah, jejak penjelasan (CQ3, CQ4, CQ7)    |
| Kelayakan mata kuliah       | Status boleh, tidak terpenuhi, atau tidak diketahui beserta akar penyebab (CQ5, CQ8) |
| Kompetensi                  | Kompetensi yang dimiliki (CQ1)                                                       |
| RMK relevan                 | Rumpun mata kuliah yang paling relevan untuk sebuah profesi (CQ6)                    |
| Riwayat prodi               | Kurikulum asli RPL dan RKA beserta padanannya di TI                                  |
| Semua mahasiswa             | Daftar seluruh mahasiswa contoh dengan filter program studi                          |
| Uji ground truth            | 25 test case dijalankan langsung di peramban                                         |
| Neo4j                       | Sambungan ke database graf untuk membandingkan hasil inferensi                       |
| Aturan dan jejak            | Aturan R1 sampai R10 beserta penjelasannya                                           |

## Pengetahuan dan penalaran

Data bersumber dari Module Handbook S1 Teknik Informatika ITS (Kurikulum 2023 sampai 2028), Peraturan Akademik ITS 2023, dan kerangka kompetensi SFIA 9.

| Isi knowledge base      | Jumlah                                 |
| ----------------------- | -------------------------------------- |
| Mata kuliah             | 89                                     |
| Profesi                 | 26                                     |
| Kompetensi              | 60                                     |
| Mahasiswa contoh        | 32 (M01 sampai M17 dan D01 sampai D15) |
| Kasus pengambilan ulang | 3                                      |
| Batas lulus             | 56 (nilai C)                           |

Penalaran memakai sepuluh aturan yang dijalankan bertingkat dengan negation as failure:

| Aturan       | Fungsi                                                                         |
| ------------ | ------------------------------------------------------------------------------ |
| R1 sampai R3 | Menurunkan status menempuh, ada data nilai, dan lulus dari catatan pengambilan |
| R4           | Menurunkan kompetensi yang dimiliki dari mata kuliah yang lulus                |
| R5 dan R6    | Menolak mata kuliah bila prasyarat belum ditempuh atau tidak lulus             |
| R7           | Menandai status tidak diketahui bila nilai prasyarat belum diinput             |
| R8           | Menyatakan mata kuliah boleh diambil                                           |
| R9           | Menghitung kesenjangan kompetensi terhadap target profesi                      |
| R10          | Merekomendasikan mata kuliah pilihan yang menutup kesenjangan                  |

Hasil pengujian: 25 test case dengan ground truth manual seluruhnya lulus, dan aturan dalam JavaScript menghasilkan keluaran yang sama dengan mesin Python untuk 32 mahasiswa.

## Cara membuka

Tidak perlu instalasi. Buka `index.html` di peramban. Koneksi internet dibutuhkan untuk memuat font Google Fonts, dan ada font cadangan bila offline.

Untuk menjalankan lewat server lokal:

```bash
python -m http.server 8000
```

Lalu buka http://localhost:8000.

## Akun demo

| Peran   | Pengguna           | Kata sandi   |
| ------- | ------------------ | ------------ |
| Admin   | `admin`            | `admin123`   |
| Peserta | `peserta@jalur.id` | `peserta123` |

Pengguna lain dapat mendaftar lewat tombol Daftar Gratis.

## Sambungan Neo4j (opsional)

Tab Neo4j hanya berfungsi bila database dapat dijangkau dari peramban.

1. Muat graf dasar `career_advisor_neo4j.cypher` ke database Neo4j (berkas ini tidak termasuk dalam repo).
2. Buka dasbor admin, pilih tab Neo4j, isi URI (`bolt://localhost:7687` atau `neo4j+s://...`), username, kata sandi, dan nama database, lalu klik Hubungkan.
3. Fitur yang tersedia: cek graf dasar, menjalankan inferensi R1 sampai R10, membandingkan hasil Neo4j dengan mesin JavaScript, dan menjalankan query CQ1 sampai CQ8 per blok.

Driver `neo4j-driver` dimuat dari jsDelivr saat tombol Hubungkan ditekan. Kata sandi tidak disimpan.

## Struktur repositori

| Path                                      | Isi                                                                      |
| ----------------------------------------- | ------------------------------------------------------------------------ |
| `index.html`                              | Seluruh situs: tampilan, data, dan aturan R1 sampai R10 dalam JavaScript |
| `data/data_knowledge_base.json`           | Sumber data mata kuliah, profesi, dan kompetensi                         |
| `data/mahasiswa_dummy_15_TI_RPL_RKA.json` | Data mahasiswa contoh                                                    |
| `data/career_advisor_neo4j_aturan.cypher` | Aturan R1 sampai R10 dalam Cypher                                        |
| `data/career_advisor_neo4j_query.cypher`  | Query CQ1 sampai CQ8 dalam Cypher                                        |
| `data/test_ground_truth.py`               | Test case dengan ground truth                                            |

Folder `data/` berfungsi sebagai arsip. Situs tidak membacanya saat dibuka karena datanya sudah tertanam di `index.html`.

## Deploy

Situs bersifat statis sehingga dapat dipublikasikan di Cloudflare Pages atau GitHub Pages. Pada Cloudflare Pages, kosongkan build command dan isi build output directory dengan `/`.

## Batasan

- Akun dan data pengguna disimpan di `localStorage` peramban, bukan di server. Situs ini adalah demonstrasi, bukan sistem autentikasi yang sesungguhnya.
- Nama praktisi, video, dan artikel pada halaman publik adalah placeholder.
- Prasyarat sepuluh mata kuliah dan pengelompokan mata kuliah pilihan ke RMK belum terverifikasi karena tidak tercantum di handbook.
- Ambang lulus prasyarat pada sistem (nilai C) lebih ketat daripada Peraturan Akademik ITS (nilai D).
- Bobot kompetensi inti (2) dan pendukung (1) belum dikalibrasi, sehingga peringkat profesi sensitif terhadap pilihan bobot.
- Mata kuliah RPL dan RKA tanpa padanan di kurikulum TI dicatat pada tab Riwayat prodi tetapi tidak ikut penalaran.
- Kredensial database sebaiknya tidak ditaruh di front-end pada penggunaan sungguhan. Gunakan backend perantara.

## Tim

| Nama                 | NRP        |
| -------------------- | ---------- |
| Kartika Nana Naulita | 5025241021 |
| Safa Mashita         | 5025241022 |
| Devina Balqis Aurora | 5025241034 |
| Via Hana Nurma Putri | 5025241048 |
