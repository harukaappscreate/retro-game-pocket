# haruka_apps RETRO GAME POCKET: Pyxel 用の非公式な携帯ゲーム機の基板。部品とつながり（ネット）の定義
# ピンの対応は M5Stack の Stamp-P4 のピン配置図と回路図（2026-03-16 版）から読んだ。

# Stamp-P4 のピン（番号 → 名前, 種類）
STAMP_PINS = {
    1: ('LPG15', 'bidirectional'), 2: ('LPG14', 'bidirectional'), 3: ('LPG12', 'bidirectional'),
    4: ('LPG11', 'bidirectional'), 5: ('LPG10', 'bidirectional'), 6: ('LPG9', 'bidirectional'),
    7: ('LPG8', 'bidirectional'), 8: ('LPG7', 'bidirectional'), 9: ('LPG1', 'bidirectional'),
    10: ('G50', 'bidirectional'), 11: ('LPG0', 'bidirectional'), 12: ('G49', 'bidirectional'),
    13: ('GND', 'power_in'), 14: ('VIN', 'power_in'), 15: ('5V_USB_IN', 'power_out'),
    16: ('LPG4', 'bidirectional'), 17: ('G27_USB1_D+', 'bidirectional'), 18: ('LPG6', 'bidirectional'),
    19: ('G26_USB1_D-', 'bidirectional'),
    20: ('G23', 'bidirectional'), 21: ('G22', 'bidirectional'), 22: ('G21', 'bidirectional'),
    23: ('G20', 'bidirectional'), 24: ('G19', 'bidirectional'), 25: ('G18', 'bidirectional'),
    26: ('G17', 'bidirectional'), 27: ('G16', 'bidirectional'), 28: ('SOC_3V3', 'power_out'),
    29: ('LPG13', 'bidirectional'), 30: ('G37_U0TX', 'bidirectional'), 31: ('G39', 'bidirectional'),
    32: ('G38_U0RX', 'bidirectional'), 33: ('G34_JTAG_EN', 'bidirectional'), 34: ('CHIP_EN', 'input'),
    35: ('LPG5', 'bidirectional'), 36: ('G35_BOOT', 'bidirectional'), 37: ('LPG2', 'bidirectional'),
    38: ('GND', 'power_in'),
    39: ('SYS_5V', 'power_out'), 40: ('USB2_HOST_DP', 'bidirectional'), 41: ('USB2_HOST_DM', 'bidirectional'),
    42: ('GND', 'power_in'), 43: ('G24_USBC_D-', 'bidirectional'), 44: ('G25_USBC_D+', 'bidirectional'),
    45: ('LPG3', 'bidirectional'),
    46: ('G32', 'bidirectional'), 47: ('G36', 'bidirectional'), 48: ('G35_BOOT', 'bidirectional'),
    49: ('G41', 'bidirectional'), 50: ('G33', 'bidirectional'), 51: ('G31', 'bidirectional'),
    52: ('G28', 'bidirectional'), 53: ('G30', 'bidirectional'), 54: ('G29', 'bidirectional'),
    55: ('G52', 'bidirectional'),
    56: ('GND', 'power_in'), 57: ('DSI_D0_N', 'bidirectional'), 58: ('DSI_D0_P', 'bidirectional'),
    59: ('GND', 'power_in'), 60: ('DSI_CK_P', 'bidirectional'), 61: ('DSI_CK_N', 'bidirectional'),
    62: ('GND', 'power_in'), 63: ('DSI_D1_N', 'bidirectional'), 64: ('DSI_D1_P', 'bidirectional'),
    65: ('GND', 'power_in'),
}

# Stamp-P4 のピン → この基板のネット（書いていないピンは「つながない」）
STAMP_NETS = {
    13: 'GND', 38: 'GND', 42: 'GND',
    14: 'VBOOST',        # 電池から 5V に上げた電気を入れる（中で USB とダイオードで合流）
    15: 'VBUS_5V',       # Stamp の USB-C から来る 5V（保護回路を通った後）→ 充電に使う
    39: 'SYS_5V',        # Stamp の中の 5V（USB か電池のどちらか）→ 音のアンプと 3.3V 用
    34: 'CHIP_EN', 36: 'BOOT',
    # 液晶（SPI）
    27: 'LCD_SCK', 26: 'LCD_MOSI', 25: 'LCD_CS', 24: 'LCD_DC', 23: 'LCD_RST', 22: 'LCD_BL_N',
    # 音（I2S）
    21: 'I2S_BCLK', 20: 'I2S_LRCK', 12: 'I2S_DOUT', 31: 'AMP_SD',
    # 電池の電圧
    10: 'BAT_ADC', 9: 'SD_DET',
    # microSD（4 ビット）
    52: 'SD_CLK', 54: 'SD_CMD', 53: 'SD_D0', 51: 'SD_D1', 46: 'SD_D2', 50: 'SD_D3',
    # ボタン
    37: 'BTN_UP', 45: 'BTN_DOWN', 16: 'BTN_LEFT', 35: 'BTN_RIGHT',
    18: 'BTN_A', 8: 'BTN_B', 7: 'BTN_X', 5: 'BTN_Y', 3: 'BTN_START', 29: 'BTN_SELECT',
    # 拡張（I2C と UART）
    6: 'EXT_SCL', 4: 'EXT_SDA', 30: 'U0_TX', 32: 'U0_RX',
}

# assign.py が部品の場所から決めたピンの割り当てがあれば、それを使う
import json as _json, os as _os
_A = '/home/claude/rbj/gen/stamp_assign.json'
if _os.path.exists(_A):
    STAMP_NETS = {int(k): v for k, v in _json.load(open(_A)).items()}

# 部品: ref, lib, symbol, value, footprint, {pin: net}, block, 備考(MPN)
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
R0603 = 'Resistor_SMD:R_0603_1608Metric'
LED0603 = 'LED_SMD:LED_0603_1608Metric'
TACT = 'Button_Switch_SMD:SW_SPST_PTS645Sx43SMTR92'  # KiCad 10 での名前（KiCad 7 では SW_SPST_PTS645、パッドは同じ）
SMALLSW = 'Button_Switch_SMD:SW_SPST_TL3342'

def R(ref, val, a, b, block, mpn=''):
    return dict(ref=ref, lib='Device', sym='R', value=val, fp=R0603, pins={'1': a, '2': b}, block=block, mpn=mpn or f'{val} 1% 0603')
def C(ref, val, a, b, block, fp=C0603, mpn=''):
    return dict(ref=ref, lib='Device', sym='C', value=val, fp=fp, pins={'1': a, '2': b}, block=block, mpn=mpn or f'{val} X5R/X7R {"0805" if fp==C0805 else "0603"}')

PARTS = [
    # --- 頭脳 ---
    dict(ref='U1', lib='HandheldParts', sym='Stamp-P4', value='M5Stack Stamp-P4', fp='HandheldParts:Stamp-P4',
         pins={str(k): v for k, v in STAMP_NETS.items()}, block='MCU', mpn='M5Stack S013 Stamp-P4 (consigned)'),
    dict(ref='SW1', lib='Switch', sym='SW_Push', value='RESET', fp=SMALLSW, pins={'1': 'CHIP_EN', '2': 'GND'}, block='MCU', mpn='E-Switch TL3342F160QG'),
    dict(ref='SW2', lib='Switch', sym='SW_Push', value='BOOT', fp=SMALLSW, pins={'1': 'BOOT', '2': 'GND'}, block='MCU', mpn='E-Switch TL3342F160QG'),
    dict(ref='J5', lib='Connector_Generic', sym='Conn_01x06', value='EXT', fp='Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical',
         pins={'1': '3V3_P', '2': 'GND', '3': 'EXT_SCL', '4': 'EXT_SDA', '5': 'U0_TX', '6': 'U0_RX'}, block='MCU', mpn='Pin header 1x6 2.54mm'),

    # --- 電池と充電 ---
    dict(ref='J1', lib='Connector_Generic', sym='Conn_01x02', value='BATTERY 1S LiPo', fp='Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal',
         pins={'1': 'BAT_RAW', '2': 'GND', 'MP': ''}, block='POWER', mpn='JST S2B-PH-SM4-TB'),
    # 電池を逆に差しても壊れないように（P-MOSFET。正しい向きならオン、逆ならオフ）
    dict(ref='Q3', lib='Transistor_FET', sym='AO3401A', value='AO3401A', fp='Package_TO_SOT_SMD:SOT-23',
         pins={'1': 'Q3_G', '2': 'VBAT', '3': 'BAT_RAW'}, block='POWER', mpn='AOS AO3401A'),
    R('R17', '10k', 'Q3_G', 'GND', 'POWER'),
    dict(ref='U2', lib='Battery_Management', sym='MCP73831-2-OT', value='MCP73831-2-OT', fp='Package_TO_SOT_SMD:SOT-23-5',
         pins={'1': 'CHG_STAT', '2': 'GND', '3': 'VBAT', '4': 'VBUS_5V', '5': 'CHG_PROG'}, block='POWER', mpn='Microchip MCP73831T-2ACI/OT'),
    R('R1', '2k', 'CHG_PROG', 'GND', 'POWER'),   # 充電電流 500 mA
    C('C1', '4.7uF', 'VBUS_5V', 'GND', 'POWER', C0805),
    C('C2', '4.7uF', 'VBAT', 'GND', 'POWER', C0805),
    R('R2', '1k', 'VBUS_5V', 'LED_CHG_A', 'POWER'),
    dict(ref='D1', lib='Device', sym='LED', value='CHG red', fp=LED0603, pins={'1': 'CHG_STAT', '2': 'LED_CHG_A'}, block='POWER', mpn='Red LED 0603'),
    # 電源スイッチ
    dict(ref='SW3', lib='Switch', sym='SW_SPDT', value='POWER', fp='Button_Switch_SMD:SW_SPDT_PCM12',
         pins={'1': 'VSW', '2': 'VBAT', '3': ''}, block='POWER', mpn='C&K PCM12SMTR'),
    # 5V に上げる
    dict(ref='U3', lib='Regulator_Switching', sym='MT3608', value='MT3608', fp='Package_TO_SOT_SMD:SOT-23-6',
         pins={'1': 'BOOST_SW', '2': 'GND', '3': 'BOOST_FB', '4': 'BOOST_EN', '5': 'VSW', '6': ''}, block='POWER', mpn='Aerosemi MT3608'),
    dict(ref='L1', lib='Device', sym='L', value='4.7uH', fp='Inductor_SMD:L_Taiyo-Yuden_NR-50xx',
         pins={'1': 'VSW', '2': 'BOOST_SW'}, block='POWER', mpn='Taiyo Yuden NR5040T4R7N (Isat >= 2.5A)'),
    dict(ref='D2', lib='Device', sym='D_Schottky', value='SS34', fp='Diode_SMD:D_SMA',
         pins={'1': 'VBOOST', '2': 'BOOST_SW'}, block='POWER', mpn='SS34 40V 3A SMA'),
    R('R3', '75k', 'VBOOST', 'BOOST_FB', 'POWER'),
    R('R4', '10k', 'BOOST_FB', 'GND', 'POWER'),
    C('C3', '22uF', 'VSW', 'GND', 'POWER', C0805),
    C('C4', '22uF', 'VBOOST', 'GND', 'POWER', C0805),
    C('C5', '22uF', 'VBOOST', 'GND', 'POWER', C0805),
    R('R5', '100k', 'VSW', 'BOOST_EN', 'POWER'),
    # USB が来たら 5V に上げるのを止める
    dict(ref='Q1', lib='Transistor_FET', sym='2N7002', value='2N7002', fp='Package_TO_SOT_SMD:SOT-23',
         pins={'1': 'VBUS_5V', '2': 'GND', '3': 'BOOST_EN'}, block='POWER', mpn='2N7002'),
    R('R6', '100k', 'VBUS_5V', 'GND', 'POWER'),
    # 電池の電圧をはかる
    R('R7', '100k', 'VSW', 'BAT_ADC', 'POWER'),
    R('R8', '100k', 'BAT_ADC', 'GND', 'POWER'),
    C('C6', '100nF', 'BAT_ADC', 'GND', 'POWER'),
    # 3.3V（液晶と microSD 用）
    dict(ref='U4', lib='Regulator_Linear', sym='AP2112K-3.3', value='AP2112K-3.3', fp='Package_TO_SOT_SMD:SOT-23-5',
         pins={'1': 'SYS_5V', '2': 'GND', '3': 'SYS_5V', '4': '', '5': '3V3_P'}, block='POWER', mpn='Diodes AP2112K-3.3TRG1'),
    C('C7', '1uF', 'SYS_5V', 'GND', 'POWER'),
    C('C8', '10uF', '3V3_P', 'GND', 'POWER', C0805),
    R('R9', '2k', '3V3_P', 'LED_PWR_A', 'POWER'),
    dict(ref='D3', lib='Device', sym='LED', value='PWR green', fp=LED0603, pins={'1': 'GND', '2': 'LED_PWR_A'}, block='POWER', mpn='Green LED 0603'),

    # --- 液晶 ---
    dict(ref='J2', lib='Connector_Generic', sym='Conn_01x14', value='LCD 2.8in SPI (ILI9341)', fp='Connector_PinSocket_2.54mm:PinSocket_1x14_P2.54mm_Vertical',
         pins={'1': '3V3_P', '2': 'GND', '3': 'LCD_CS', '4': 'LCD_RST', '5': 'LCD_DC', '6': 'LCD_MOSI', '7': 'LCD_SCK', '8': 'LCD_LED',
               '9': '', '10': '', '11': '', '12': '', '13': '', '14': ''}, block='LCD', mpn='Pin socket 1x14 2.54mm'),
    dict(ref='Q2', lib='Transistor_FET', sym='AO3401A', value='AO3401A', fp='Package_TO_SOT_SMD:SOT-23',
         pins={'1': 'LCD_BL_N', '2': '3V3_P', '3': 'LCD_LED'}, block='LCD', mpn='AOS AO3401A'),
    R('R10', '100k', '3V3_P', 'LCD_BL_N', 'LCD'),

    # --- 音 ---
    dict(ref='U5', lib='Audio', sym='MAX98357A', value='MAX98357A', fp='Package_DFN_QFN:TQFN-16-1EP_3x3mm_P0.5mm_EP1.23x1.23mm',
         pins={'1': 'I2S_DOUT', '2': '', '3': 'GND', '4': 'AMP_SD', '5': '', '6': '', '7': 'SYS_5V', '8': 'SYS_5V',
               '9': 'SPK_P', '10': 'SPK_N', '11': 'GND', '12': '', '13': '', '14': 'I2S_LRCK', '15': 'GND', '16': 'I2S_BCLK', '17': 'GND'},
         block='AUDIO', mpn='Analog Devices MAX98357AETE+T'),
    R('R11', '100k', 'AMP_SD', 'GND', 'AUDIO'),
    C('C9', '10uF', 'SYS_5V', 'GND', 'AUDIO', C0805),
    C('C10', '100nF', 'SYS_5V', 'GND', 'AUDIO'),
    dict(ref='J3', lib='Connector_Generic', sym='Conn_01x02', value='SPEAKER 8ohm 1W', fp='Connector_JST:JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal',
         pins={'1': 'SPK_P', '2': 'SPK_N', 'MP': ''}, block='AUDIO', mpn='JST S2B-PH-SM4-TB'),

    # --- microSD ---
    dict(ref='J4', lib='Connector', sym='Micro_SD_Card_Det2', value='microSD', fp='Connector_Card:microSD_HC_Molex_104031-0811',
         pins={'1': 'SD_D2', '2': 'SD_D3', '3': 'SD_CMD', '4': '3V3_P', '5': 'SD_CLK', '6': 'GND', '7': 'SD_D0', '8': 'SD_D1',
               '9': 'SD_DET', '10': 'GND', '11': 'GND'},
         block='SD', mpn='Molex 104031-0811'),
    R('R12', '10k', '3V3_P', 'SD_CMD', 'SD'),
    R('R13', '10k', '3V3_P', 'SD_D0', 'SD'),
    R('R14', '10k', '3V3_P', 'SD_D1', 'SD'),
    R('R15', '10k', '3V3_P', 'SD_D2', 'SD'),
    R('R16', '10k', '3V3_P', 'SD_D3', 'SD'),
    C('C11', '10uF', '3V3_P', 'GND', 'SD', C0805),
    C('C12', '100nF', '3V3_P', 'GND', 'SD'),
]

# ボタン（押すと GND。プルアップは ESP32-P4 の中のものを使う）
for i, (name, label) in enumerate([('BTN_UP', 'UP'), ('BTN_DOWN', 'DOWN'), ('BTN_LEFT', 'LEFT'), ('BTN_RIGHT', 'RIGHT'),
                                   ('BTN_A', 'A'), ('BTN_B', 'B'), ('BTN_X', 'X'), ('BTN_Y', 'Y'),
                                   ('BTN_START', 'START'), ('BTN_SELECT', 'SELECT')]):
    PARTS.append(dict(ref=f'SW{10+i}', lib='Switch', sym='SW_Push', value=label, fp=TACT,
                      pins={'1': name, '2': 'GND'}, block='BUTTONS', mpn='C&K PTS645SM43SMTR92 (6x6mm SMD)'))

# 確認用の点（テストポイント）
for i, (net, label) in enumerate([('VBAT', 'BAT'), ('VBOOST', '5V1'), ('SYS_5V', 'SYS5V'), ('3V3_P', '3V3'), ('GND', 'GND')]):
    PARTS.append(dict(ref=f'TP{i+1}', lib='Connector', sym='TestPoint', value=label, fp='TestPoint:TestPoint_Pad_D1.5mm',
                      pins={'1': net}, block='POWER', mpn='', nobom=True))
# 液晶モジュール（MSP2807）を柱で固定する穴（M3）
for i in range(4):
    PARTS.append(dict(ref=f'H{i+5}', lib='Mechanical', sym='MountingHole', value='M3 (LCD)', fp='MountingHole:MountingHole_3.2mm_M3',
                      pins={}, block='MECH', mpn='', nobom=True))
# 取り付け穴
for i in range(4):
    PARTS.append(dict(ref=f'H{i+1}', lib='Mechanical', sym='MountingHole', value='M2.5', fp='MountingHole:MountingHole_2.7mm_M2.5',
                      pins={}, block='MECH', mpn='', nobom=True))

# 電源の印（ERC 用）
PWR_FLAGS = ['GND', 'VSW', 'VBOOST']
