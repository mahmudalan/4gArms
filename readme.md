# Sistem Otomasi Sortir Logam v2.2

Proyek ini adalah sistem otomasi berbasis Python dan mikrokontroler (ESP32) untuk mensortir barang menjadi dua kategori: **Logam (Metal)** dan **Non-Logam (Non-Metal)**. Sistem ini menggunakan dua *robotic arm* (lengan robot) yang berkomunikasi melalui *serial port* menggunakan perintah G-Code, serta sebuah ban berjalan (conveyor) yang dilengkapi dengan dua sensor inframerah (IR). Data hasil penyortiran akan dikirimkan secara langsung (real-time) ke **Firebase Realtime Database**.

## 🌐 Website
[4G-ARMS](https://4garm.gt.tc/)

## 📸 Screenshot

<p align="center">
  <img src="assets/image.png" width="600"/>
</p>

---

## 🛠 Fitur Utama

- **Kontrol Lengan Robot Ganda (Dual Robotic Arms)**: 
  - **Arm 1 (Feeder)**: Bertugas mengambil barang mentah dan meletakkannya di atas conveyor.
  - **Arm 2 (Storage)**: Bertugas mengambil barang dari conveyor setelah dideteksi, dan menyimpannya di tempat yang sesuai (tempat logam atau non-logam).
- **Sistem Sensor dengan Anti-Noise**: Menggunakan ESP32 yang terhubung serial komputasi untuk membaca dua sensor IR. Program Python dilengkapi dengan filter *noise* dan *timeout validation* untuk memastikan benda yang terdeteksi valid (membedakan logam dan non-logam murni dari sinyal palsu).
- **Integrasi Cloud Database (Firebase)**: Setiap kali barang berhasil disortir, jumlah statistik Logam dan Non-logam yang diproses akan langsung di-update ke Firebase.
- **Keyboard Interrupts**: Fitur kontrol *start* (tombol `s`) dan *stop/exit* darurat (tombol `q`) secara mulus.

---

## ⚙️ Cara Kerja Sistem

1. **Inisialisasi**: Program akan menginisialisasi koneksi dengan Firebase, Arm 1 (COM7), Arm 2 (COM3), dan sistem Sensor/ESP32 (COM6). Ketiga perangkat ini akan melakukan *Homing* (posisi awal).
2. **Menunggu Instruksi**: Sistem akan masuk dalam mode siaga sampai tombol `s` ditekan pada keyboard. 
3. **Siklus "Pick and Put" (Arm 1)**: Robot Feeder akan mengeksekusi urutan G-Code untuk mengambil barang dan meletakkannya pada titik mulai conveyor. Benda bergerak menuju sensor.
4. **Deteksi Sensor**:
    - **IR1**: Mendeteksi saat benda masuk conveyor (sistem timer/monitoring mulai aktif).
    - **IR2**: Validasi keberadaan logam/non-logam. Jika mencapai `IR2` dalam batas waktu minimum 3 detik, benda ditetapkan sebagai `METAL`. Jika *timeout* melebihi 5 detik atau benda tidak terdeteksi oleh `IR2`, maka benda ditetapkan sebagai `NON_METAL`. Terdapat mekanisme toleransi *noise* untuk mencegah pendeteksian salah.
5. **Penyimpanan (Arm 2)**: Berdasarkan klasifikasi sensor, Robot Storage akan mengeksekusi G-Code dinamis untuk mengambil benda tersebut dan menaruhnya di kontainer yang tepat.
6. **Logging Data**: Counter barang (logam/non-logam) ditabulasi dan otomatis dikirimkan ke Firebase. Sistem mengulangi siklus ke titik (3).

---

## 📦 Setup & Instalasi

### 1. Setup Library (Python)
Pastikan Anda sudah menginstall Python versi 3 di komputer. Buka terminal atau command prompt, lalu jalankan perintah berikut:
```bash
pip install pyserial
pip install firebase-admin
pip install keyboard
```

### 2. Setup Software
1. Install **Arduino IDE** (jika perlu upload ulang atau memodifikasi file `esp32_code.ino` ke ESP32).
2. Install **RUSKOMPONEN_BOT.exe** (sesuai spesifikasi environment Anda untuk driver/antarmuka lengan robot).
3. Buat/Setup sebuah Project di **Firebase Realtime Database**. Unduh file kredensial dari Firebase (Service Account) lalu ubah namanya menjadi `firebase_credentials.json` dan letakkan satu folder dengan `main.py`.

### 3. Setup Hardware
1. Pastikan semua port (kabel serial USB dari lengan robot dan ESP32) telah terhubung dengan benar ke komputer.
2. Jika sambungan gagal diinisialisasi, cabut lalu sambung ulang kabel kom, pastikan port dikenali di *Device Manager*, lalu restart program.
3. Secara default port di program adalah `COM7` (Arm 1), `COM3` (Arm 2), dan `COM6` (Sensor). Untuk mengubah konfigurasi port, buka file `main.py` dan ubah variabel berikut:
   ```python
   PORT_ARM1 = 'COM7'
   PORT_ARM2 = 'COM3'
   PORT_SENSOR = 'COM6'
   ```

---

## 🚀 Cara Menjalankan Program (Run Code)

1. Buka Terminal (atau Command Prompt) dan arahkan direktori ke folder tempat file `main.py` berada (contoh: `cd C:\Users\Alann\OneDrive\Documents\4gArms`).
2. Jalankan perintah eksekusi berikut:
   ```bash
   python main.py
   ```
3. Tunggu hingga proses *Homing* dan kalibrasi selesai.
4. Tekan tombol **`s`** pada keyboard untuk memulai produksi massal (Siklus otomatis).
5. Pada kondisi darurat saat berjalan, tekan **`q`** atau `Ctrl+C` untuk berhenti dengan aman. Motor akan berhenti bekerja dan memutus koneksi secara tertata.
