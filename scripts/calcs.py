import math, json
# ---- Ola S1 pack (batterydesign.net): 14S, 51.8 V nom, 58.8 V max, 35 V min
Vb_min, Vb_nom, Vb_max = 35.0, 51.8, 58.8
P_max, I_max = 3300.0, 60.0           # adapter output limits
n = 14/4                               # LLC transformer turns ratio Np:Ns (half-bridge)
eta_llc, P_aux = 0.975, 18.0           # LLC efficiency at full load, aux (fans, relays, electronics)
R_out = 0.006                          # output path resistance (shunt+SSR+fuse+cables+pins) ohm
rows=[]
for Vb in [35, 40, 45, 50, 51.8, 55, 58.8]:
    I = min(I_max, P_max/Vb)
    Vout = Vb + I*R_out                # converter terminal voltage
    Pout = Vout*I
    Vbus = 2*n*Vout/1.0                # bus voltage requested from CCS charger (LLC at resonance, gain=1)
    Pin = Pout/eta_llc + P_aux
    Iin = Pin/Vbus
    rows.append(dict(Vbat=Vb, Iout=round(I,1), Pout_kW=round(Pout/1000,2), Vbus_req=round(Vbus,0), Iin=round(Iin,2), Pin_kW=round(Pin/1000,2), loss_W=round(Pin-Vb*I,0)))
for r in rows: print(r)
# resonant tank
Lr, Cr = 10e-6, 470e-9
fr = 1/(2*math.pi*math.sqrt(Lr*Cr)); print("fr = %.1f kHz" % (fr/1e3))
Lm = 7*Lr; print("Lm = %.0f uH (m=Lm/Lr=7)" % (Lm*1e6))
# charge time for Ola 4 kWh usable 20->80%
for cap in [3.0, 4.0, 5.2]:
    E = 0.6*cap
    t = E/ (3.3*0.97) * 60
    print(f"{cap} kWh pack 20->80%: {E:.2f} kWh in ~{t:.0f} min (CC phase, 3.3 kW)")
# precharge
C_link = 2*15e-6; V=420; R_pre=100
print("DC-link energy %.2f J, tau=%.1f ms, I_peak=%.1f A, 5tau=%.1f ms" % (0.5*C_link*V*V, R_pre*C_link*1e3, V/R_pre, 5*R_pre*C_link*1e3))
# output shunt
Rsh=100e-6; print("Shunt drop @60A = %.1f mV, loss %.2f W" % (60*Rsh*1e3, 60*60*Rsh))
# aux battery runtime
E_aux = 2*3.6*5.0  # Wh (2S 21700 5Ah)
print("Aux battery %.0f Wh; standby-before-power draw ~4 W -> %.1f h" % (E_aux, E_aux/4))
# CP states
R1=1000; Vgen=12
for name, R in [("B", 2740), ("C", 1/(1/2740+1/1300))]:
    Vcp = Vgen*R/(R+R1) + 0.0  # ignoring diode drop
    print(f"State {name}: R={R:.0f} ohm -> CP high ~{Vcp-0.7:.2f} V (with diode drop)")
json.dump(rows, open('/home/claude/project/docs/operating_points.json','w'), indent=1)
