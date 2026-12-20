# 基板の層構成（黒いレジスト、白いシルク、金メッキ）を .kicad_pcb に書き足す。3D 表示や注文のときの色になる
import sys
p = sys.argv[1]
s = open(p).read()
STACK = '''    (stackup
      (layer "F.SilkS" (type "Top Silk Screen") (color "White"))
      (layer "F.Paste" (type "Top Solder Paste"))
      (layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01))
      (layer "F.Cu" (type "copper") (thickness 0.035))
      (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
      (layer "B.Cu" (type "copper") (thickness 0.035))
      (layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01))
      (layer "B.Paste" (type "Bottom Solder Paste"))
      (layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
      (copper_finish "ENIG")
      (dielectric_constraints no)
    )
'''
assert s.count('  (setup\n') == 1 and 'stackup' not in s
s = s.replace('  (setup\n', '  (setup\n' + STACK, 1)
open(p, 'w').write(s)
print('stackup added')
