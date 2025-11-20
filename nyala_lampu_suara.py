import network
import socket
from machine import Pin

# Setup LED di GPIO 2
led = Pin(2, Pin.OUT)

# Jalankan sebagai Access Point (bisa juga ganti ke WiFi client)
ap = network.WLAN(network.AP_IF)
ap.active(True)
ap.config(essid="ESP32-VoiceLamp", password="12345678")

print("Access Point aktif")
print(ap.ifconfig())

# Halaman web dengan JavaScript Voice Recognition
html = """<!DOCTYPE html>
<html>
<head>
  <title>Kontrol Lampu Suara</title>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body {font-family: Arial; text-align:center; margin-top:50px;}
    button {font-size:20px; padding:10px 20px; margin:10px;}
    #status {font-weight:bold;}
  </style>
</head>
<body>
  <h2>Kontrol Lampu dengan Suara 🔊</h2>
  <p>Katakan: <b>"nyalakan lampu"</b> atau <b>"matikan lampu"</b></p>
  <button onclick="startRecognition()">🎤 Mulai Bicara</button>
  <p id="result"></p>
  <p>Status Lampu: <span id="status">Tidak diketahui</span></p>

  <script>
    function startRecognition() {
      var recognition = new(window.SpeechRecognition || window.webkitSpeechRecognition)();
      recognition.lang = 'id-ID';
      recognition.start();

      recognition.onresult = function(event) {
        var text = event.results[0][0].transcript.toLowerCase();
        document.getElementById('result').innerHTML = 'Anda berkata: <b>' + text + '</b>';
        if (text.includes('nyalakan lampu')) {
          fetch('/led/on');
          document.getElementById('status').innerText = 'Lampu Menyala';
        } else if (text.includes('matikan lampu')) {
          fetch('/led/off');
          document.getElementById('status').innerText = 'Lampu Mati';
        }
      };
    }
  </script>
</body>
</html>
"""

# Web server
addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
s = socket.socket()
s.bind(addr)
s.listen(1)
print("Web server siap diakses di:", addr)

while True:
    conn, addr = s.accept()
    print('Koneksi dari', addr)
    request = conn.recv(1024).decode()
    print(request)

    if '/led/on' in request:
        led.on()
    elif '/led/off' in request:
        led.off()

    response = html
    conn.send('HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n')
    conn.sendall(response)
    conn.close()
