# M5Stack の Stamp-P4 フットプリント（KiCad 9 形式）から、パッドと外形線だけを KiCad 7 形式に写す
from sexp import *
fp=parse(open('/home/claude/rbj/ref/Stamp-P4.kicad_mod').read())[0]
out=[Sym('footprint'),'Stamp-P4',[Sym('version'),Sym('20221018')],[Sym('generator'),Sym('pcbnew')],[Sym('layer'),'F.Cu'],
     [Sym('descr'),'M5Stack Stamp-P4 (S013), SMT castellated. Pads copied from M5Stack M5_Hardware Stamp-P4.kicad_mod'],
     [Sym('attr'),Sym('smd')],
     [Sym('fp_text'),Sym('reference'),'REF**',[Sym('at'),0,-16.2],[Sym('layer'),'F.SilkS'],[Sym('effects'),[Sym('font'),[Sym('size'),1,1],[Sym('thickness'),0.15]]]],
     [Sym('fp_text'),Sym('value'),'Stamp-P4',[Sym('at'),0,16.5],[Sym('layer'),'F.Fab'],[Sym('effects'),[Sym('font'),[Sym('size'),1,1],[Sym('thickness'),0.15]]]]]
def line(x1,y1,x2,y2,layer,w):
    return [Sym('fp_line'),[Sym('start'),x1,y1],[Sym('end'),x2,y2],[Sym('stroke'),[Sym('width'),w],[Sym('type'),Sym('solid')]],[Sym('layer'),layer]]
for e in find(fp,'fp_line'):
    if find1(e,'layer')[1]=='F.SilkS':
        s=find1(e,'start'); en=find1(e,'end')
        out.append(line(float(s[1]),float(s[2]),float(en[1]),float(en[2]),'F.SilkS',0.12))
# 本体の外形（22.0 x 29.8）と、部品どうしの間隔用の枠
W,H=22.0,29.8
for (a,b,c,d) in [(-W/2,-H/2,W/2,-H/2),(W/2,-H/2,W/2,H/2),(W/2,H/2,-W/2,H/2),(-W/2,H/2,-W/2,-H/2)]:
    out.append(line(a,b,c,d,'F.Fab',0.1))
cw,ch=W/2+0.6,H/2+0.3
for (a,b,c,d) in [(-cw,-ch,cw,-ch),(cw,-ch,cw,ch),(cw,ch,-cw,ch),(-cw,ch,-cw,-ch)]:
    out.append(line(a,b,c,d,'F.CrtYd',0.05))
for p in find(fp,'pad'):
    at=find1(p,'at'); sz=find1(p,'size'); ly=find1(p,'layers')
    out.append([Sym('pad'),p[1],Sym('smd'),Sym('rect'),[Sym('at')]+[float(v) for v in at[1:]],[Sym('size'),float(sz[1]),float(sz[2])],[Sym('layers')]+[str(v) for v in ly[1:]]])
open('/home/claude/rbj/proj/lib/HandheldParts.pretty/Stamp-P4.kicad_mod','w').write(dump(out)+'\n')
print('pads',len(find(fp,'pad')))
