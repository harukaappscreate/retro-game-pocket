# rev 0.3 の仕上げ（KiCad 10 で 3D 画像を見てから直したところ）
#  - J1 の文字を Q3 の上から「BATT」の右へ移す（横向き）
#  - 3D モデルの場所を KiCad 10 のライブラリの名前に合わせる（ボタン・microSD・JST・コイル）
# 使い方：/usr/bin/python3 touchup.py <入力.kicad_pcb> <出力.kicad_pcb>
import sys
import pcbnew

src, dst = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(src)
t = b.FindFootprintByReference('J1').Reference()
t.SetTextAngle(pcbnew.EDA_ANGLE(90.0, pcbnew.DEGREES_T))   # 部品が -90 度なので、見た目は横向き
t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(37.0), pcbnew.FromMM(143.2)))
pcbnew.SaveBoard(dst, b)

K6, K7, K10 = '${KICAD6_3DMODEL_DIR}', '${KICAD7_3DMODEL_DIR}', '${KICAD10_3DMODEL_DIR}'
REP = {
    K6 + '/Button_Switch_SMD.3dshapes/SW_SPST_PTS645.wrl': K10 + '/Button_Switch_SMD.3dshapes/SW_SPST_PTS645Sx43SMTR92.step',
    K6 + '/Connector_Card.3dshapes/microSD_HC_Molex_104031-0811.wrl': K10 + '/Connector_Card.3dshapes/microSD_HC_Molex_104031-0811.step',
    K7 + '/Connector_JST.3dshapes/JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal.wrl': K10 + '/Connector_JST.3dshapes/JST_PH_S2B-PH-SM4-TB_1x02-1MP_P2.00mm_Horizontal.step',
    K6 + '/Inductor_SMD.3dshapes/L_Taiyo-Yuden_NR-50xx.wrl': K10 + '/Inductor_SMD.3dshapes/L_Taiyo-Yuden_NR-50xx.step',
}
s = open(dst, encoding='utf-8').read()
for k, v in REP.items():
    s = s.replace(k, v)
open(dst, 'w', encoding='utf-8').write(s)
