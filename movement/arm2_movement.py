from rnv3_base import RNV3Base

class RobotStorage(RNV3Base):
    # Ambil dan Letakkan Benda Non Logam
    def takeNonLogam(self):
        print(f"\n[ARM 2] >> ACTION: Mengambil NON-LOGAM...")
        gerakan = [
            "G0 X0.00 Y216.90 Z138.00 E0.00 F80.00", # Point: 1
            "G0 X0.00 Y216.90 Z138.00 E190.00 F80.00", # Point: 2
            "G0 X0.00 Y250.00 Z138.00 E190.00 F80.00", # Point: 3
            "G0 X0.00 Y265.00 Z138.00 E190.00 F30.00", # Point: 4
            "G0 X0.00 Y265.00 Z85.00 E190.00 F30.00", # Point: 5
            "M6", # Point: 6
            "M207", # Point: 7
            "G0 X0.00 Y265.00 Z138.00 E190.00 F80.00", # Point: 8
            "G0 X-250.00 Y110.00 Z138.00 E330.00 F80.00", # Point: 9
            "G0 X-250.00 Y110.00 Z50.00 E330.00 F80.00", # Point: 10
            "M7", # Point: 11
            "M206", # Point: 12
            "G0 X0.00 Y216.90 Z138.00 E0.00 F80.00", # Point: 13
        ]
        for cmd in gerakan:
            self.send_command(cmd)
        print(f"[ARM 2] >> Selesai.")


    # Ambil dan Letakkan Benda Logam
    def takeLogam(self):
        print(f"\n[ARM 2] >> ACTION: Mengambil LOGAM...")
        gerakan = [
            "G0 X0.00 Y216.90 Z138.00 E0.00 F80.00", # Point: 1
            "G0 X-30.00 Y270.00 Z138.00 E331.00 F80.00", # Point: 2
            "G0 X-30.00 Y270.00 Z90.00 E331.00 F30.00", # Point: 3
            "M6", # Point: 4
            "M207", # Point: 5
            "G0 X-30.00 Y270.00 Z138.00 E331.00 F80.00", # Point: 6
            "G0 X-250.00 Y30.00 Z138.00 E331.00 F80.00", # Point: 7
            "G0 X-250.00 Y30.00 Z50.00 E331.00 F80.00", # Point: 8
            "M7", # Point: 9
            "M206", # Point: 10
            "G0 X0.00 Y216.90 Z138.00 E0.00 F80.00", # Point: 11
        ]
        for cmd in gerakan:
            self.send_command(cmd)
        print(f"[ARM 2] >> Selesai.")