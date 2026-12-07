<!-- credits:start -->
> **Credits & license.** Port and maintenance by [JackStar6677-1](https://github.com/JackStar6677-1) and [DrakesCraft Labs](https://github.com/SlimefunNewHorizons). Original authors: original work by [JackStar6677-1](https://github.com/JackStar6677-1). Upstream license: **no LICENSE file detected, see the org policy** (see [LICENSE](LICENSE)). Details: [docs/UPSTREAM_ATTRIBUTION.md](docs/UPSTREAM_ATTRIBUTION.md) · Policy: [Rights & Attribution](https://github.com/SlimefunNewHorizons/.github/blob/main/RIGHTS_AND_ATTRIBUTION.md). Independent community project, not affiliated with or endorsed by the original authors or the official Slimefun team.
>
> **Créditos y licencia.** Port y mantenimiento por [JackStar6677-1](https://github.com/JackStar6677-1) y [DrakesCraft Labs](https://github.com/SlimefunNewHorizons). Autores originales: obra original de [JackStar6677-1](https://github.com/JackStar6677-1). Licencia original: **sin archivo LICENSE detectado, ver la política de la organización**. Detalle en [docs/UPSTREAM_ATTRIBUTION.md](docs/UPSTREAM_ATTRIBUTION.md).
<!-- credits:end -->

<div align="center">

![SAORI Tactical Defense Banner](assets/banner.svg)

# SAORI TACTICAL
### SOVEREIGN EMERGENCY RESPONSE, RF SPECTRUM & OFF-GRID SURVIVAL OPERATING SYSTEM

**[AIR-GAPPED DEFENSE GRADE]** &bull; **[ZERO-VRAM HOGGING]** &bull; **[P2P MESH STORE-AND-FORWARD]** &bull; **[100% OFFLINE]**

</div>

---

## 1. EXECUTIVE SUMMARY & OPERATING DOCTRINE

SAORI TACTICAL is a sovereign local intelligence station designed to operate in catastrophic civilian infrastructure failure scenarios:
* Total electrical blackout and prolonged public grid outage.
* WAN connectivity failure, fiber-optic collapse, and cellular tower loss.
* Geographic isolation and tactical RF telecommunications needs (VHF/UHF, HF, Morse, APRS).
* Continuous operation on contingency power sources (deep-cycle batteries, unregulated solar panels, or idling vehicle alternators).

The system runs locally accelerated by GPU (NVIDIA RTX 4060 8GB / CUDA) or x86_64 / ARM64 CPU, enforcing a strict **Zero-VRAM Hogging Policy** to prevent thermal throttling and parasitic power draw.

---

## 2. SYSTEM ARCHITECTURE

```
+-----------------------------------------------------------------------------+
|                          SAORI TACTICAL SYSTEM CORE                         |
+-----------------------------------------------------------------------------+
|                                                                             |
|  [NETWORK SENTINEL]          [HARDWARE & PC MODULE]       [ANDROID BRIDGE]  |
|  Multi-Interface Failover    Battery / UPS Monitoring     ADB Sensors       |
|  Ethernet / Wi-Fi / Tether   CPU / RAM / VRAM Telemetry   RSRP Signal dBm   |
|                                                                             |
|  [TACTICAL VAULT & GRAPH]    [FIELD ENGINEERING WIKI]     [RF/MORSE STUDIO] |
|  MARCH Trauma Protocols      13 Construction Blueprints   Auto Translation  |
|  Zero-Token Graph (<5ms)     Filters / Antennas / Power   44.1kHz WAV Audio |
|                                                                             |
|  [MULTI-MODEL FLEET]         [ZERO-VRAM CONTROLLER]       [P2P MESH NETWORK]|
|  Llama 3.2 3B (Tactical)     keep_alive: 1m               UDP Broadcast     |
|  Qwen 2.5 Coder (SRE/Win)    Immediate 0 MB auto-purge    Store-and-Forward |
|  DeepSeek R1 (Analyst)       Full unload on exit          SITREP Mailbox    |
|                                                                             |
+-----------------------------------------------------------------------------+
```

---

## 3. LOCAL MULTI-MODEL FLEET & ZERO-VRAM POLICY

Unlike monolithic setups, SAORI TACTICAL splits contingency problem-solving across three local AI roles:

| Tactical Role | Model Identifier | Parameters | Official Model Link | Operational Purpose |
| :--- | :--- | :---: | :--- | :--- |
| **TACTICAL** | `llama3.2:3b` | 3.21B | [Llama 3.2 3B on Ollama](https://ollama.com/library/llama3.2:3b) | MARCH military triage, trauma medicine, water purification, disaster protocols, and radio frequencies. |
| **CODER** | `qwen2.5-coder:3b` | 3.09B | [Qwen 2.5 Coder 3B on Ollama](https://ollama.com/library/qwen2.5-coder:3b) | Windows systems engineering, PowerShell/Python scripting, hardware diagnostics, and offline network repair. |
| **ANALYST** | `deepseek-r1:1.5b` | 1.78B | [DeepSeek R1 1.5B on Ollama](https://ollama.com/library/deepseek-r1:1.5b) | Deductive reasoning, complex problem breakdown, and critical contingency planning. |
| **ERGO-MXFP4** | `Amazon-FMR/Ergo` (~626 GB) | 1.1T MoE (55B active) | [Amazon-FMR/Ergo (MXFP4)](https://huggingface.co/Amazon-FMR/Ergo) | Local vLLM / SGLang / llama.cpp (`127.0.0.1:8000`) or Ollama 4-bit tier (never auto-downloaded). |
| **ERGO-MXFP8** | `Amazon-FMR/Ergo-mxfp8` (~1.17 TB) | 1.1T MoE (55B active) | [Amazon-FMR/Ergo-mxfp8](https://huggingface.co/Amazon-FMR/Ergo-mxfp8) | Local vLLM / SGLang 8-bit tier for multi-GPU / high-RAM hosts (never auto-downloaded). |
| **ERGO-BF16** | `Amazon-FMR/Ergo-bf16` (~2.22 TB) | 1.1T MoE (55B active) | [Amazon-FMR/Ergo-bf16](https://huggingface.co/Amazon-FMR/Ergo-bf16) | Local full-precision BF16 tier for datacenter / cluster hosts (never auto-downloaded). |

### Zero-VRAM Hogging Doctrine
1. **On-Demand Inference**: Models are loaded into GPU VRAM only at the moment the operator issues a query.
2. **Auto-Unload (`keep_alive: 1m`)**: Every inference call instructs the runtime to automatically unload the model from video memory after 60 seconds of inactivity.
3. **Immediate Forced Purge (0 MB)**: The `unload` command forces Ollama to immediately purge the GPU, guaranteeing **0 MB of resident VRAM**.
4. **Clean Shutdown**: When exiting the interactive console with `q`, SAORI Tactical runs a full purge before terminating.

> **NOTE ON SEQUENTIAL LAYER OFFLOADING (AIRLLM):**  
> AirLLM can run 70B models by streaming layers from an NVMe SSD to the GPU, but only achieves **~0.5 tokens/second** while keeping CPU, PCIe bus, and disk at 100% continuous load. In a contingency running on battery reserve or a generator, a quantized 3B model directly in VRAM generates **70+ tokens/second** in 2 seconds and lets the GPU idle, maximizing efficiency per Watt.

---

## 4. INSTALLATION & AUTOMATED DEPLOYMENT

### Minimum Hardware Requirements
* **CPU**: Multi-core x86_64 (Intel Core i5/i7/i9 or AMD Ryzen) or ARM64.
* **RAM**: 8 GB minimum (16 GB recommended).
* **GPU**: CUDA-capable NVIDIA GPU (Recommended: RTX 3060/4060 8GB or higher) or CPU inference.
* **Storage**: 10 GB free SSD space.
* **Operating System**: Windows 10/11, Linux (Ubuntu/Debian), or Android Termux.

### Windows Deployment (Automated)
Run the installer script from a standard-permission terminal:
```cmd
install.bat
```
The installer sequentially performs:
1. Python 3.10+ environment check.
2. Dependency installation from `requirements.txt`.
3. Ollama engine check (automatic installation if missing).
4. Automated download of the Multi-Model Fleet (`llama3.2:3b`, `qwen2.5-coder:3b`, `deepseek-r1:1.5b`).
5. Initial VRAM purge (0 MB resident).

### Linux / macOS / Android Termux Deployment (Automated)
```bash
chmod +x install.sh
./install.sh
```

---

## 5. OPERATIONAL MODULES

### A. RF Spectrum, Morse & Phonetic Studio (`radio/`)
* **Automatic Bidirectional Translator**: Detects plain text or Morse code and converts simultaneously with ICAO / NATO phonetic spelling.
* **Audio Synthesis & Export**: 700 Hz sine-wave synthesizer with standard 16-bit 44.1 kHz PCM WAV export for radio transmission.
* **Preconfigured Emergency Frequencies**:
  * National Fire Department (Bomberos): `155.000 VHF FM`
  * National Emergency Network (RNE): `154.570 VHF FM`
  * SENAPRED National: `7.150 MHz HF LSB`
  * Amateur Radio CE3 / FEDERACHI: `146.520 VHF FM` / `7.090 MHz HF`
  * Maritime Channel 16: `156.800 VHF FM` (Mayday / Pan-Pan)
  * Aeronautical Emergency: `121.500 MHz AM`
  * Citizens Band (CB): `Channel 9 (27.065 AM)` & `Channel 19 (27.185 AM)`
  * Mountain PMR446: `Channel 7 CTCSS 7 (446.08125 MHz)`
* **Calculation Tools**: VHF (`+0.600 MHz`) / UHF (`+5.000 MHz`) repeater offset calculator and coordinates-to-QTH Locator (Maidenhead) converter.

### B. Cyberpunk P2P Mesh & Store-and-Forward DTN (`comms/`)
* **Decentralized UDP Broadcast Discovery**: Automatic local-subnet peer discovery over port `53530` without commercial routers or DNS servers.
* **Tactical Store-and-Forward Mailbox**: Delay-Tolerant Networking (DTN) protocol. Situation reports (SITREPs) are queued locally in `data/mesh_mailbox.json` and replicated asynchronously whenever two nodes come within Wi-Fi Direct or Bluetooth range.

### C. Android ADB Sensor Station (`comms/android_bridge.py`)
* Links with Android mobile devices over USB cable or Wi-Fi ADB.
* Real-time extraction of cellular LTE signal strength in dBm (RSRP/RSRQ), connected cell tower, and carrier telemetry.
* Perimeter Wi-Fi scanning using the smartphone's radio hardware without interrupting PC network adapters.

### D. Field Engineering & Construction Wiki (`knowledge/offline_wiki.py`)
Contains 13 built-in technical blueprints for off-grid construction and survival:
1. `WIKI-ENERGIA-AUTO-12V-220V`: Continuous power generation from an idling vehicle engine (70A-120A alternator and 12V-to-220V pure sine wave inverter).
2. `WIKI-INYECCION-CASA-LUCES`: Safe household lighting circuit backfeed protocol (mandatory grid isolation to prevent electrocuting lineworkers).
3. `WIKI-ROUTER-12V-DIRECTO`: Direct 12V DC power for routers and fiber ONTs without an inverter (eliminating 25% conversion heat loss).
4. `WIKI-PANEL-SOLAR-EMERGENCIA`: Using salvaged solar panels without a charge controller (10A-15A Schottky blocking diode and 14.4V regulation).
5. `WIKI-BANOS-SECOS-SANITARIOS`: Twin-bucket dry sanitation protocol with 95% odor mitigation using ash and activated carbon.
6. `WIKI-ANTENA-CHATARRA-ZINC`: Building dipoles and +12 dBi directional corner reflectors from corrugated zinc sheets and scrap metal.
7. `WIKI-RED-CYBERPUNK-MESH-LOCAL`: Local P2P mesh network architecture for an isolated citadel (Blackwall Citadel).
8. `WIKI-ANTENA-SLIMJIM`: Coaxial 2m VHF (146 MHz) omnidirectional Slim Jim antenna (tripling range from 3 km to 25 km).
9. `WIKI-ANTENA-YAGI-3E`: 3-element directional Yagi antenna (+7 dBi gain) for 50+ km links built with steel tape-measure elements.
10. `WIKI-FILTRO-BIOARENA`: Slow biosand, gravel, and activated-carbon filter (20 liters/day bacterial and mechanical purification).
11. `WIKI-BANCO-12V-OFFGRID`: Deep-cycle 12V battery bank wiring with ANL fuse protection.
12. `WIKI-DESTILADOR-SOLAR`: Solar condensation still pit producing 1.5 liters/day of distilled water from soil or saltwater.
13. `WIKI-REFUGIO-AFRAME`: Insulated A-frame thermal shelter (+10 deg C interior at 0 deg C exterior without fire).

---

## 6. COMMAND-LINE REFERENCE

```cmd
:: 1. INTERACTIVE FIELD TACTICAL HUD
saori.bat

:: 2. TACTICAL QUERIES TO THE LOCAL ENGINE
saori.bat query "arterial leg bleeding tourniquet"
saori.bat query "powershell script list down network adapters" --role coder
saori.bat query "7-day no-water contingency plan" --role analyst
saori.bat query "santiago earthquake protocol" --voice

:: 3. OFFLINE WIKI BLUEPRINT LOOKUP
saori.bat wiki
saori.bat wiki antena
saori.bat wiki auto
saori.bat wiki bano
saori.bat wiki solar
saori.bat wiki mesh

:: 4. MORSE STUDIO, AUDIO & Q-CODES
saori.bat morse "MAYDAY SOS ATTENTION"
saori.bat morse "... --- ... / .- -.-- ..- -.. .-"
saori.bat morse "SOS" --audio
saori.bat morse "SOS" --wav data\alert.wav

:: 5. EMERGENCY RADIO FREQUENCIES
saori.bat radio "Bomberos"
saori.bat radio "Canal 16"
saori.bat radio "SENAPRED"

:: 6. HARDWARE, BATTERY & GPU TELEMETRY
saori.bat pc

:: 7. ANDROID ADB BRIDGE (SENSORS & CELLULAR TELEMETRY)
saori.bat android
saori.bat android wifi
saori.bat android cmd "getprop ro.product.model"

:: 8. P2P MESH NETWORK MANAGEMENT
saori.bat mesh
saori.bat mesh send "SITREP 01: Perimeter secure, generator online"

:: 9. VRAM & MODEL FLEET CONTROL
saori.bat role coder
saori.bat role analyst
saori.bat role ergo-mxfp4
saori.bat role ergo-mxfp8
saori.bat role ergo-bf16
saori.bat role tactical
saori.bat unload

:: 10. TACTICAL WEB SERVER FOR SMARTPHONES & TABLETS
saori.bat web --port 8090
```

---

## 7. OPERATIONAL TROUBLESHOOTING

### [ISSUE]: Ollama daemon does not respond or refuses connections
* **Cause**: Background daemon is not running or port `11434` is occupied.
* **Resolution**:
  ```powershell
  Get-Process ollama -ErrorAction SilentlyContinue
  Start-Process -NoNewWindow ollama "serve"
  ```

### [ISSUE]: VRAM remains allocated after queries finish
* **Cause**: Inference stopped without a purge signal.
* **Resolution**: Run `saori.bat unload`. This sends `keep_alive: 0` to the API endpoint, freeing 100% of GPU memory.

### [ISSUE]: Android device not detected in `saori.bat android`
* **Cause**: Charge-only USB cable, USB debugging disabled, or missing RSA host key authorization.
* **Resolution**:
  1. Enable **Developer Options** > **USB Debugging** on the phone.
  2. Connect a data-capable USB cable.
  3. Unlock the screen and check **"Always allow from this computer"**.
  4. Restart the ADB daemon:
     ```cmd
     adb kill-server
     adb start-server
     adb devices
     ```

### [ISSUE]: Morse audio blocked in mobile browser
* **Cause**: Web Audio API autoplay restriction in mobile browsers.
* **Resolution**: Tap anywhere on the screen before triggering audio playback.

---

## 8. INTEGRITY & LICENSE

This software is designed for civil defense, amateur radio, and emergency/disaster response. Source code is distributed under the open-source **MIT** license without implied guarantees of public network availability.
