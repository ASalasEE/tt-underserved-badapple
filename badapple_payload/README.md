# Bad Apple!! Precompiled Payload & Player

## Contenido
* `firmware.bin`: Imagen binaria lista para grabar en memoria Flash SPI externa (offset `0x000000`) o emular desde el RP2040 de la placa Tiny Tapeout.
* `firmware.hex`: Volcado hexadecimal para simulación RTL/Gate-Level.
* `full_badapple.S`: Código fuente en ensamblador RISC-V (`RV32I`, 3 registros físicos).
* `pixels_full.txt`: Flujo de bits decodificados (`6,727,680` bits, 3:39 min a 64x48 @ 10 FPS).
* `play_badapple.py`: Reproductor Braille en terminal.

## Comando de ejecución en consola
```bash
python3 badapple_payload/play_badapple.py
*Verificación:* Ejecuta `ls -lh badapple_payload/` y confirma que aparecen `firmware.bin`, `firmware.hex`, `full_badapple.S`, `pixels_full.txt`, `play_badapple.py` y `README.md`.

---

### 2. Crea la carpeta `hardware_bringup/` con la lista de periféricos y guía de encendido de la PCB
Este archivo deja documentado exactamente qué hardware necesitas conectar y cómo arrancar el chip físico en cuanto recibas la tarjeta:

```bash
mkdir -p hardware_bringup

cat << 'EOF' > hardware_bringup/README.md
# Hardware Bring-Up & Peripherals Guide (RiscApple SoC)

Guía de requerimientos eléctricos, periféricos externos y puesta en marcha para el ASIC **RiscApple (`tt_um_underserved`)** en la placa **Tiny Tapeout Demo Board**.

---

## 1. Especificaciones Eléctricas y de Reloj
* **Voltaje de Pines Externos (I/O):** `3.3 V` CMOS (niveles `VIH >= 2.0 V`, `VIL <= 0.8 V`). Nunca aplicar `5 V` directos a los pines.
* **Voltaje de Núcleo Interno:** Regulado automáticamente por la placa portadora Tiny Tapeout (`1.8 V` / `1.2 V` según PDK).
* **Frecuencia de Reloj (`clk`):** `50 MHz` nominales (suministrados por el microcontrolador RP2040/RP2350 integrado en la Demo Board o mediante oscilador externo de `3.3 V`).
* **Reset (`rst_n`):** Activo en bajo (`0` = reinicio, `1` = ejecución normal). Mantener en `0` al menos `200 ns` tras estabilizar el reloj y la memoria Flash.

---

## 2. Periféricos Requeridos para Operación en PCB

### Opción A: Memoria Flash SPI Física Externa (Operación Autónoma)
El procesador ejecuta código directamente desde Flash (*Execute-In-Place*, comando estándar `0x03`).
* **Componente requerido:** Memoria NOR Flash SPI de **`3.3 V`**, mínimo `1 MB` (recomendado **Winbond W25Q32JV**, `4 MB`, encapsulado DIP-8 o módulo PMOD SPI). *No usar variantes de `1.8 V` (como `W25Q32JW`).*
* **Programación previa:** Grabar `../badapple_payload/firmware.bin` desde la dirección `0x000000` usando un programador SPI (`CH341A` + `flashrom -p ch341a_spi -w firmware.bin`).
* **Cableado hacia la placa Tiny Tapeout:**

| Pin Tiny Tapeout | Señal SoC | Pin Memoria Flash (W25Q32JV) | Descripción |
| :--- | :--- | :--- | :--- |
| `uo_out[5]` | `SPI SCLK` | Pin 6 (`CLK`) | Reloj serie generado por el RISC-V (`f_clk / 2`) |
| `uo_out[6]` | `SPI CSB` | Pin 1 (`/CS`) | Selección de chip (activo en bajo) |
| `uo_out[7]` | `SPI MOSI` | Pin 5 (`DI / IO0`) | Comandos y direcciones de 24 bits hacia Flash |
| `ui_in[7]` | `SPI MISO` | Pin 2 (`DO / IO1`) | Instrucciones y bytes RLE desde Flash al CPU |
| `3V3` | Alimentación | Pines 8 (`VCC`), 3 (`/WP`), 7 (`/HOLD`) | Alimentación `3.3 V` y pull-ups de control |
| `GND` | Tierra | Pin 4 (`GND`) | Referencia común |

### Opción B: Emulación de Flash y Captura de Video mediante el RP2040 Integrado (Sin chips extra)
La **Tiny Tapeout Demo Board** incluye un microcontrolador **RP2040 / RP2350** conectado internamente a todos los pines del ASIC (`ui_in`, `uo_out`, `clk`, `rst_n`).
1. Carga `../badapple_payload/firmware.bin` en el sistema de archivos del RP2040 vía USB.
2. Configura el RP2040 para responder a las transacciones SPI en `uo_out[7:5]` y `ui_in[7]` entregando los bytes de `firmware.bin`.
3. Configura el RP2040 para muestrear `uo_out[0]` (`Video DATA`) y enviarlo por USB Serial a la PC, donde se visualiza en tiempo real con `python3 ../badapple_payload/play_badapple.py`.

---

## 3. Periféricos de Visualización de Salida (`uo_out[0]` y `uo_out[2]`)
* **Pin `uo_out[0]` (`Video DATA`):** Flujo serie de píxeles decodificados (`1` = blanco, `0` = negro), organizados en cuadros de `64 x 48` píxeles (`3,072` bits por cuadro).
* **Pin `uo_out[2]` (`Done`):** Se mantiene en `0` durante la reproducción y sube a `1` (`3.3 V`) al finalizar el video completo (ideal para conectar un LED indicador con resistencia de `330 Ω` a `GND`).
* **Opciones de monitoreo:**
  * **Analizador lógico USB (8 canales, 24 MHz):** Conectar `CH0 -> uo_out[0]`, `CH1 -> uo_out[2]`, `CH2 -> uo_out[5] (SCLK)` para verificar en PulseView/sigrok la salida física del silicio.
  * **PC vía RP2040 USB-UART:** Reenvío directo del tren de bits hacia `play_badapple.py`.

---

## 4. Secuencia de Encendido (Checklist al Recibir la PCB)
1. Conectar la Tiny Tapeout Demo Board por USB-C a la computadora y seleccionar el proyecto **RiscApple** en el selector del RP2040.
2. Verificar continuidad y polaridad de `3.3 V` y `GND` antes de energizar la Flash SPI externa.
3. Mantener `rst_n = 0`, iniciar el reloj de `50 MHz` y liberar `rst_n = 1`.
4. Confirmar actividad en `uo_out[5]` (`SCLK` a `25 MHz`) y ráfagas de datos en `uo_out[0]`.
