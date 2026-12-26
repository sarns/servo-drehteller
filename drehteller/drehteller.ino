// Foto-Drehteller: ESP32 DevKit + TMC2209 + NEMA 17 + Drehgeber + Kameraauslösung
// Board in der Arduino IDE: "ESP32 Dev Module". Keine Bibliotheken nötig.
// Noch nicht auf echter Hardware getestet.
//
// Bedienung:
//   Drehen         Teller von Hand ausrichten
//   Kurz drücken   Fotorunde starten, noch einmal drücken bricht ab
//   Lang drücken   langsame Drehung für Videos, Drücken stoppt,
//                  sonst Schluss nach VIDEO_MAX_MINUTEN

// ---------- Einstellungen ----------
const int   FOTOS_PRO_RUNDE   = 36;    // 36 Fotos = alle 10 Grad
const int   BERUHIGEN_MS      = 700;   // warten, bis nichts mehr wackelt
const int   FOKUS_MS          = 400;   // Autofokus vor dem Auslösen
const int   AUSLOESEN_MS      = 200;   // so lange wird der Auslöser gedrückt
const int   NACH_FOTO_MS      = 1000;  // länger als die Belichtungszeit wählen
const float FOTO_GRAD_PRO_S   = 30.0;  // Tempo zwischen zwei Fotos
const float VIDEO_GRAD_PRO_S  = 12.0;  // 12 = eine Runde in 30 Sekunden
const unsigned long VIDEO_MAX_MINUTEN = 10;  // danach stoppt der Motor, damit er nicht heiß wird
const float RAMPE_GRAD_PRO_S2 = 40.0;  // sanft anfahren, damit nichts umfällt
const float GRAD_PRO_RASTE    = 2.0;   // Handverstellung je Raste

// ---------- Anschlüsse (wie in der Bauanleitung) ----------
const int PIN_STEP = 26, PIN_DIR = 25, PIN_EN = 27;
const int PIN_AUSLOESER = 18, PIN_FOKUS = 19;
const int PIN_CLK = 32, PIN_DT = 33, PIN_SW = 14;

// Motor mit 200 Vollschritten, Treiber auf 1/16 (MS1 und MS2 an 3V3)
const long  SCHRITTE_PRO_RUNDE = 200L * 16L;
const float SCHRITTE_PRO_GRAD  = SCHRITTE_PRO_RUNDE / 360.0;

const float START_TEMPO = 20.0;        // Schritte pro Sekunde beim Anfahren

bool letzterClk = HIGH;

void motorAn(bool an) {
  digitalWrite(PIN_EN, an ? LOW : HIGH);   // EN ist bei LOW aktiv
  if (an) delay(5);
}

bool tasterUnten() { return digitalRead(PIN_SW) == LOW; }

void warteBisLosgelassen() {
  while (tasterUnten()) delay(5);
  delay(40);                               // Prellen abwarten
}

void einSchritt() {
  digitalWrite(PIN_STEP, HIGH);
  delayMicroseconds(4);
  digitalWrite(PIN_STEP, LOW);
}

// Wartet, liefert aber sofort true, wenn der Taster gedrückt wird
bool warteOderAbbruch(unsigned long ms) {
  unsigned long start = millis();
  while (millis() - start < ms) {
    if (tasterUnten()) return true;
    delay(2);
  }
  return false;
}

// Fährt eine Zahl von Schritten mit Rampe. Liefert true bei Abbruch.
bool fahre(long schritte, float gradProS, bool abbrechbar) {
  digitalWrite(PIN_DIR, schritte >= 0 ? HIGH : LOW);
  delayMicroseconds(20);
  long gesamt = labs(schritte);
  float vMax = gradProS * SCHRITTE_PRO_GRAD;
  float a = RAMPE_GRAD_PRO_S2 * SCHRITTE_PRO_GRAD;
  unsigned long naechster = micros();
  for (long i = 0; i < gesamt; i++) {
    if (abbrechbar && tasterUnten()) return true;
    long bisRand = min(i, gesamt - 1 - i);
    float v = min(vMax, sqrtf(START_TEMPO * START_TEMPO + 2.0f * a * bisRand));
    einSchritt();
    naechster += (unsigned long)(1000000.0f / v);
    while ((long)(micros() - naechster) < 0) { }
    if ((i & 255) == 255) yield();
  }
  return false;
}

void foto() {
  digitalWrite(PIN_FOKUS, HIGH);
  delay(FOKUS_MS);
  digitalWrite(PIN_AUSLOESER, HIGH);
  delay(AUSLOESEN_MS);
  digitalWrite(PIN_AUSLOESER, LOW);
  digitalWrite(PIN_FOKUS, LOW);
}

void fotorunde() {
  Serial.println("Fotorunde startet");
  motorAn(true);
  long position = 0;
  for (int i = 0; i < FOTOS_PRO_RUNDE; i++) {
    if (warteOderAbbruch(BERUHIGEN_MS)) break;
    foto();
    Serial.printf("Foto %d von %d\n", i + 1, FOTOS_PRO_RUNDE);
    if (warteOderAbbruch(NACH_FOTO_MS)) break;
    // Ziel immer vom Start aus rechnen, so summieren sich keine Rundungsfehler
    long ziel = lroundf((float)(i + 1) * SCHRITTE_PRO_RUNDE / FOTOS_PRO_RUNDE);
    if (fahre(ziel - position, FOTO_GRAD_PRO_S, true)) break;
    position = ziel;
  }
  warteBisLosgelassen();
  motorAn(false);                          // Motor bleibt in Pausen kühl
  Serial.println("Fotorunde beendet");
}

void videodrehung() {
  Serial.println("Videodrehung, Taster stoppt");
  motorAn(true);
  digitalWrite(PIN_DIR, HIGH);
  delayMicroseconds(20);
  float vMax = VIDEO_GRAD_PRO_S * SCHRITTE_PRO_GRAD;
  float a = RAMPE_GRAD_PRO_S2 * SCHRITTE_PRO_GRAD;
  float v = START_TEMPO;
  bool bremsen = false;
  unsigned long beginn = millis();
  unsigned long naechster = micros();
  while (true) {
    if (tasterUnten() || millis() - beginn >= VIDEO_MAX_MINUTEN * 60000UL) bremsen = true;
    v = bremsen ? v - a / v : min(vMax, v + a / v);
    if (bremsen && v <= START_TEMPO) break;
    einSchritt();
    naechster += (unsigned long)(1000000.0f / v);
    while ((long)(micros() - naechster) < 0) { }
    yield();
  }
  warteBisLosgelassen();
  motorAn(false);
}

void setup() {
  digitalWrite(PIN_EN, HIGH);              // Motor zuerst stromlos
  pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, HIGH);
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_AUSLOESER, OUTPUT);
  pinMode(PIN_FOKUS, OUTPUT);
  digitalWrite(PIN_AUSLOESER, LOW);
  digitalWrite(PIN_FOKUS, LOW);
  pinMode(PIN_CLK, INPUT_PULLUP);
  pinMode(PIN_DT, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  Serial.begin(115200);
  letzterClk = digitalRead(PIN_CLK);
  Serial.println("Drehteller bereit");
}

unsigned long letzteBewegung = 0;
bool haelt = false;

void loop() {
  // Drehgeber: je Raste ein kleines Stück drehen
  bool clk = digitalRead(PIN_CLK);
  if (clk != letzterClk) {
    delay(1);                              // Prellen
    clk = digitalRead(PIN_CLK);
    if (clk != letzterClk) {
      letzterClk = clk;
      if (clk == LOW) {
        int richtung = digitalRead(PIN_DT) == HIGH ? 1 : -1;
        if (!haelt) { motorAn(true); haelt = true; }
        fahre(richtung * lroundf(GRAD_PRO_RASTE * SCHRITTE_PRO_GRAD), FOTO_GRAD_PRO_S, false);
        letzteBewegung = millis();
      }
    }
  }
  if (haelt && millis() - letzteBewegung > 3000) { motorAn(false); haelt = false; }

  // Taster: kurz = Fotorunde, lang = Videodrehung
  if (tasterUnten()) {
    delay(30);
    if (tasterUnten()) {
      unsigned long start = millis();
      while (tasterUnten() && millis() - start < 1000) delay(5);
      bool lang = tasterUnten();
      warteBisLosgelassen();
      haelt = false;
      if (lang) videodrehung(); else fotorunde();
      letzterClk = digitalRead(PIN_CLK);
    }
  }
}
