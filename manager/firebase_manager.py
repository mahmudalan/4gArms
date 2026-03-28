import firebase_admin
from firebase_admin import credentials, db
import threading

class FirebaseManager:
    def __init__(self, cred_path, db_url):
        self.connected = False
        try:
            # Inisialisasi Firebase
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred, {
                'databaseURL': db_url
            })
            self.ref = db.reference('/') # Root database
            self.connected = True
            print("[FIREBASE] Terhubung ke Cloud!")
        except Exception as e:
            print(f"[FIREBASE] Gagal koneksi: {e}")
            self.connected = False

    def update_data(self, non_metal_count, metal_count):
        """
        Mengirim data ke Firebase.
        Menggunakan Threading agar robot tidak macet kalau internet lemot.
        """
        if not self.connected:
            return

        def task():
            try:
                # Update sesuai nama field yang kamu minta
                self.ref.update({
                    'dataIR1': non_metal_count, # IR1 untuk Non-Logam
                    'dataIR2': metal_count      # IR2 untuk Logam
                })
                # print("[FIREBASE] Data terkirim.") # Uncomment jika ingin log
            except Exception as e:
                print(f"[FIREBASE] Gagal kirim data: {e}")

        # Jalankan di background thread (Fire and Forget)
        t = threading.Thread(target=task)
        t.start()