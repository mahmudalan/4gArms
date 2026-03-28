from rnv3_base import RNV3Base

class RobotFeeder(RNV3Base):
    def pickAndPut(self):
        print(f"\n[ARM 1] >> Memindahkan barang ke conveyor...")
        
        gerakan = [
            "G0 X0.00 Y216.90 Z138.00 E50.00 F80.00", # Point: 1
            "G0 X-225.00 Y50.00 Z138.00 E50.00 F80.00", # Point: 2
            "G0 X-225.00 Y50.00 Z-10.00 E50.00 F30.00", # Point: 3
            "M6", # Point: 4
            "M207", # Point: 5
            "G0 X-225.00 Y50.00 Z138.00 E50.00 F80.00", # Point: 6
            "G0 X3.00 Y216.90 Z138.00 E50.00 F80.00", # Point: 7
            "G0 X3.00 Y275.00 Z138.00 E50.00 F80.00", # Point: 8
            "G0 X3.00 Y275.00 Z50.00 E50.00 F30.00", # Point: 9
            "M7", # Point: 10
            "M206", # Point: 11
            "G0 X0.00 Y216.90 Z138.00 E50.00 F80.00", # Point: 12
        ]

        for cmd in gerakan:
            self.send_command(cmd)
        print(f"[ARM 1] >> Selesai Taruh.")