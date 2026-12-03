# Firmware — CCS2 → LEV DC (Type 6) adapter, Rev A

Reference C modules for the two controllers on the adapter, each with a host simulation that proves the logic. This is not production firmware: the CCS/V2G stack, the IS 17017-25 CAN stack and the drivers are separate layers that plug into these modules.

| File | Runs on | What it does |
|---|---|---|
| `bridge.h/.c` | MCU1 (CCU, STM32G474) | The protocol bridge and safety state machine, called every 10 ms. It runs SLEEP → IDLE → LEV_READY → CCS_PLUGGED → SLAC → SESSION → PARAM → CABLECHECK → PRECHARGE → POWER_UP → CHARGING → STOPPING → WELD_CHECK → DONE, plus FAULT/SAFE_STATE. It decides every limit sent to the charger (EVTargetVoltage/Current) and to MCU2 (Vref/Iref). |
| `llc_ctrl.h/.c` | MCU2 (LLC board, STM32G474 HRTIM) | CC/CV regulation by switching frequency (45–250 kHz), min-select of two PI loops, burst mode at light load, firmware copy of OVP/OCP. Runs at 20 kHz from the ADC ISR. |
| `sim_session.c` | host | A full charging session against a plant model: charger, K1/K2/K3, Rpre, DC link with Q9/Rdis, LLC and an Ola S1 14S pack. Includes K1/K2 weld fault injection. |
| `sim_llc.c` | host | Closed-loop test of `llc_ctrl.c` against a first-harmonic (FHA) model of the real tank (Lr 10.5 µH, Cr 470 nF, Lm 70 µH, n = 14:4). |

```
make test        # builds both sims and runs: normal session, weld_k1, weld_k2, LLC loop
```

## Key design rules in the code

- **Bus-voltage tracking.** `EVTargetVoltage = clamp(2·n·Vout + 6 V, 210…420 V)`. This keeps the LLC at its resonant point (gain ≈ 1, ZVS, best efficiency) across the whole 35–58.8 V pack range. The simulation settles at 73 kHz against fr = 71.6 kHz.
- **Input current request.** `EVTargetCurrent = 1.1 · P / (η · Vbus)`, which is ≤ 10 A. Every CCS2 charger can supply this.
- **Current limit.** The output current is the minimum of the BMS request, 60 A, 3.3 kW / Vbat, the charger power limit, contact-temperature derating (90 → 105 °C) and power-stage derating.
- **CableCheck.** K1/K2 stay open during the charger's isolation test. If VDC rises while K1/K2 are commanded open, that means a double weld and the adapter faults.
- **Per-pole weld test at stop.** The test runs at 0 A while the charger still holds VIN, *before* PowerDelivery(Stop):
  1. K1 opens and K2 stays closed. Q9 discharges C1/C2, so VDC must fall while VIN holds.
  2. K2 opens and K3 closes. VDC must not follow VIN. (If K1 failed step 1, the DC link is discharged again instead.)
  Each weld is attributed to the correct contactor (see `sim_output.txt`).
- **Active discharge.** Q9 + 4×330 Ω (τ ≈ 40 ms) brings the DC link from 420 V to < 20 V in about 120 ms. It never switches on with K1 and K2 both closed, and has a budget of 1 s per session.
- **Unlock rules.** The CCS2 inlet unlocks only when VIN < 60 V. The Type 6 solenoid releases only when Vout < 5 V.

## Simulation results (see `*_output.txt`)

- Normal session, 20 → 80 % SOC:
  - CC 60 A, then taper.
  - 2.40 kWh delivered in about 49 min (19.8 s → 2979 s).
  - Weld test passes on K1 and K2.
  - The DC link is discharged with 1.8 J in Rdis.
- Weld injection:
  - `weld_k1` → FAULT(WELD), reporting K1 WELDED / K2 OK.
  - `weld_k2` → FAULT(WELD), reporting K1 OK / K2 WELDED.
- LLC loop:
  - CC holds 60.0 A with no overshoot.
  - CV holds 58.80 V with a 0.12 V peak overshoot.
  - No OVP or OCP trip.

## To integrate on hardware

- **EV-side V2G stack.** Port ccs32clara for SLAC, SDP and DIN 70121 / ISO 15118-2. Note that it is GPL-3.0: firmware built on it must also be released under GPL-3.0, otherwise use a commercially licensed stack. Feed its state flags into `br_inputs_t`.
- **Type 6 side.** IS 17017-25 CAN messages at 500 kbit/s, mapped onto the `bms_*` fields.
- **Watchdogs.**
  - IWDG on both MCUs.
  - MCU2 additionally stops switching if the MCU1 heartbeat is lost for more than 50 ms.
  - The hardware OVP/OCP comparators trip the HRTIM fault input directly, independent of the firmware.
