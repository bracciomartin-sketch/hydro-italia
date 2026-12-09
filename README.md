# HydroItalia: automated hydroponics rack

HydroItalia automates a three-floor hydroponic rack for microgreens, herbs and lettuce. Each rack has an ESP32 running MicroPython. It switches the grow lights, water valves, fans and pump of every floor according to the growth plan of the plant on that floor. You run everything from a Flask web app: create an account, link your rack, choose a plant for each floor, start or pause cycles, toggle relays by hand and view sensor graphs.

The ESP32 and the web app talk to each other over MQTT.

This is the "Roosendael" version (September 2024). It is the most complete version of the project and grew out of the earlier "Bologne" and "HydroItalia" versions.

```
 ┌─────────────────────────┐        MQTT         ┌──────────────────────────┐
 │  Web app (Flask)        │ ◄─────────────────► │  ESP32 (MicroPython)     │
 │  - users & login        │   <esp_id>/command  │  - 3 floors × (LED,      │
 │  - racks / floors       │   <esp_id>/response │    valve, fan + PWM)     │
 │  - plant growth plans   │   <esp_id>/message  │  - shared water pump     │
 │  - graphs               │                     │  - DS1307 real-time clock│
 │  SQLite database        │                     │  - DHT11, DS18B20, TDS,  │
 └─────────────────────────┘                     │    pH sensors            │
                                                 └──────────────────────────┘
```

## Repository layout

```
esp32/                  MicroPython code, copied onto the ESP32
  main.py               Wi-Fi + MQTT connection, message handling, main loop
  hydrobot.py           Microgreens rack + FloorMicrogreens: pins, relays, growth-cycle timing
  relay.py              Relay classes (LED, Vanne/valve, Ventilator with PWM, Pompe/pump)
  ds1307.py             DS1307 RTC driver (mcauser/micropython-tinyrtc-i2c)
  umqtt/simple.py       MicroPython MQTT client library
  config.example.py     Template for your Wi-Fi / MQTT settings → copy to config.py

webapp/                 Flask web application
  main.py               Routes, Socket.IO, MQTT handlers
  hydrodb.py            SQLite access layer
  dbqueries.py          Larger SQL queries (plant growth-stage data)
  templates/, static/   HTML pages and CSS
  database/init.sql     Database schema + plant reference data (no user data)
  database/init_db.py   Creates HydroponicsDB.db from init.sql
  .env.example          Template for secrets → copy to .env
  requirements.txt
```

## Hardware (ESP32 pin map)

| Function | Floor 1 | Floor 2 | Floor 3 |
|---|---|---|---|
| LED relay | 32 | 5 | 4 |
| Valve relay | 19 | 17 | 0 |
| Fan relay | 18 | 16 | 2 |
| Fan PWM | 26 | 27 | 14 |

| Shared | Pin |
|---|---|
| Water pump relay | 15 |
| DHT11 (air temperature/humidity) | 33 |
| DS18B20 (water temperature) | 25 |
| TDS sensor (analog) | 34 |
| pH sensor (analog) | 39 |
| DS1307 RTC (I2C) | SCL 22, SDA 21 |

The relays are **active-low**: writing `0` turns a relay on.

## Setup

### 1. Web app

```bash
cd webapp
python -m venv .venv
.venv\Scripts\activate            # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env            # Linux/macOS: cp .env.example .env  → then edit it
python database/init_db.py        # creates database/HydroponicsDB.db
python main.py
```

Then open http://127.0.0.1:5000, sign up and log in.

### 2. ESP32

1. Flash MicroPython onto the ESP32.
2. Copy `esp32/config.example.py` to `esp32/config.py` and fill in your Wi-Fi network, a unique `ESP_NAME` and the MQTT broker. Use the same broker as the web app.
3. Upload everything in `esp32/`, including the `umqtt/` folder and `config.py`, to the board with Thonny, mpremote or Pymakr.
4. Set the DS1307 clock once. The growth cycles are timed from it.
5. Reset the board. It connects to Wi-Fi and the broker, then waits for the web app.

### 3. Link the rack

On the **Clients** page, click **Add client**. Enter the ESP's `ESP_NAME` as the ESP ID, give the rack a name and pick the hydroponic method. The web app and the ESP then complete a handshake (described below). When it finishes, the rack shows as connected and you can assign a plant to each floor.

## MQTT protocol

All topics start with the ESP ID. Payloads are JSON.

| Topic | Direction | Messages |
|---|---|---|
| `<id>/command/connection` | web → ESP | `{"action":"new", "espid", "userid", "hydromethode"}`, then `{"action":"init","message":"OK"}` |
| `<id>/response/connection` | ESP → web | `{"action":"new","message":"OK"}`, `{"action":"init","message":"OK"}`, `{"action":"ping"}` |
| `<id>/command/system` | web → ESP | `{"action":"plant", "floorlevel", "plant", "plantdata", "cyclestart", "starttime", "endcycle", "endtotalcycles"}`; `{"action":"start" / "pause" / "reset", "floorlevel"}` |
| `<id>/command/relay` | web → ESP | `{"action":"toggle" / "on" / "off", "relay":"led" / "ventilator" / "electro", "floorlevel"}` |
| `<id>/message/info` | ESP → web | `{"action":"sensor", "airt", "airhumi", "watert", "ph", "ec", "tds", "time_captured"}` |

**Connection handshake**

1. The web app sends `new` and the ESP replies `new OK`.
2. The web app sends `init` and the ESP replies `init OK`.
3. The web app marks the ESP as connected and subscribes to its topics.

**Floor states**

Each floor goes through `off → ready → running ⇄ pause`.

- A floor is `ready` once it has received its plant data.
- It switches to `running` when the RTC reaches the start time.
- At each stage's end time it moves on to the next growth stage: seedling → vegetative → flowering → fruiting.

## Database

`database/init.sql` contains the full schema and the plant reference data. That covers the plant types and the per-stage growth targets: temperature, humidity, pH, EC/TDS, watering and air-pump frequency, and LED schedule. The plants included are basil, coriander, iceberg lettuce and china rose radish.

No user accounts or sensor readings are included. Your real `HydroponicsDB.db` is ignored by git.

## Configuration and secrets

Nothing sensitive is committed. Fill in these local files yourself:

- `esp32/config.py`: Wi-Fi SSID and password, ESP ID, MQTT broker
- `webapp/.env`: Flask secret key, MQTT broker and credentials, optional database path

Both files are listed in `.gitignore`.

## Status and known issues

This is a working prototype, not a finished product.

- **Sensor values are placeholders.** `Microgreens.getSensorData()` returns fixed demo values, and the calls to `sendSensorData()` are commented out in the main loop. The sensors are set up but not read yet.
- **Security:** passwords are stored in plain text, and the SQL queries in `hydrodb.py` are built with f-strings, which allows SQL injection. Hash the passwords and use parameterised queries before exposing the app to the internet. The account page also shows the stored password.
- **Public test broker:** `test.mosquitto.org` is public. Anyone can read or send commands on these topics. Use a private broker with a username and password for real use.
- **Cycle timing:**
  - `verifyEndCycle()` compares the current minute with the end *hour* (`nowminute == endcyclehour`).
  - The month rollover in `changeNextCycle()` ignores leap years.
- **Relays:** in `main.py`, `floor.floorstate == ("off" or "pause")` only checks for `"off"`.
- **Plant data:** `getPlantData()` maps the `*_bot` / `*_top` database columns onto `*_C` / `*_tol` keys, and the keys come out shifted by one column.

## Project history

| Period | Version |
|---|---|
| 2022–2023 | First experiments: HydroToy, Hydroponics_V1, drip system with a Raspberry Pi interface |
| Dec 2023 – Jan 2024 | HydroItalia: ESP32 and Raspberry Pi GUI with a database |
| May 2024 | ToyHydroponie: microgreen controller, GUI33 |
| Aug–Sep 2024 | Hydroponie Bologne: Flask web app and ESP clients |
| **Sep 2024** | **Hydroponie Roosendael (this repository):** multi-floor control, relays, RTC-timed growth cycles |
