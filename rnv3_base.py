import serial
import time

class RNV3Base:
    """
    Class dasar untuk menangani komunikasi serial robot.
    """
    def __init__(self, name, port, baudrate=115200):
        self.name = name
        self.port = port
        self.ser = None
        print(f"[{self.name}] Menghubungkan ke {port}...")

        # Inisialisasi Serial
        self.ser = serial.Serial(port, baudrate, timeout=1)
        time.sleep(2) 

        if not self.ser.is_open:
            raise Exception(f"Port {port} gagal dibuka!")

        print(f"[{self.name}] Terhubung! Homing (G28)...")
        self.send_command("G28")

    def send_command(self, cmd, timeout=30):
        if self.ser and self.ser.is_open:
            # Opsional: Flush buffer sebelum kirim command baru agar "ok" dari command sebelumnya tidak terbaca
            self.ser.reset_input_buffer()
            
            full_cmd = (cmd + '\r').encode('utf-8')
            self.ser.write(full_cmd)
            self._tunggu_selesai(timeout)

    def _tunggu_selesai(self, timeout):
        start_time = time.time()
        while True:
            try:
                # Cek Timeout
                if (time.time() - start_time) > timeout:
                    print(f"[{self.name}] WARNING: Command TIMEOUT ({timeout}s)! Melanjutkan...")
                    break

                if self.ser.in_waiting:
                    line = self.ser.readline().decode("utf-8", errors='ignore').strip()
                    if "ok" in line.lower():
                        break
                else:
                    time.sleep(0.01) # Sleep kecil untuk tidak blocking CPU

            except Exception as e:
                print(f"[{self.name}] EXCEPTION saat menunggu: {e}")
                break

    def matikan_motor(self):
        if self.ser and self.ser.is_open:
            self.send_command("M18")

    def close(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            print(f"[{self.name}] Koneksi ditutup.")