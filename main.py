import time
import sys
import keyboard
import queue
# Pastikan library movement dan manager sudah benar path-nya di folder Anda
from movement.arm1_movement import RobotFeeder
from movement.arm2_movement import RobotStorage
from manager.sensor_manager import SensorThread
from manager.firebase_manager import FirebaseManager

# KONFIGURASI PORT
PORT_ARM1 = 'COM7'
PORT_ARM2 = 'COM3'
PORT_SENSOR = 'COM6'

# KONFIGURASI FIREBASE
FIREBASE_URL = 'https://garm-1d5ed-default-rtdb.asia-southeast1.firebasedatabase.app/'
CREDENTIAL_FILE = 'firebase_credentials.json'

def main():
    print("========================================")
    print("   SISTEM OTOMASI SORTIR LOGAM v2.2")
    print("    (Anti-Noise IR1 & IR2 Activated)")
    print("========================================")

    r1 = None
    r2 = None
    sensor = None
    fb = None

    try:
        # --- 1. INISIALISASI ---
        print("[INIT] Menghubungkan Firebase...")
        # Bungkus try-except firebase agar program tetap jalan meski internet mati (opsional)
        try:
            fb = FirebaseManager(CREDENTIAL_FILE, FIREBASE_URL)
        except Exception as e:
            print(f"[WARNING] Firebase Error: {e}")

        print("[INIT] Menghubungkan Robot & Sensor...")
        r1 = RobotFeeder("ROBOT 1 (Feeder)", PORT_ARM1)
        r2 = RobotStorage("ROBOT 2 (Storage)", PORT_ARM2)
        
        sensor = SensorThread(PORT_SENSOR)
        if not sensor.connect():
            raise Exception("Sensor Check Fail")
        sensor.start()

        print("\n[SYSTEM] Homing Selesai. Sensor Aktif.")
        
        # --- 2. WAIT FOR START (Tombol 's') ---
        print("\n>>> TEKAN TOMBOL 's' UNTUK MEMULAI PRODUKSI <<<")
        while True:
            if keyboard.is_pressed('s'):
                print("[START] Sistem Dimulai dalam 2 detik...")
                time.sleep(2)
                break
            if keyboard.is_pressed('q'):
                print("[EXIT] Program dibatalkan.")
                sys.exit()
            time.sleep(0.1)

        # --- 3. LOOP PRODUKSI ---
        while True:
            # Cek Exit Loop
            if keyboard.is_pressed('q'):
                print("\n[STOP] Berhenti diminta user...")
                break

            print("\n-------------------------------------------")
            print("[CYCLE] Memulai Siklus Baru...")

            # A. BERSIHKAN DATA SENSOR LAMA
            sensor.disable_monitoring()
            sensor.reset_queue()
            
            # B. ARM 1: PICK AND PUT
            print("[ARM 1] Pick and Put...")
            r1.pickAndPut() 
            print("[ARM 1] Selesai meletakkan barang.")

            # Beritahu sensor bahwa barang telah diletakkan, mulai validasi filter noise IR1 (3 detik)
            sensor.notify_item_placed()
            # Bersihkan ulang queue jika sempat ada noise saat arm1 bergerak
            sensor.reset_queue()

            # C. WAIT FOR CLASSIFICATION
            print("[SENSOR] Menunggu deteksi IR1 & IR2...")
            
            try:
                # Timeout queue diset agak lama (misal 15 detik) untuk mengakomodasi
                # MIN_WINDOW (3s) + Waktu jalan conveyor
                jenis_benda = sensor.data_queue.get(timeout=15)
                
                print(f"!!! HASIL DETEKSI FINAL: {jenis_benda} !!!")

                # D. ARM 2: ACTION
                if jenis_benda == "METAL":
                    print("[ACTION] Mengambil LOGAM...")
                    r2.takeLogam()
                elif jenis_benda == "NON_METAL":
                    print("[ACTION] Mengambil NON-LOGAM...")
                    r2.takeNonLogam()
                
                # E. FIREBASE UPDATE
                if fb:
                    try:
                        fb.update_data(
                            non_metal_count=sensor.non_metal_count,
                            metal_count=sensor.metal_count
                        )
                        print(f"[DATA] Total Metal: {sensor.metal_count} | Total Non-Metal: {sensor.non_metal_count}")
                    except Exception as e:
                        print(f"[Firebase Error] {e}")

            except queue.Empty:
                print("[EMPTY] Sensor Timeout! Tidak ada barang dalam 15 detik.")
                # Lanjut ke siklus berikutnya meski error
            
            # Delay sedikit sebelum siklus berikutnya
            print("[CYCLE] Selesai. Menunggu siklus berikutnya...")
            time.sleep(1)

    except Exception as e:
        print(f"\n[FATAL ERROR] {e}")

    finally:
        print("\n[SHUTDOWN] Mematikan sistem aman...")
        if sensor: sensor.stop()
        if r1: r1.close()
        if r2: r2.close()
        print("Bye.")

if __name__ == "__main__":
    main()