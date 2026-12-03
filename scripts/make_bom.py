import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.comments import Comment

PARTS = json.load(open('/home/claude/project/model/parts.json'))
OPS = json.load(open('/home/claude/project/docs/operating_points.json'))
F = 'Arial'
H = Font(name=F, bold=True, color='FFFFFF', size=10); HF = PatternFill('solid', fgColor='1F3A5F')
SUBF = PatternFill('solid', fgColor='DCE6F1'); INP = Font(name=F, color='0000FF', size=9); N = Font(name=F, size=9); B = Font(name=F, bold=True, size=9)
thin = Side(style='thin', color='BFBFBF'); BR = Border(bottom=thin)
SUBNAME = {'A': 'A — CCS2 Vehicle Inlet Module', 'B': 'B — HV Input Junction', 'C': 'C — LLC Power Stage', 'D': 'D — Chassis & Thermal', 'E': 'E — Control Electronics',
           'F': 'F — Housing & HMI', 'G': 'G — Handle & Aux Power', 'H': 'H — Type 6 Connector Head', 'I': 'I — Harness & Fasteners'}
qty_override = {'A02': 2, 'A03': 3, 'A04': 2, 'B03': 2, 'C02': 2, 'C03': 2, 'C04': 2, 'C06': 2, 'C08': 2, 'D02': 2, 'D05': 2, 'H03': 2, 'H04': 5, 'I01': 2, 'I03': 2, 'I04': 3}
# budgetary unit prices (INR, prototype quantities) — assumptions, see Notes
price = {'A01': 11000, 'A02': 0, 'A03': 0, 'A04': 0, 'A05': 0, 'A06': 0, 'A07': 0, 'A08': 0, 'A09': 0,
         'B01': 1000, 'B02': 850, 'B03': 1300, 'B04': 1000, 'B05': 350, 'B06': 900, 'B07': 450, 'B08': 1200,
         'C01': 2500, 'C02': 520, 'C03': 380, 'C04': 1500, 'C05': 700, 'C06': 1300, 'C07': 130, 'C08': 450, 'C09': 60, 'C10': 450, 'C11': 900,
         'C12': 380, 'C13': 600, 'C14': 250, 'C15': 2600, 'C16': 1250,
         'D01': 900, 'D02': 450, 'D03': 1500, 'D04': 400, 'D05': 400, 'D06': 250,
         'E01': 1500, 'E02': 700, 'E03': 1100, 'E04': 350, 'E05': 150, 'E06': 450, 'E07': 650, 'E08': 900, 'E09': 600, 'E10': 500, 'E11': 300, 'E12': 450, 'E13': 120,
         'F01': 3200, 'F02': 3200, 'F03': 250, 'F04': 150, 'F05': 0, 'F06': 0, 'F07': 600,
         'G01': 900, 'G02': 350, 'G03': 450, 'G04': 450, 'G05': 250, 'G06': 350, 'G07': 300, 'G08': 60,
         'H01': 6000, 'H02': 0, 'H03': 0, 'H04': 0, 'H05': 120, 'H06': 0, 'H07': 0, 'H08': 0, 'H09': 0, 'H10': 650, 'H11': 0, 'H12': 180, 'H13': 0,
         'I01': 300, 'I02': 150, 'I03': 450, 'I04': 400, 'I05': 15, 'I06': 10}
note_incl = {'A02': 'incl. in A01 inlet assembly', 'A03': 'incl. in A01', 'A04': 'incl. in A01', 'A05': 'incl. in A01 (inlet w/ actuator)', 'A06': 'incl. in A01', 'A07': 'incl. in A01', 'A08': 'incl. in A01', 'A09': 'marking',
             'H02': 'incl. in H01 connector kit', 'H03': 'incl. in H01', 'H04': 'incl. in H01', 'H06': 'incl. in H01', 'H07': 'incl. in H01', 'H08': 'incl. in H01', 'H09': 'incl. in H01', 'H11': 'incl. in H10', 'H13': 'incl. in H01',
             'F05': 'pad print', 'F06': 'pad print', 'C07': '24 pcs', 'C09': '8 pcs', 'C12': '4 pcs'}
items = {}
for p in PARTS:
    d = items.setdefault(p['item'], dict(name=p['name'], pn=p['part_no'], desc=p['description'], code=p['code'], qty=0, objs=0))
    d['objs'] += 1; d['qty'] = max(d['qty'], p['qty'])
for it, d in items.items():
    d['q'] = qty_override.get(it, d['qty'] if d['qty'] > 1 else d['objs'])
    if it == 'C07': d['q'] = 24
    if it == 'C09': d['q'] = 8
    if it == 'C12': d['q'] = 4
    if it in ('E12',): d['q'] = 1
    if it == 'G04': d['q'] = 2

wb = Workbook()
ws = wb.active; ws.title = 'BOM'
ws['A1'] = 'CCS2 → LEV DC (Type 6 / Ola S1) Active Charging Adapter — Bill of Materials (prototype, Rev A)'; ws['A1'].font = Font(name=F, bold=True, size=13)
ws['A2'] = 'Budgetary prices in INR for 1–5 prototype units (blue = editable assumption). Not supplier quotes — see Notes sheet.'; ws['A2'].font = Font(name=F, italic=True, size=9, color='595959')
hdr = ['Item', 'Subsystem', 'Part name', 'Manufacturer / part no. (or series)', 'Function', 'Qty', 'Unit price (INR)', 'Ext. price (INR)', 'Remarks']
widths = [7, 26, 44, 52, 62, 6, 14, 15, 26]
r0 = 4
for j, h in enumerate(hdr, 1):
    c = ws.cell(r0, j, h); c.font = H; c.fill = HF; c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.column_dimensions[get_column_letter(j)].width = widths[j - 1]
ws.row_dimensions[r0].height = 30
r = r0 + 1
first = r
sub_rows = {}
for code in 'ABCDEFGHI':
    for it in sorted(k for k, v in items.items() if v['code'] == code):
        d = items[it]
        vals = [it, SUBNAME[code], d['name'], d['pn'], d['desc'], d['q'], price.get(it, 0), None, note_incl.get(it, '')]
        for j, v in enumerate(vals, 1):
            c = ws.cell(r, j, v); c.font = N; c.border = BR; c.alignment = Alignment(vertical='top', wrap_text=j in (3, 4, 5, 9))
        ws.cell(r, 6).font = INP; ws.cell(r, 7).font = INP
        ws.cell(r, 7).number_format = '₹#,##0;(₹#,##0);"-"'
        ws.cell(r, 8, f'=F{r}*G{r}').number_format = '₹#,##0;(₹#,##0);"-"'
        ws.cell(r, 8).font = N
        r += 1
last = r - 1
r += 1
ws.cell(r, 3, 'SUBTOTALS BY SUBSYSTEM').font = B
r += 1
sub_start = r
for code in 'ABCDEFGHI':
    ws.cell(r, 2, SUBNAME[code]).font = N
    ws.cell(r, 8, f'=SUMIF($B${first}:$B${last},B{r},$H${first}:$H${last})').number_format = '₹#,##0'
    ws.cell(r, 8).font = N
    r += 1
ws.cell(r, 2, 'Material total (per unit)').font = B
ws.cell(r, 8, f'=SUM(H{sub_start}:H{r - 1})').number_format = '₹#,##0'; ws.cell(r, 8).font = B; ws.cell(r, 8).fill = SUBF
tot_row = r
r += 1
ws.cell(r, 2, 'Assembly, test & contingency (%)').font = N
ws.cell(r, 7, 0.25).number_format = '0%'; ws.cell(r, 7).font = INP; ws.cell(r, 7).fill = PatternFill('solid', fgColor='FFFF00')
ws.cell(r, 7).comment = Comment('Assumption: 25 % for hand assembly, wiring, test fixtures and spares on a prototype build.', 'BOM')
ws.cell(r, 8, f'=H{tot_row}*G{r}').number_format = '₹#,##0'; ws.cell(r, 8).font = N
r += 1
ws.cell(r, 2, 'Estimated prototype cost (per unit)').font = B
ws.cell(r, 8, f'=H{tot_row}+H{r - 1}').number_format = '₹#,##0'; ws.cell(r, 8).font = B; ws.cell(r, 8).fill = SUBF
ws.freeze_panes = 'C5'
ws.auto_filter.ref = f'A{r0}:I{last}'

# ---------------- electronics detail
we = wb.create_sheet('Electronics_Detail')
eh = ['Ref', 'Board', 'Part number', 'Manufacturer', 'Function', 'Qty', 'Schematic sheet']
ed = [
 ('U10', 'CCU (E01)', 'STM32G474RET6', 'STMicroelectronics', 'MCU1 — CCS EV stack, IS 17017-25 EVSE stack, safety supervisor', 1, 'E-003, E-005'),
 ('U20', 'CCU (E01)', 'QCA7005', 'Qualcomm', 'HomePlug Green PHY PLC modem (SPI)', 1, 'E-003'),
 ('U21', 'CCU (E01)', 'W25Q16 (2 MB SPI NOR)', 'Winbond', 'QCA7005 firmware + PIB', 1, 'E-003'),
 ('T20', 'CCU (E01)', 'CL4532A-201', '—', 'PLC coupling RF transformer', 1, 'E-003'),
 ('Y20', 'CCU (E01)', '25 MHz crystal', '—', 'QCA7005 clock', 1, 'E-003'),
 ('U30', 'CCU (E01)', 'DRV8874-Q1', 'Texas Instruments', 'Inlet lock motor H-bridge', 1, 'E-003'),
 ('Q30–Q32', 'CCU (E01)', 'NCV8402', 'onsemi', 'K1/K2/K3 coil low-side drivers', 3, 'E-003'),
 ('Q11', 'CCU (E01)', '2N7002', '—', 'CP state-C switch (S2)', 1, 'E-003'),
 ('U31', 'CCU (E01)', 'TLV1805', 'Texas Instruments', 'CP PWM comparator (duty capture)', 1, 'E-003'),
 ('U40', 'CCU (E01)', 'ISO1042BQDWVRQ1', 'Texas Instruments', 'Isolated CAN-FD transceiver to Type 6 CAN', 1, 'E-004'),
 ('U41', 'CCU (E01)', 'UCC12050', 'Texas Instruments', 'Isolated 5 V supply for CAN bus side', 1, 'E-004'),
 ('L40', 'CCU (E01)', 'ACT45B-510', 'TDK', 'CAN common-mode choke', 1, 'E-004'),
 ('D40', 'CCU (E01)', 'PESD2CAN', 'Nexperia', 'CAN ESD protection', 1, 'E-004'),
 ('U51', 'CCU (E01)', 'VNQ7050', 'STMicroelectronics', 'High-side driver: head solenoid, fans', 1, 'E-004'),
 ('U52', 'LLC (C01)', '2ED4820-EM', 'Infineon', 'Smart high-side driver for output SSR', 1, 'E-004'),
 ('U60', 'CCU (E01)', 'LM5164', 'Texas Instruments', '100 V buck: output bus → 5 V (aux recharge)', 1, 'E-006'),
 ('U61', 'CCU (E01)', 'TPS2116', 'Texas Instruments', 'Power mux USB ‖ bus-buck', 1, 'E-006'),
 ('U62', 'CCU (E01)', 'BQ25887', 'Texas Instruments', '2-cell boost charger with balancing', 1, 'E-006'),
 ('U63', 'Batt (G06)', 'S-8252 series', 'ABLIC', '2-cell Li-ion protection', 1, 'E-006'),
 ('U64', 'CCU (E01)', 'TPS22918', 'Texas Instruments', 'VSYS load switch / power latch', 1, 'E-006'),
 ('U65', 'CCU (E01)', 'LM5157', 'Texas Instruments', 'Boost VSYS → 12 V', 1, 'E-006'),
 ('U66', 'CCU (E01)', 'LMR38020', 'Texas Instruments', 'Buck → 5 V', 1, 'E-006'),
 ('U67', 'CCU (E01)', 'TLV757P', 'Texas Instruments', 'LDO 5 V → 3.3 V', 1, 'E-006'),
 ('U70', 'LLC (C01)', 'STM32G474RET6', 'STMicroelectronics', 'MCU2 — LLC control (HRTIM)', 1, 'E-005'),
 ('U71', 'LLC (C01)', '2EDS8265H', 'Infineon', 'Reinforced isolated half-bridge gate driver (Q1/Q2)', 1, 'E-002'),
 ('U72, U73', 'LLC (C01)', '2EDF7275F', 'Infineon', 'SR gate drivers', 2, 'E-002'),
 ('U68, U69', 'LLC (C01)', 'SN6505B', 'Texas Instruments', 'Push-pull transformer drivers for iso gate supplies', 2, 'E-006'),
 ('U1, U2', 'HV (B01)', 'AMC3330', 'Texas Instruments', 'Isolated voltage sense VIN, VDC', 2, 'E-002'),
 ('U3', 'LLC (C01)', 'AMC3302', 'Texas Instruments', 'Isolated shunt amplifier IOUT', 1, 'E-002'),
 ('U74', 'LLC (C01)', 'TCAN1044', 'Texas Instruments', 'Internal CAN to MCU1', 1, 'E-005'),
 ('Q1, Q2', 'LLC (C01)', 'IPW60R018CFD7', 'Infineon', 'Primary half-bridge 600 V 18 mΩ', 2, 'E-002'),
 ('Q3–Q6', 'LLC (C01)', 'BSC037N08NS5', 'Infineon', 'Synchronous rectifier 80 V 3.7 mΩ (6 per position)', 24, 'E-002'),
 ('Q7, Q8', 'LLC (C01)', 'IPT015N10N5', 'Infineon', 'Output SSR back-to-back 100 V 1.5 mΩ', 4, 'E-002'),
 ('K1, K2', 'HV (B01)', 'FTR-E1 series (12 V)', 'FCL (Fujitsu)', 'HV main relays 30 A 450 VDC', 2, 'E-002'),
 ('K3', 'HV (B01)', 'G9KJ', 'Omron', 'Precharge relay', 1, 'E-002'),
 ('F1', 'HV (B01)', '828 series 20 A 10×38', 'Littelfuse', 'HV input fuse 1000 VDC', 1, 'E-002'),
 ('F2', 'LLC (C01)', 'ELV-class 80 A', 'Eaton Bussmann', 'Output fuse', 1, 'E-002'),
 ('Q9', 'LLC (C01)', 'IPD60R1K0CE', 'Infineon', 'Active DC-link discharge switch 600 V (DPAK); priced in C16', 1, 'E-002'),
 ('U9', 'LLC (C01)', 'VOM1271', 'Vishay', 'Photovoltaic MOSFET driver for Q9 (isolated gate drive, no supply needed); priced in C16', 1, 'E-002'),
 ('R90–R93', 'LLC (C01)', 'CRCW2512 330 Ω HP (anti-surge)', 'Vishay', 'Rdis 4×330 Ω = 1.32 kΩ, pulse ≥ 2 J/100 ms each; τ = 40 ms with C1+C2; priced in C16', 4, 'E-002'),
]
for j, h in enumerate(eh, 1):
    c = we.cell(1, j, h); c.font = H; c.fill = HF
    we.column_dimensions[get_column_letter(j)].width = [11, 12, 26, 20, 62, 6, 14][j - 1]
for i, row in enumerate(ed, 2):
    for j, v in enumerate(row, 1):
        c = we.cell(i, j, v); c.font = N; c.border = BR
we.freeze_panes = 'A2'

# ---------------- operating points
wo = wb.create_sheet('Operating_Points')
oh = ['Battery V (V)', 'Output I (A)', 'Output P (kW)', 'Requested bus V (V)', 'Input I (A)', 'Input P (kW)', 'Total loss (W)']
for j, h in enumerate(oh, 1):
    c = wo.cell(1, j, h); c.font = H; c.fill = HF; wo.column_dimensions[get_column_letter(j)].width = 18
for i, o in enumerate(OPS, 2):
    for j, k in enumerate(['Vbat', 'Iout', 'Pout_kW', 'Vbus_req', 'Iin', 'Pin_kW', 'loss_W'], 1):
        wo.cell(i, j, o[k]).font = N
n = len(OPS) + 3
wo.cell(n, 1, 'Model: P ≤ 3.3 kW, I ≤ 60 A, R_out 6 mΩ, η_LLC 97.5 %, aux 18 W; bus = 2·n·V_out with n = 14/4 (LLC at resonance). Values computed in calcs.py.').font = Font(name=F, italic=True, size=9)

# ---------------- notes
wn = wb.create_sheet('Notes')
lines = ['HOW TO USE', '• Blue cells (Qty, Unit price, contingency %) are editable assumptions; totals and subtotals are live formulas.',
         '• "incl. in A01/H01" rows are sub-parts supplied inside a purchased inlet / connector assembly (price 0 to avoid double counting).',
         '', 'PRICE BASIS (assumptions)', '• Budgetary INR estimates for 1–5 prototype units from typical distributor pricing (Mouser/DigiKey/LCSC/IndiaMART ranges), ±40 %.',
         '• Housings priced as vacuum-cast / SLA prototypes; injection-mould tooling (≈ ₹8–15 lakh for 6 tools) is NOT included.',
         '• Magnetics (T1, T2, Lr) priced as custom-wound prototypes; PCBs as 5-off fab + assembly.',
         '• Certification (ARAI / IS 17017 / IEC 61851-23 & -25 interoperability testing) NOT included.',
         '', 'SOURCES FOR KEY PART CHOICES', '• LLC power stage ratings & parts: Infineon EVAL_3K3W_LLC_HB_CFD7 application note (400 V → 51.5 V, 3.3 kW, 98.1 % peak).',
         '• EV-side CCS controller: open-source foccci / ccs32clara (STM32 + QCA7005, DRV8874 lock, NCV8402 contactor drivers).',
         '• CCS2 inlet geometry & PT1000: Phoenix Contact CHARX / TE Combo 2 inlet datasheets. Type 6: IS 17017-2-6 / IEC 62196-6, Amphenol Type 6 (2 power + 5 signal).',
         '• Ola S1 battery: 14S, 51.8 V nominal, 58.8 V max (batterydesign.net benchmark).']
for i, t in enumerate(lines, 1):
    c = wn.cell(i, 1, t); c.font = B if t.isupper() and t else N
wn.column_dimensions['A'].width = 140
wb.save('/home/claude/project/docs/BOM_CCS2_to_LEV_Adapter.xlsx')
print('rows', last - first + 1)
