# PRODUCT REQUIREMENTS DOCUMENT (PRD)
## Campus Equipment Borrowing Management System
**Product Name:** CampusEquip  
**Product Type:** Web-Based Application  
**Version:** 1.0  
**Status:** Initial Draft

---

# 1. Product Overview

## 1.1 Product Description

CampusEquip adalah aplikasi berbasis web yang dirancang untuk membantu universitas dalam mengelola peminjaman dan inventaris peralatan kampus secara terstruktur.

Aplikasi ini memungkinkan mahasiswa untuk melihat daftar peralatan yang tersedia, mencari peralatan berdasarkan kategori, serta mengajukan permohonan peminjaman. Administrator dapat mengelola inventaris, kategori, pengguna, dan permohonan peminjaman, termasuk menyetujui atau menolak permohonan serta mencatat pengembalian peralatan.

Sistem ini bertujuan untuk menggantikan proses peminjaman manual yang masih menggunakan kertas, spreadsheet, atau komunikasi informal.

## 1.2 Problem Statement

Pengelolaan peminjaman peralatan kampus yang dilakukan secara manual dapat menimbulkan berbagai permasalahan, seperti kesulitan mengetahui ketersediaan peralatan, pencatatan peminjaman yang tidak terorganisasi, bentrokan jadwal peminjaman, serta kesulitan dalam memantau tanggung jawab peminjam. Selain itu, administrator membutuhkan waktu lebih banyak untuk mengelola inventaris dan memproses permohonan peminjaman. Kondisi tersebut dapat meningkatkan risiko kehilangan aset dan kesalahan pencatatan. Oleh karena itu, dibutuhkan sistem berbasis web yang dapat mengintegrasikan pengelolaan inventaris dan proses peminjaman dalam satu platform.

## 1.3 Product Objectives

Tujuan utama pengembangan CampusEquip adalah:

1. Mempermudah mahasiswa dalam mencari dan melihat ketersediaan peralatan kampus.
2. Menyediakan mekanisme pengajuan peminjaman peralatan secara online.
3. Mempermudah administrator dalam mengelola inventaris dan kategori peralatan.
4. Menyediakan pencatatan status peminjaman dan pengembalian peralatan.
5. Mengurangi kesalahan pencatatan dan meningkatkan transparansi proses peminjaman.
6. Menyediakan informasi riwayat peminjaman yang dapat diakses sesuai hak pengguna.

## 1.4 Target Users

| User | Description | Main Goals |
|---|---|---|
| Student | Mahasiswa yang membutuhkan peralatan kampus untuk kegiatan akademik. | Melihat peralatan, mengajukan peminjaman, dan memantau status permohonan. |
| Administrator | Petugas yang bertanggung jawab mengelola inventaris dan proses peminjaman. | Mengelola peralatan, pengguna, kategori, permohonan, dan pengembalian. |

---

# 2. Project Scope

## 2.1 In-Scope Features

Fitur yang termasuk dalam pengembangan CampusEquip:

- User registration dan login.
- Role-based dashboard untuk Student dan Administrator.
- Melihat daftar peralatan kampus.
- Mencari dan memfilter peralatan.
- Melihat detail peralatan.
- Mengajukan permohonan peminjaman.
- Melihat status permohonan peminjaman.
- Melihat riwayat peminjaman.
- Mengelola data peralatan (CRUD).
- Mengelola kategori peralatan (CRUD).
- Mengelola data pengguna (CRUD).
- Mengelola permohonan peminjaman.
- Menyetujui atau menolak permohonan.
- Mencatat pengembalian peralatan.

## 2.2 Out-of-Scope Features

Fitur berikut tidak termasuk dalam versi awal:

- Pembayaran atau denda secara online.
- Integrasi dengan sistem akademik universitas.
- Notifikasi melalui WhatsApp, Telegram, atau SMS.
- QR Code atau barcode scanning.
- Integrasi dengan perangkat keras.
- Sistem reservasi otomatis berdasarkan kalender.
- Multi-campus management.
- Database server dan sistem penyimpanan database relasional.

---

# 3. User Roles and Permissions

Sistem memiliki dua jenis pengguna utama.

## 3.1 Student

Mahasiswa memiliki akses untuk:

- Melakukan registrasi dan login.
- Melihat dashboard mahasiswa.
- Melihat daftar peralatan.
- Mencari peralatan berdasarkan nama.
- Memfilter peralatan berdasarkan kategori.
- Melihat detail peralatan.
- Mengajukan permohonan peminjaman.
- Melihat status permohonan.
- Melihat riwayat peminjaman.

Mahasiswa tidak memiliki akses untuk mengelola inventaris, kategori, atau data pengguna lainnya.

## 3.2 Administrator

Administrator memiliki akses untuk:

- Login ke dashboard administrator.
- Melihat statistik inventaris dan peminjaman.
- Mengelola data peralatan.
- Mengelola kategori peralatan.
- Mengelola data pengguna.
- Melihat seluruh permohonan peminjaman.
- Menyetujui atau menolak permohonan.
- Mencatat pengembalian peralatan.
- Melihat riwayat peminjaman.

## 3.3 Permission Matrix

| Feature | Student | Administrator |
|---|:---:|:---:|
| Register | Yes | No |
| Login | Yes | Yes |
| View Dashboard | Yes | Yes |
| View Equipment | Yes | Yes |
| Search Equipment | Yes | Yes |
| View Equipment Detail | Yes | Yes |
| Submit Borrowing Request | Yes | No |
| View Own Borrowing History | Yes | Yes |
| View All Borrowing Requests | No | Yes |
| Approve / Reject Request | No | Yes |
| Record Equipment Return | No | Yes |
| Manage Equipment | No | Yes |
| Manage Categories | No | Yes |
| Manage Users | No | Yes |

---

# 4. Data Model and Entities

Sistem menggunakan empat entitas utama.

## 4.1 User

Entitas User menyimpan informasi pengguna yang terdaftar di dalam sistem.

| Attribute | Data Type | Description |
|---|---|---|
| user_id | Integer / String | Unique identifier pengguna. |
| name | String | Nama lengkap pengguna. |
| email | String | Email pengguna. |
| password | String | Password pengguna. |
| role | String | Student atau Administrator. |
| created_at | DateTime | Tanggal registrasi. |

**CRUD Operations:**
- Create: Menambahkan pengguna baru melalui registrasi atau administrator.
- Read: Melihat informasi pengguna.
- Update: Mengubah informasi pengguna.
- Delete: Menghapus data pengguna.

## 4.2 Equipment

Entitas Equipment menyimpan informasi peralatan kampus.

| Attribute | Data Type | Description |
|---|---|---|
| equipment_id | Integer / String | Unique identifier peralatan. |
| name | String | Nama peralatan. |
| description | String | Deskripsi peralatan. |
| category_id | Integer / String | Referensi kategori peralatan. |
| quantity | Integer | Jumlah unit peralatan. |
| available_quantity | Integer | Jumlah unit yang tersedia. |
| condition | String | Kondisi peralatan. |
| status | String | Available, Borrowed, atau Unavailable. |
| image | String | URL atau path gambar peralatan. |

**CRUD Operations:**
- Create: Menambahkan peralatan baru.
- Read: Melihat daftar dan detail peralatan.
- Update: Mengubah informasi dan jumlah peralatan.
- Delete: Menghapus data peralatan.

## 4.3 Category

Entitas Category digunakan untuk mengelompokkan peralatan berdasarkan jenisnya.

| Attribute | Data Type | Description |
|---|---|---|
| category_id | Integer / String | Unique identifier kategori. |
| name | String | Nama kategori. |
| description | String | Deskripsi kategori. |

Contoh kategori:
- Electronics
- Computer Equipment
- Photography
- Presentation Equipment
- Laboratory Equipment

**CRUD Operations:**
- Create: Menambahkan kategori.
- Read: Melihat daftar kategori.
- Update: Mengubah informasi kategori.
- Delete: Menghapus kategori.

## 4.4 Borrowing

Entitas Borrowing menyimpan informasi permohonan dan transaksi peminjaman peralatan.

| Attribute | Data Type | Description |
|---|---|---|
| borrowing_id | Integer / String | Unique identifier peminjaman. |
| user_id | Integer / String | Referensi pengguna yang meminjam. |
| equipment_id | Integer / String | Referensi peralatan yang dipinjam. |
| borrow_date | Date | Tanggal mulai peminjaman. |
| return_date | Date | Tanggal rencana pengembalian. |
| actual_return_date | Date | Tanggal pengembalian sebenarnya. |
| quantity | Integer | Jumlah unit yang dipinjam. |
| purpose | String | Tujuan peminjaman. |
| status | String | Status permohonan atau transaksi. |

**Borrowing Status:**
- Pending: Permohonan menunggu keputusan administrator.
- Approved: Permohonan disetujui.
- Rejected: Permohonan ditolak.
- Borrowed: Peralatan telah dipinjam oleh mahasiswa.
- Returned: Peralatan telah dikembalikan.

**CRUD Operations:**
- Create: Membuat permohonan peminjaman.
- Read: Melihat detail dan riwayat peminjaman.
- Update: Memperbarui status peminjaman dan informasi pengembalian.
- Delete: Menghapus data peminjaman sesuai ketentuan administrator.

---

# 5. Entity Relationships

Hubungan antarentitas:

| Relationship | Description |
|---|---|
| User – Borrowing | Satu pengguna dapat memiliki banyak catatan peminjaman. |
| Equipment – Borrowing | Satu peralatan dapat muncul dalam banyak catatan peminjaman pada waktu yang berbeda. |
| Category – Equipment | Satu kategori dapat memiliki banyak peralatan. |

**Relationship Overview:**

- User (1) → (N) Borrowing
- Equipment (1) → (N) Borrowing
- Category (1) → (N) Equipment

Fitur peminjaman merupakan fitur multi-entity karena melibatkan User, Equipment, dan Borrowing secara bersamaan.

---

# 6. Functional Requirements

## 6.1 Authentication

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | Sistem harus menyediakan halaman registrasi pengguna. | High |
| FR-02 | Sistem harus menyediakan halaman login. | High |
| FR-03 | Sistem harus memvalidasi email dan password pengguna. | High |
| FR-04 | Sistem harus mengarahkan pengguna ke dashboard sesuai role. | High |
| FR-05 | Sistem harus menyediakan fitur logout. | High |

## 6.2 Equipment Management

| ID | Requirement | Priority |
|---|---|---|
| FR-06 | Administrator dapat menambahkan peralatan baru. | High |
| FR-07 | Administrator dapat melihat daftar peralatan. | High |
| FR-08 | Administrator dapat mengubah informasi peralatan. | High |
| FR-09 | Administrator dapat menghapus peralatan. | High |
| FR-10 | Mahasiswa dapat melihat daftar peralatan. | High |
| FR-11 | Mahasiswa dapat mencari peralatan berdasarkan nama. | Medium |
| FR-12 | Mahasiswa dapat memfilter peralatan berdasarkan kategori. | Medium |
| FR-13 | Mahasiswa dapat melihat detail dan ketersediaan peralatan. | High |

## 6.3 Category Management

| ID | Requirement | Priority |
|---|---|---|
| FR-14 | Administrator dapat menambahkan kategori. | Medium |
| FR-15 | Administrator dapat melihat daftar kategori. | Medium |
| FR-16 | Administrator dapat mengubah kategori. | Medium |
| FR-17 | Administrator dapat menghapus kategori. | Medium |

## 6.4 Borrowing Management

| ID | Requirement | Priority |
|---|---|---|
| FR-18 | Mahasiswa dapat mengajukan peminjaman peralatan. | High |
| FR-19 | Sistem harus memeriksa ketersediaan jumlah peralatan sebelum menerima permohonan. | High |
| FR-20 | Sistem harus menyimpan permohonan dengan status Pending. | High |
| FR-21 | Administrator dapat melihat seluruh permohonan peminjaman. | High |
| FR-22 | Administrator dapat menyetujui permohonan. | High |
| FR-23 | Administrator dapat menolak permohonan. | High |
| FR-24 | Mahasiswa dapat melihat status permohonannya. | High |
| FR-25 | Administrator dapat mencatat pengembalian peralatan. | High |
| FR-26 | Mahasiswa dapat melihat riwayat peminjaman. | Medium |

## 6.5 User Management

| ID | Requirement | Priority |
|---|---|---|
| FR-27 | Administrator dapat melihat daftar pengguna. | Medium |
| FR-28 | Administrator dapat menambahkan pengguna. | Medium |
| FR-29 | Administrator dapat mengubah informasi pengguna. | Medium |
| FR-30 | Administrator dapat menghapus pengguna. | Medium |

---

# 7. Core Business Rules

Bagian ini menjelaskan aturan utama yang harus diterapkan agar proses peminjaman berjalan dengan benar.

## 7.1 Equipment Availability

1. Peralatan hanya dapat diajukan untuk dipinjam jika jumlah unit yang tersedia mencukupi.
2. Jumlah unit yang tersedia tidak boleh bernilai negatif.
3. Peralatan yang sedang dipinjam tidak boleh ditampilkan sebagai tersedia sepenuhnya apabila tidak ada unit tersisa.
4. Status peralatan harus diperbarui berdasarkan jumlah unit yang tersedia.

## 7.2 Borrowing Request

1. Setiap permohonan harus memiliki pengguna dan peralatan yang valid.
2. Setiap permohonan harus memiliki tanggal peminjaman dan rencana pengembalian.
3. Tanggal pengembalian tidak boleh lebih awal daripada tanggal peminjaman.
4. Jumlah unit yang diajukan harus lebih besar dari nol.
5. Permohonan baru memiliki status Pending.
6. Mahasiswa hanya dapat melihat permohonan miliknya sendiri.

## 7.3 Approval and Rejection

1. Hanya administrator yang dapat menyetujui atau menolak permohonan.
2. Permohonan yang disetujui mengubah status menjadi Approved, kemudian menjadi Borrowed ketika peralatan diserahkan kepada mahasiswa.
3. Jumlah unit tersedia dikurangi ketika peminjaman benar-benar dikonfirmasi.
4. Permohonan yang ditolak tidak mengurangi jumlah unit tersedia.
5. Permohonan yang sudah diproses tidak boleh disetujui atau ditolak kembali tanpa mekanisme perubahan status yang sesuai.

## 7.4 Equipment Return

1. Administrator mencatat pengembalian peralatan.
2. Setelah pengembalian dikonfirmasi, status peminjaman berubah menjadi Returned.
3. Jumlah unit tersedia bertambah kembali sesuai jumlah unit yang dikembalikan.
4. Sistem menyimpan tanggal pengembalian sebenarnya.

---

# 8. Main Application Features

Berikut fitur utama yang akan ditampilkan kepada pengguna.

| Feature | Description | Entities Involved | User |
|---|---|---|---|
| User Authentication | Registrasi, login, dan logout. | User | Student, Admin |
| Equipment Catalog | Menampilkan daftar peralatan kampus. | Equipment, Category | Student, Admin |
| Equipment Search | Mencari dan memfilter peralatan. | Equipment, Category | Student |
| Equipment Management | Mengelola inventaris peralatan. | Equipment, Category | Admin |
| Category Management | Mengelola kategori peralatan. | Category | Admin |
| Borrowing Request | Mengajukan peminjaman peralatan. | User, Equipment, Borrowing | Student |
| Borrowing Approval | Menyetujui atau menolak permohonan. | User, Equipment, Borrowing | Admin |
| Borrowing History | Menampilkan riwayat peminjaman. | User, Equipment, Borrowing | Student, Admin |
| Equipment Return | Mencatat pengembalian peralatan. | Equipment, Borrowing | Admin |
| User Management | Mengelola informasi pengguna. | User | Admin |
| Dashboard Statistics | Menampilkan ringkasan inventaris dan peminjaman. | Equipment, Borrowing, User | Admin |

---

# 9. User Flow and Navigation

## 9.1 Authentication Flow

**Register:**

Register Page → Fill Registration Form → Validate Input → Create User → Login Page

**Login:**

Login Page → Enter Credentials → Validate Credentials → Check User Role → Student Dashboard / Admin Dashboard

## 9.2 Student Flow

**Browse Equipment:**

Student Dashboard → Equipment Catalog → Search / Filter → Equipment Detail

**Borrow Equipment:**

Equipment Catalog → Equipment Detail → Borrow Request Form → Submit Request → Borrowing Status

**View Borrowing History:**

Student Dashboard → Borrowing History → View Borrowing Details

## 9.3 Administrator Flow

**Manage Equipment:**

Admin Dashboard → Equipment Management → Add / View / Edit / Delete Equipment

**Manage Categories:**

Admin Dashboard → Category Management → Add / View / Edit / Delete Category

**Manage Borrowing:**

Admin Dashboard → Borrowing Requests → View Request Details → Approve / Reject → Update Status

**Manage Returns:**

Admin Dashboard → Borrowing Management → Select Borrowed Equipment → Confirm Return → Update Equipment Availability

**Manage Users:**

Admin Dashboard → User Management → View / Add / Edit / Delete User

---

# 10. UI/UX Design Guidelines

Desain antarmuka CampusEquip mengikuti konsep modern, minimalis, dan konsisten.

## 10.1 Color Palette

| Component | Color | Hex Code |
|---|---|---|
| Primary Color | Purple | #5548D9 |
| Main Background | Light Gray | #F5F6FA |
| Card Background | White | #FFFFFF |
| Primary Text | Dark Gray | #202333 |
| Secondary Text | Muted Gray | #85899B |
| Border | Light Gray | #EAEBF1 |
| Success | Green | #16865B |
| Warning | Orange | #B87516 |
| Danger | Red | #C34C58 |

## 10.2 Typography

| Component | Font |
|---|---|
| Main Font | Inter |
| Secondary / Fallback Font | Arial, sans-serif |
| Heading | Inter, Semi-bold / Bold |
| Body Text | Inter, Regular |
| Button Text | Inter, Medium |

## 10.3 Reusable UI Components

| Component | Description |
|---|---|
| Primary Button | Tombol utama dengan warna ungu. |
| Secondary Button | Tombol alternatif dengan warna netral. |
| Danger Button | Tombol untuk tindakan berisiko seperti Delete. |
| Equipment Card | Menampilkan gambar, nama, kategori, dan ketersediaan peralatan. |
| Statistic Card | Menampilkan angka ringkasan pada dashboard. |
| Search Bar | Input pencarian peralatan atau data lainnya. |
| Filter Dropdown | Memfilter data berdasarkan kategori atau status. |
| Sidebar Navigation | Navigasi utama aplikasi. |
| Page Header | Judul halaman dan informasi singkat. |
| Form Input | Input untuk teks, email, password, dan angka. |
| Status Badge | Indikator status peminjaman dan ketersediaan. |
| Data Table | Menampilkan data dalam bentuk tabel. |
| Modal Dialog | Konfirmasi tindakan seperti penghapusan atau persetujuan. |
| Notification | Pesan keberhasilan atau kegagalan tindakan. |

## 10.4 Design Principles

1. Consistency: Menggunakan warna, tipografi, dan komponen yang konsisten.
2. Simplicity: Menghindari elemen visual yang tidak diperlukan.
3. Usability: Memastikan navigasi mudah dipahami.
4. Readability: Menggunakan ukuran dan kontras teks yang nyaman dibaca.
5. Feedback: Memberikan informasi setelah pengguna melakukan tindakan.

---

# 11. High-Level Fidelity Wireframe Pages

Wireframe dibuat dengan tingkat detail yang cukup untuk menunjukkan struktur, tata letak, dan komponen utama tanpa harus membuat desain visual yang terlalu kompleks.

## 11.1 Login Page

**Components:**
- CampusEquip logo.
- Email input.
- Password input.
- Login button.
- Register link.

**Purpose:** Memungkinkan pengguna masuk ke dalam sistem.

## 11.2 Register Page

**Components:**
- CampusEquip logo.
- Full name input.
- Email input.
- Password input.
- Confirm password input.
- Register button.
- Login link.

**Purpose:** Memungkinkan mahasiswa membuat akun baru.

## 11.3 Student Dashboard

**Components:**
- Sidebar navigation.
- Welcome message.
- Summary cards.
- Equipment search bar.
- Category filter.
- Equipment cards.

**Purpose:** Menjadi halaman utama mahasiswa untuk mencari dan mengajukan peminjaman peralatan.

## 11.4 Equipment Detail Page

**Components:**
- Equipment image.
- Equipment name.
- Category.
- Description.
- Availability status.
- Available quantity.
- Borrow button.

**Purpose:** Menampilkan informasi lengkap sebelum mahasiswa mengajukan peminjaman.

## 11.5 Borrowing History Page

**Components:**
- Page header.
- Search bar.
- Borrowing history table.
- Borrowing date.
- Return date.
- Status badge.
- Detail action.

**Purpose:** Memungkinkan mahasiswa memantau permohonan dan riwayat peminjaman.

## 11.6 Admin Dashboard

**Components:**
- Sidebar navigation.
- Welcome message.
- Total equipment card.
- Available equipment card.
- Active borrowing card.
- Pending request card.
- Recent borrowing table.

**Purpose:** Menampilkan ringkasan kondisi inventaris dan aktivitas peminjaman.

## 11.7 Equipment Management Page

**Components:**
- Page header.
- Add equipment button.
- Search bar.
- Category filter.
- Equipment table.
- Edit button.
- Delete button.

**Purpose:** Memungkinkan administrator mengelola inventaris kampus.

## 11.8 Borrowing Management Page

**Components:**
- Page header.
- Search bar.
- Status filter.
- Borrowing request table.
- Request detail button.
- Approve button.
- Reject button.
- Return confirmation action.

**Purpose:** Memungkinkan administrator memproses permohonan dan pengembalian peralatan.

---

# 12. Technical Requirements

## 12.1 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML5 | Struktur halaman web. |
| Frontend | CSS3 | Styling dan layout. |
| Frontend | JavaScript | Interaksi dan komunikasi dengan backend. |
| Backend | Python | Bahasa pemrograman backend. |
| Backend Framework | Flask | Menyediakan REST API. |
| Data Storage | Python Dictionary / JSON | Penyimpanan data tanpa database. |
| Deployment | Cloud Hosting | Menjalankan aplikasi agar dapat diakses melalui internet. |

## 12.2 Application Architecture

Aplikasi menggunakan arsitektur sederhana yang memisahkan frontend dan backend.

**Frontend Layer:**
- Menampilkan halaman aplikasi.
- Mengelola input pengguna.
- Mengirim HTTP request ke backend.
- Menampilkan respons dari backend.

**Backend Layer:**
- Menerima request dari frontend.
- Memvalidasi input.
- Menjalankan business logic.
- Mengelola data menggunakan Python Dictionary atau JSON.
- Mengirim respons dalam format JSON.

**Data Layer:**
- Menyimpan data User.
- Menyimpan data Equipment.
- Menyimpan data Category.
- Menyimpan data Borrowing.

Alur komunikasi:

Frontend → HTTP Request → Flask REST API → Business Logic → Python Dictionary / JSON → HTTP Response → Frontend

## 12.3 Storage Constraints

Sesuai persyaratan tugas:

1. Sistem tidak menggunakan database seperti MySQL, PostgreSQL, atau SQLite.
2. Data dikelola menggunakan Python Dictionary, List, atau JSON.
3. Setiap entitas memiliki struktur data yang terorganisasi.
4. Operasi CRUD dilakukan melalui backend.
5. Sistem tidak membutuhkan database server.

Untuk implementasi awal, data dapat disimpan dalam struktur Python Dictionary selama aplikasi berjalan. Jika penyimpanan permanen diperlukan dan diperbolehkan oleh ketentuan tugas, data dapat disimpan ke file JSON.

---

# 13. Non-Functional Requirements

| ID | Requirement | Description |
|---|---|---|
| NFR-01 | Usability | Antarmuka harus mudah digunakan dan dipahami. |
| NFR-02 | Performance | Halaman dan data harus ditampilkan dalam waktu yang wajar. |
| NFR-03 | Responsiveness | Antarmuka harus dapat menyesuaikan ukuran layar desktop dan mobile. |
| NFR-04 | Security | Password tidak boleh disimpan sebagai plaintext; gunakan hashing. |
| NFR-05 | Authorization | Pengguna hanya dapat mengakses fitur sesuai role. |
| NFR-06 | Data Validation | Input harus divalidasi sebelum diproses backend. |
| NFR-07 | Maintainability | Struktur kode frontend dan backend harus dipisahkan. |
| NFR-08 | Consistency | Komponen dan tampilan UI harus konsisten di seluruh halaman. |

---

# 14. API Endpoint Planning

Berikut rancangan endpoint REST API yang dapat digunakan saat implementasi.

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/auth/register | Registrasi pengguna. |
| POST | /api/auth/login | Login pengguna. |
| POST | /api/auth/logout | Logout pengguna. |
| GET | /api/users | Mendapatkan daftar pengguna. |
| GET | /api/users/{id} | Mendapatkan detail pengguna. |
| POST | /api/users | Menambahkan pengguna. |
| PUT | /api/users/{id} | Mengubah data pengguna. |
| DELETE | /api/users/{id} | Menghapus pengguna. |
| GET | /api/equipment | Mendapatkan daftar peralatan. |
| GET | /api/equipment/{id} | Mendapatkan detail peralatan. |
| POST | /api/equipment | Menambahkan peralatan. |
| PUT | /api/equipment/{id} | Mengubah peralatan. |
| DELETE | /api/equipment/{id} | Menghapus peralatan. |
| GET | /api/categories | Mendapatkan daftar kategori. |
| POST | /api/categories | Menambahkan kategori. |
| PUT | /api/categories/{id} | Mengubah kategori. |
| DELETE | /api/categories/{id} | Menghapus kategori. |
| GET | /api/borrowings | Mendapatkan daftar peminjaman. |
| GET | /api/borrowings/{id} | Mendapatkan detail peminjaman. |
| POST | /api/borrowings | Membuat permohonan peminjaman. |
| PUT | /api/borrowings/{id}/approve | Menyetujui permohonan. |
| PUT | /api/borrowings/{id}/reject | Menolak permohonan. |
| PUT | /api/borrowings/{id}/return | Mencatat pengembalian. |

Endpoint harus menerapkan pemeriksaan role dan kepemilikan data pada backend, bukan hanya menyembunyikan tombol di frontend.

---

# 15. Acceptance Criteria

Sistem dianggap memenuhi kebutuhan dasar apabila:

1. Mahasiswa dapat melakukan registrasi dan login.
2. Administrator dapat login menggunakan akun administrator.
3. Pengguna diarahkan ke dashboard berdasarkan role.
4. Administrator dapat melakukan CRUD terhadap User, Equipment, dan Category.
5. Mahasiswa dapat melihat dan mencari peralatan.
6. Mahasiswa dapat mengajukan permohonan peminjaman.
7. Permohonan baru tersimpan dengan status Pending.
8. Administrator dapat menyetujui atau menolak permohonan.
9. Jumlah peralatan tersedia diperbarui ketika peminjaman dikonfirmasi dan ketika pengembalian dicatat.
10. Mahasiswa dapat melihat status dan riwayat peminjaman.
11. Data dan relasi antarentitas dapat dikelola tanpa database.
12. Frontend dan backend dapat berkomunikasi melalui REST API.
13. Fitur dan data yang ditampilkan sesuai dengan hak akses pengguna.

---

# 16. Development Priority

Untuk menghindari kompleksitas yang berlebihan, pengembangan dibagi menjadi beberapa tahap.

| Phase | Development Tasks | Priority |
|---|---|---|
| Phase 1 | Project setup, frontend/backend structure, data models. | High |
| Phase 2 | Registration, login, logout, role management. | High |
| Phase 3 | Equipment CRUD dan Category CRUD. | High |
| Phase 4 | Equipment catalog, search, filter, dan detail. | High |
| Phase 5 | Borrowing request dan approval/rejection. | High |
| Phase 6 | Borrowing history dan equipment return. | High |
| Phase 7 | User management dan dashboard statistics. | Medium |
| Phase 8 | UI refinement, testing, dan deployment. | Medium |

---

# 17. Project Success Metrics

Keberhasilan proyek diukur berdasarkan:

- Seluruh entitas utama memiliki operasi CRUD.
- Mahasiswa dapat menyelesaikan alur pengajuan peminjaman.
- Administrator dapat menyelesaikan alur persetujuan dan pengembalian.
- Informasi ketersediaan peralatan diperbarui dengan benar.
- Tidak terdapat akses fitur yang melanggar role pengguna.
- Frontend dan backend berjalan serta terintegrasi.
- Seluruh halaman utama memiliki desain yang konsisten.

---

# 18. Final Product Summary

CampusEquip merupakan aplikasi web pengelolaan inventaris dan peminjaman peralatan kampus dengan dua role utama, yaitu Student dan Administrator.

Aplikasi memiliki empat entitas utama, yaitu User, Equipment, Category, dan Borrowing. Seluruh entitas dikelola menggunakan operasi CRUD tanpa menggunakan database, sesuai batasan tugas.

Mahasiswa dapat mencari peralatan, melihat ketersediaan, mengajukan peminjaman, dan memantau riwayat. Administrator dapat mengelola inventaris, kategori, pengguna, permohonan peminjaman, serta pengembalian peralatan.

Dengan memisahkan frontend dan backend menggunakan HTML, CSS, JavaScript, Python, dan Flask REST API, CampusEquip diharapkan menjadi sistem sederhana yang dapat meningkatkan efisiensi dan keteraturan proses peminjaman peralatan kampus.