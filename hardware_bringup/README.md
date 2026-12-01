# Hardware Bring-Up & Peripherals Guide (RiscApple SoC)

Guía de requerimientos eléctricos, periféricos externos y puesta en marcha para el ASIC **RiscApple (`tt_um_underserved`)** en la placa **Tiny Tapeout Demo Board**.

## 1. Especificaciones Eléctricas y de Reloj
* **Voltaje de Pines Externos (I/O):** `3.3 V` CMOS (`VIH >= 2.0 V`, `VIL <= 0.8 V`). Nunca aplicar `5 V` directos.
* **Voltaje de Núcleo Interno:** Regulado automáticamente por la placa portadora Tiny Tapeout (`1.8 V` / `1.2 V` según PDK).
* **Frecuencia de Reloj (`clk`):** `50 MHz` nominales (suministrados por el RP2040/RP2350 de la Demo Board o mediante oscilador externo de `3.3 V`).
* **Reset (`rst_n`):** Activo en bajo (`0` = reinicio, `1` = ejecución normal). Mantener en `0` al menos `200 ns` tras estabilizar el reloj y la Flash.

## 2. Periféricos Requeridos para Operación en PCB

### Opción A: Memoria Flash SPI Física Externa (Operación Autónoma)
* **Componente:** Memoria NOR Flash SPI de **`3.3 V`**, mínimo `1 MB` (recomendado **Winbond W25Q32JV**, `4 MB`, DIP-8 o PMOD SPI). *No usar variantes de `1.8 V` (`W25Q32JW`).*
* **Programación previa:** Grabar `../badapple_payload/firmware.bin` desde la dirección `0x000000` (`flashrom -p ch341a_spi -w firmware.bin`).

| Pin Tiny Tapeout | Señal SoC | Pin Flash (W25Q32JV) | Descripción |
| :--- | :--- | :--- | :--- |
| `uo_out[5]` | `SPI SCLK` | Pin 6 (`CLK`) | Reloj serie generado por el RISC-V (`f_clk / 2`) |
| `uo_out[6]` | `SPI CSB` | Pin 1 (`/CS`) | Selección de chip (activo en bajo) |
| `uo_out[7]` | `SPI MOSI` | Pin 5 (`DI / IO0`) | Comandos y direcciones de 24 bits hacia Flash |
| `ui_in[7]` | `SPI MISO` | Pin 2 (`DO / IO1`) | Instrucciones y bytes RLE desde Flash al CPU |
| `3V3` | Alimentación | Pines 8 (`VCC`), 3 (`/WP`), 7 (`/HOLD`) | Alimentación `3.3 V` y pull-ups de control |
| `GND` | Tierra | Pin 4 (`GND`) | Referencia común |

### Opción B: Emulación de Flash con el RP2040 Integrado (Sin chips extra)
1. Copia `../badapple_payload/firmware.bin` al almacenamiento USB del microcontrolador **RP2040 / RP2350** incluido en la Tiny Tapeout Demo Board.
2. Configura el RP2040 para emular la memoria SPI en `uo_out[7:5]` y `ui_in[7]`.
3. Captura `uo_out[0]` por USB Serial hacia la PC y visualízalo con `python3 ../badapple_payload/play_badapple.py`.

## 3. Salidas de Monitoreo (`uo_out[0]` y `uo_out[2]`)
* **`uo_out[0]` (`Video DATA`):** Flujo serie de píxeles decodificados (`1` = blanco, `0` = negro), cuadros de `64 x 48` píxeles (`3,072` bits por cuadro).
* **`uo_out[2]` (`Done`):** Sube a `1` (`3.3 V`) al finalizar el video completo (conectar LED con resistencia de `330 Ω` a `GND` o canal de analizador lógico).

## 4. Secuencia de Encendido en PCB
1. Conectar la Tiny Tapeout Demo Board por USB-C y seleccionar el proyecto **RiscApple**.
2. Verificar alimentación `3.3 V` y `GND` antes de energizar la Flash SPI externa.
3. Mantener `rst_n = 0`, iniciar el reloj de `50 MHz` y liberar `rst_n = 1`.
4. Confirmar actividad en `uo_out[5]` (`SCLK` a `25 MHz`) y datos de video en `uo_out[0]`.
