import serial
import time
import threading
import queue

class SensorThread(threading.Thread):
    def __init__(self, port, baudrate=115200):
        super().__init__()
        self.port = port
        self.baud = baudrate
        self.running = True
        self.ser = None
        
        # Queue: Tempat hasil akhir ("METAL" / "NON_METAL") disimpan
        self.data_queue = queue.Queue() 
        
        # --- KONFIGURASI TIMER (PENTING) ---
        # Waktu MINIMUM agar IR2 dianggap valid (untuk filter noise)
        self.MIN_WINDOW = 3.0  
        # Waktu MAKSIMUM benda jalan dari IR1 ke IR2 (Timeout jika macet/non-metal)
        self.TIMEOUT_WINDOW = 5.0  

        # Waktu MINIMUM dari barang diletakkan arm1 ke IR1 (untuk filter noise awal)
        self.IR1_MIN_WINDOW = 5.5
        self.last_item_placed_time = 0.0

        # Logika State Machine
        self.state = "IDLE"
        self.timer_start = 0.0
        self.monitoring_active = False
        
        # Counter Lokal
        self.metal_count = 0
        self.non_metal_count = 0

    def connect(self):
        print(f"[SENSOR] Menghubungkan ke {self.port}...")
        try:
            self.ser = serial.Serial(self.port, self.baud, timeout=0.1)
            time.sleep(2)
            # Flush sisa data sampah saat connect
            self.ser.reset_input_buffer()
            print("[SENSOR] Terhubung & Siap!")
            return True
        except Exception as e:
            print(f"[SENSOR] Error: {e}")
            return False

    def run(self):
        while self.running:
            if self.ser and self.ser.is_open:
                try:
                    if self.ser.in_waiting:
                        raw = self.ser.readline().decode(errors="ignore").strip()
                        if raw:
                            self.process_logic(raw)
                    
                    # Cek Timeout secara terus menerus jika sedang monitoring
                    self.check_timeout()
                    
                except Exception as e:
                    print(f"[SENSOR ERROR] {e}")
            
            time.sleep(0.01) # Sleep kecil agar CPU tidak 100%

    def notify_item_placed(self):
        """Dipanggil oleh main program saat arm1 selesai meletakkan barang"""
        self.last_item_placed_time = time.time()
        self.state = "IDLE"
        self.monitoring_active = True

    def process_logic(self, data):
        if not self.monitoring_active:
            return

        # 1. Jika IR1 Terdeteksi -> Mulai Timer (Benda masuk conveyor)
        if data == "IR1_DETECTED":
            if self.state == "IDLE":
                # --- FILTER NOISE IR1 ---
                if self.last_item_placed_time > 0:
                    elapsed_since_placed = time.time() - self.last_item_placed_time
                    if elapsed_since_placed < self.IR1_MIN_WINDOW:
                        print(f"[SENSOR FILTER] IR1 Triggered terlalu cepat ({elapsed_since_placed:.2f}s sejak barang diletakkan). Diabaikan (Noise).")
                        return

                print(f"[SENSOR] IR1 Terdeteksi -> Monitoring dimulai (Min {self.MIN_WINDOW}s, Max {self.TIMEOUT_WINDOW}s)...")
                self.state = "MONITORING"
                self.timer_start = time.time()
                self.last_item_placed_time = 0.0 # Reset agar tidak terpakai ganda
            else:
                # Jika ada trigger IR1 lagi saat masih monitoring, abaikan
                pass

        # 2. Jika IR2 Terdeteksi -> Cek Validasi Waktu
        elif data == "IR2_DETECTED":
            if self.state == "MONITORING":
                elapsed = time.time() - self.timer_start
                
                # --- FILTER NOISE DISINI ---
                if elapsed < self.MIN_WINDOW:
                    # Jika terdeteksi terlalu cepat (kurang dari 3 detik), anggap NOISE
                    print(f"[SENSOR FILTER] IR2 Triggered terlalu cepat ({elapsed:.2f}s). Diabaikan (Noise).")
                    # Kita TIDAK merubah state, tetap MONITORING menunggu sinyal asli
                    return 

                # Jika waktu sudah valid (> 3 detik)
                print(f"[SENSOR] IR2 Terdeteksi Valid dalam {elapsed:.2f}s -> LOGAM!")
                self.metal_count += 1
                self.data_queue.put("METAL")
                self.state = "IDLE" # Reset ke idle, siap benda berikutnya
                self.monitoring_active = False
            else:
                print("[SENSOR WARNING] IR2 Triggered tanpa IR1 (Noise saat IDLE)")

    def check_timeout(self):
        if not self.monitoring_active:
            return

        # 3. Cek apakah waktu habis (Benda berhenti di IR1 / Tidak sampai IR2 / Non-Metal)
        if self.state == "MONITORING":
            elapsed = time.time() - self.timer_start
            if elapsed > self.TIMEOUT_WINDOW:
                print(f"[SENSOR] Timeout {self.TIMEOUT_WINDOW}s (Tidak sampai IR2) -> NON-LOGAM!")
                self.non_metal_count += 1
                self.data_queue.put("NON_METAL")
                self.state = "IDLE"
                self.monitoring_active = False

    def disable_monitoring(self):
        self.monitoring_active = False
        self.state = "IDLE"

    def reset_queue(self):
        """Membersihkan antrian data lama"""
        with self.data_queue.mutex:
            self.data_queue.queue.clear()

    def stop(self):
        self.running = False
        if self.ser:
            self.ser.close()