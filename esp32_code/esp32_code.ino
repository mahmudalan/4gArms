#define IR1 18
#define IR2 19

// Variable state
bool lastIR1State = HIGH;
bool lastIR2State = HIGH;
unsigned long lastDebounceTime = 0;
unsigned long debounceDelay = 50; // 50ms debounce

void setup() {
  pinMode(IR1, INPUT_PULLUP); // LOW = Ada benda
  pinMode(IR2, INPUT_PULLUP);

  Serial.begin(115200);
  delay(1000);
  Serial.println("SENSOR_READY");
}

void loop() {
  int currentIR1 = digitalRead(IR1);
  int currentIR2 = digitalRead(IR2);

  // --- LOGIKA IR 1 ---
  // Deteksi Falling Edge (HIGH ke LOW) = Benda Terdeteksi
  if (lastIR1State == HIGH && currentIR1 == LOW) {
    Serial.println("IR1_DETECTED");
    delay(50); // Simple hardware debounce
  }
  lastIR1State = currentIR1;

  // --- LOGIKA IR 2 ---
  if (lastIR2State == HIGH && currentIR2 == LOW) {
    Serial.println("IR2_DETECTED");
    delay(50);
  }
  lastIR2State = currentIR2;
}