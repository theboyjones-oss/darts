# Draws the fancy-dress crowd in the same flat, thick-outlined style as Dave from SpeedQuiz: his head, eyes, brows and mouth, new costumes.
# 36 people with 8 poses each, packed one after another. Usage: toons.py <front|back> <pixels per person> <out.png>
import sys,math,subprocess
SIDE,CW,OUT=sys.argv[1],int(sys.argv[2]),sys.argv[3]; F=SIDE=='front'; INK='#1E1B4B'; S=f'stroke="{INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
SK=['#F6CBA8','#C98A5E','#8A5636','#F9D8BC','#6B4430','#E0A67C']; PEOPLE=36; COLS=21 if F else 24
SKIN=[SK[i] for i in(0,1,3,3,0,2,5,0,4,3,1,0)]; HAIR=['#57534E','#2A211C','#7A4A22','#F5F1E8','#C9571C','#1C1512','#6B3D1D','#2B1D14','#1C1512','#F5F1E8','#FF4FA3','#8A8178']
SUIT=['#FFD23F','#F8FAFC','#F8FAFC','#E11D2E','#8B5E3C','#F59E0B','#7C3AED','#F8FAFC','#A16A43','#2563EB','#FACC15','#16A34A']
#        pirate    astronaut granny    cowboy    punk      penguin   frog      shark     strawb.   hot dog   hero      pharaoh   robot     clown     bunches   hijab     afro      beard     ginger    bee       chicken   cactus    diver     dartboard
SKIN+=['#C98A5E','#8A5636','#F9D8BC','#E0A67C','#F6CBA8','#F9D8BC','#C98A5E','#6B4430','#F6CBA8','#E0A67C','#6B4430','#B97A4E','#CBD5E1','#FDE9DA','#F9D8BC','#D9A074','#7A4A2E','#F0BE98','#FCE0CC','#8A5636','#F6CBA8','#E0A67C','#F9D8BC','#C98A5E']
HAIR+=['#1C1512','#1C1512','#C4B5FD','#5B3A22','#22C55E','#3F2A1C','#1C1512','#1C1512','#B45309','#57534E','#1C1512','#1C1512','#475569','#F97316','#FACC15','#2B1D14','#1C1512','#1F1A17','#EA580C','#1C1512','#92400E','#3F2A1C','#D6B370','#1C1512']
SUIT+=['#E11D2E','#F8FAFC','#F472B6','#DC2626','#27272A','#1F2340','#4ADE80','#64748B','#EF4444','#D9A05B','#0EA5E9','#FDE68A','#94A3B8','#A3E635','#FB7185','#7C3AED','#A21CAF','#B91C1C','#15803D','#FACC15','#F8FAFC','#16A34A','#1E293B','#111827']
BUILD={4:(1.1,1.02),6:(1,.96),9:(.95,1.02),2:(.95,.97),7:(1.12,.95),12:(1.04,1),13:(1.08,1),14:(.9,.84),15:(1,1.03),16:(.9,1.03),17:(1.08,.86),18:(1,.9),19:(1.1,1.03),20:(1.08,.92),21:(.92,1.03),22:(1.08,1.03),24:(1.06,1),25:(1,.95),26:(.9,.87),27:(.94,.92),28:(.97,.98),29:(1.18,.98),30:(.93,.95),31:(1.12,.9),32:(1.05,.92),33:(.95,1.03),34:(1,.98),35:(1.02,1)}
HOOD={17,18,19,31,32}; LASH={14,26,27,28,30}; BARE={10,16,28}
def p(d,fill,extra=''): return f'<path d="{d}" fill="{fill}" {S} {extra}/>'
def line(d,c,w=4,o=1): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def el(x,y,a,b,f,s=S): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{f}" {s}/>'
def star(x,y,r,f,s=''): return '<path d="M'+' '.join(f'{x+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5):.1f} {y-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5):.1f}' for i in range(10))+f'Z" fill="{f}" {s}/>'
BODY='M18 360V222Q20 160 100 155Q180 160 182 222V360Z'
def mouth(o):                                                              # Dave's own mouth, from closed smile to full shout
    if o<=.06: return f'<path d="M76 115Q100 134 124 115Z" fill="#8B1A2B" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/><path d="M81 117H119L116 122H84Z" fill="#fff"/>'
    w,oy=22,o*24; s=f'<path d="M{100-w} 115Q100 110 {100+w} 115Q{100+w*.85} {115+oy} 100 {117+oy}Q{100-w*.85} {115+oy} {100-w} 115Z" fill="#8B1A2B" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
    if oy>6: s+=f'<path d="M{105-w} 115.5L{95+w} 115.5 {93+w} 120 {107-w} 120Z" fill="#fff"/>'
    if oy>13: s+=f'<ellipse cx="100" cy="{112+oy}" rx="{w*.45}" ry="4" fill="#F87171"/>'
    return s
def face(k,o,look,ears=True):
    sk,h=SKIN[k],HAIR[k]; s=''
    if ears: s+=f'<circle cx="49" cy="100" r="11" fill="{sk}" {S}/><circle cx="151" cy="100" r="11" fill="{sk}" {S}/>'
    s+=el(100,95,52,55,sk if F else h)
    if not F: return s
    if k in(3,9): s+=p('M50 104Q46 172 100 190Q154 172 150 104Q132 116 122 106Q100 98 78 106Q68 116 50 104Z','#F8FAFC')+line('M72 140Q78 156 88 164M128 140Q122 156 112 164','#CBD5E1')
    if k==4: s+=p('M50 100Q44 156 78 170L100 188 122 170Q156 156 150 100Q132 114 122 105Q100 98 78 105Q68 114 50 100Z','#D9651F')+line('M76 140 84 160M124 140 116 160','#A84510')
    if k==29: s+=p('M49 98Q46 170 100 182Q154 170 151 98Q138 116 124 107Q100 98 76 107Q62 116 49 98Z',h)
    up=8*min(1,o); s+=f'<ellipse cx="80" cy="92" rx="11" ry="13" fill="#fff" stroke="{INK}" stroke-width="4"/><ellipse cx="120" cy="92" rx="11" ry="13" fill="#fff" stroke="{INK}" stroke-width="4"/><circle cx="{82+look}" cy="95" r="5" fill="{INK}"/><circle cx="{118+look}" cy="95" r="5" fill="{INK}"/>'
    if k not in(10,14,24): s+=line(f'M66 {74-up}Q80 {64-up} 92 {72-up}M108 {72-up}Q120 {64-up} 134 {74-up}',h if k not in(3,9) else '#CBD5E1',6)
    s+='<circle cx="64" cy="112" r="7" fill="#FF7A90" opacity=".45"/><circle cx="136" cy="112" r="7" fill="#FF7A90" opacity=".45"/>'
    if k in(1,11): s+=f'<g fill="{INK}" opacity=".45">'+''.join(f'<circle cx="{x}" cy="{y}" r="1.6"/>' for x,y in((70,132),(80,138),(120,138),(130,132),(68,124),(132,124)))+'</g>'
    s+=extras(k); s+=mouth(o)
    if k==15: s+=p('M100 106Q80 98 62 122Q84 126 100 114Q116 126 138 122Q120 98 100 106Z',h)
    if k==25: s+=el(100,104,12,12,'#EF4444')+f'<circle cx="96" cy="100" r="3.5" fill="#fff"/>'
    if k==29: s+=p('M100 108Q84 100 70 113Q84 120 100 114Q116 120 130 113Q116 100 100 108Z',h)
    if k in(2,7): s+=p('M100 106Q84 98 70 112Q84 120 100 113Q116 120 130 112Q116 98 100 106Z',h)
    if k in(3,9,4): s+=p('M100 107Q82 99 66 112Q84 121 100 113Q116 121 134 112Q118 99 100 107Z','#F8FAFC' if k!=4 else '#D9651F')
    if k==10: s+=f'<path d="M66 92H134" stroke="{INK}" stroke-width="5"/>'+star(79,93,24,'#0EA5E9',S)+star(121,93,24,'#0EA5E9',S)+line('M70 88 78 80M112 88 120 80','#fff',4)
    return s
def extras(k):                                                             # glasses, patches and freckles: what makes each face its own
    s=''
    if k in LASH: s+=f'<path d="M68 86l-8 -6M71 81l-6 -8M132 86l8 -6M129 81l6 -8" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
    if k==14: s+=''.join(f'<circle cx="{x}" cy="93" r="20" fill="#fff" fill-opacity=".18" stroke="#BE185D" stroke-width="5"/>' for x in(78,122))+line('M96 90Q100 86 104 90','#BE185D',5)+line('M66 68Q78 62 90 68M110 68Q122 62 134 68','#A78BFA',5)
    if k==29: s+=''.join(f'<rect x="{x}" y="76" width="38" height="32" rx="8" fill="#fff" fill-opacity=".15" stroke="{INK}" stroke-width="5.5"/>' for x in(59,103))+line('M97 90H103',INK,5)
    if k==12: s+=f'<path d="M50 66 148 112" stroke="{INK}" stroke-width="5"/><path d="M103 78Q122 72 138 84Q136 110 120 110Q104 106 103 78Z" fill="{INK}"/>'
    if k==22: s+=f'<path fill-rule="evenodd" d="M46 84Q72 68 100 82Q128 68 154 84Q150 112 124 110Q108 108 100 98Q92 108 76 110Q50 112 46 84ZM69 92a11 13 0 1 0 22 0a11 13 0 1 0 -22 0ZM109 92a11 13 0 1 0 22 0a11 13 0 1 0 -22 0Z" fill="#E11D2E" stroke="{INK}" stroke-width="4"/>'
    if k==30: s+='<g fill="#C2703D">'+''.join(f'<circle cx="{x}" cy="{y}" r="2"/>' for x,y in((62,104),(70,108),(76,103),(124,103),(130,108),(138,104),(68,115),(132,115)))+'</g>'
    if k==16: s+=f'<circle cx="100" cy="108" r="5" fill="none" stroke="#CBD5E1" stroke-width="3"/><circle cx="133" cy="72" r="3" fill="#CBD5E1"/>'
    if k==23: s+=line('M58 92 44 88M142 92 156 88',INK,6)
    if k==25: s+=f'<path d="M80 68V76M80 108V118M120 68V76M120 108V118" stroke="#2563EB" stroke-width="6" stroke-linecap="round"/>'
    if k==34: s+=f'<rect x="54" y="68" width="92" height="50" rx="20" fill="#7DD3FC" fill-opacity=".35" stroke="{INK}" stroke-width="13"/><rect x="54" y="68" width="92" height="50" rx="20" fill="none" stroke="#FACC15" stroke-width="6"/>'
    return s
WRAP={20:'M100 12Q196 18 186 140Q176 270 146 360H54Q24 270 14 140Q4 18 100 12Z',21:'M28 360V80Q28 -56 100 -56Q172 -56 172 80V360Z',33:'M26 360V100Q26 -30 100 -30Q174 -30 174 100V360Z'}
def body2(k,c):
    clip=lambda d,inner:f'<clipPath id="bo{k}"><path d="{d}"/></clipPath><path d="{d}" fill="{c}"/><g clip-path="url(#bo{k})">{inner}</g><path d="{d}" fill="none" {S}/>'
    B=lambda inner:clip(BODY,inner); collar=lambda f:(p('M78 156 100 186 122 156',f) if F else '')
    if k in WRAP:
        d=WRAP[k]
        if k==20: return clip(d,''.join(f'<path d="M{x} {y}q5 8 0 13q-5 -5 0 -13z" fill="#FEF08A"/>' for y in range(40,360,38) for x in range(24+(y//38%2)*19,190,38)))+p('M100 30Q60 44 34 18Q62 12 72 -2Q58 -18 60 -32Q84 -26 100 -8Q116 -26 140 -32Q142 -18 128 -2Q138 12 166 18Q140 44 100 30Z','#22A045')+line('M100 -6Q104 -26 114 -34','#15803D',8)
        if k==21: return clip(d,'')+p('M58 360V60Q58 -30 100 -30Q142 -30 142 60V360Z','#C2410C')+(line('M100 -14Q120 -4 100 8Q80 18 100 28M100 190Q124 206 100 222T100 254T100 286T100 318T100 350','#FACC15',9) if F else line('M100 -8Q122 8 100 24T100 56T100 88T100 120T100 152T100 184T100 216T100 248T100 280T100 312T100 344','#FACC15',9))
        return clip(d,''.join(line(f'M{x} -40V360','#15803D',4) for x in(54,100,146))+''.join(line(f'M{x-5} {y-5}l10 10M{x+5} {y-5}l-10 10','#FEF9C3',3) for y in range(-10,360,44) for x in(40,78,122,160)))+''.join(el(x,y,11,9,'#F472B6') for x,y in((88,-38),(112,-38),(100,-50),(100,-28)))+el(100,-39,7,7,'#FACC15')
    if k==12: return B(''.join(f'<rect x="0" y="{y}" width="200" height="20" fill="#F8FAFC"/>' for y in range(170,360,40))+(f'<path d="M0 140H64L84 360H0ZM200 140H136L116 360H200Z" fill="#3F3F46" stroke="{INK}" stroke-width="5"/>' if F else '<rect width="200" height="360" fill="#3F3F46"/>'))
    if k==13: return (p('M30 170H170V330H30Z','#CBD5E1') if not F else '')+B('')+(p('M34 150Q100 186 166 150L160 176Q100 204 40 176Z','#94A3B8')+f'<rect x="66" y="226" width="68" height="50" rx="8" fill="#CBD5E1" {S}/><circle cx="84" cy="244" r="7" fill="#E11D2E"/><circle cx="104" cy="244" r="7" fill="#22C55E"/><rect x="78" y="258" width="44" height="7" fill="#1D4ED8"/>' if F else f'<rect x="46" y="176" width="108" height="130" rx="16" fill="#94A3B8" {S}/><path d="M66 206H134M66 226H134" stroke="{INK}" stroke-width="5"/>')
    if k==14: return B((f'<path d="M76 150 100 360 124 150Z" fill="#FDF2F8" stroke="{INK}" stroke-width="5"/>' if F else ''))+(''.join(el(x,y,7,7,'#FFFBEB',f'stroke="{INK}" stroke-width="3"') for x,y in((66,164),(76,176),(88,184),(100,187),(112,184),(124,176),(134,164))) if F else '')
    if k==15: return B(''.join(f'<rect x="{x}" width="12" height="360" fill="#FCA5A5" opacity=".75"/>' for x in range(18,190,34))+''.join(f'<rect y="{y}" width="200" height="12" fill="#7F1D1D" opacity=".75"/>' for y in range(170,360,34)))+p('M58 158Q100 176 142 158L104 212Z','#FACC15')
    if k==16: return B(f'<path d="M66 150H134L122 360H78Z" fill="#F8FAFC"/>' if F else star(100,236,38,'#22C55E'))+(''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#CBD5E1"/>' for x,y in((44,190),(40,212),(38,234),(156,190),(160,212),(162,234))) if F else '')
    if k==17: return p(BODY,c)+(el(100,290,56,104,'#F8FAFC') if F else '')
    if k==18: return p(BODY,c)+(el(100,290,48,84,'#BBF7D0') if F else ''.join(el(x,y,13,11,'#16A34A','') for x,y in((60,220),(130,240),(90,290),(150,310))))
    if k==19: return p(BODY,c)+(el(100,296,46,92,'#F1F5F9') if F else p('M100 170L140 300H70Z','#475569'))
    if k==22: return p('M34 170Q-14 250 -4 360H204Q214 250 166 170Z','#E11D2E')+(p(BODY,c)+star(100,238,38,'#FACC15',S) if F else p('M30 160Q100 190 170 160L204 360H-4Z','#E11D2E'))
    if k==23: return p(BODY,c)+''.join(p(f'M{100-a} {150+b}Q100 {214+b*1.5} {100+a} {150+b}L{100+a-6} {166+b}Q100 {232+b*1.5} {100-a+6} {166+b}Z',f) for a,b,f in((74,34,'#1D4ED8'),(68,17,'#F59E0B'),(58,0,'#0EA5E9')))
    if k==24: return p('M30 360V180Q30 162 48 162H152Q170 162 170 180V360Z',c)+(f'<rect x="56" y="200" width="88" height="70" rx="8" fill="#1E293B" {S}/>'+line('M64 236H80L88 214 102 256 112 236H136','#4ADE80',5)+''.join(f'<circle cx="{x}" cy="294" r="8" fill="{f}" stroke="{INK}" stroke-width="4"/>' for x,f in((72,'#E11D2E'),(100,'#FACC15'),(128,'#0EA5E9'))) if F else ''.join(line(f'M66 {y}H134',INK,5) for y in(206,226,246)))
    if k==25: return B(''.join(el(x,y,13,13,f,'') for x,y,f in((50,220,'#E11D2E'),(100,246,'#2563EB'),(150,216,'#F97316'),(62,290,'#F97316'),(134,300,'#E11D2E'),(96,340,'#2563EB'))))+''.join(el(x,y,17,13,'#F8FAFC') for x,y in((52,166),(76,176),(100,180),(124,176),(148,166)))
    if k==26: return p(BODY,c)+(p('M100 280Q60 246 74 222Q90 208 100 228Q110 208 126 222Q140 246 100 280Z','#FFF1F2') if F else '')
    if k==27: return p(BODY,c)+line('M40 250Q100 270 160 250','#C4B5FD',6)
    if k==28: return B(''.join(star(24+(i*37)%160,170+(i*53)%180,6,'#F5D0FE') for i in range(26)))
    if k==29: return B('<rect y="250" width="200" height="16" fill="#FACC15"/><path d="M0 150H52L30 260H0ZM200 150H148L170 260H200Z" fill="#111827"/>')+collar('#FACC15')
    if k==30: return p(BODY,c)+(p('M70 156Q100 200 130 156L124 150H76Z',SKIN[k])+line('M66 158Q100 210 134 158','#FACC15',5) if F else '')
    if k==31: return B(''.join(f'<rect y="{y}" width="200" height="26" fill="{INK}"/>' for y in range(196,360,52)))+(''.join(el(x,240,44,30,'#E0F2FE') for x in(40,160)) if not F else '')
    if k==32: return p(BODY,c)+''.join(line(f'M{x} {y}q10 12 20 0','#CBD5E1',5) for y in range(210,350,32) for x in range(44+(y//32%2)*18,150,38))
    if k==34: return B('<path d="M0 150H48L64 360H0ZM200 150H152L136 360H200Z" fill="#FACC15"/>')+(line('M100 176V350','#94A3B8',5) if F else ''.join(f'<rect x="{x}" y="180" width="42" height="150" rx="20" fill="#F97316" {S}/>' for x in(54,104)))
    return p(BODY,c)
def body(k):
    c=SUIT[k]
    if k>11: return body2(k,c)
    if k==0: return p('M22 360Q10 200 34 96Q48 18 104 -34L132 -30Q170 40 172 110Q190 210 178 360Z',c)+line('M58 60Q92 10 112 -20M150 60Q142 10 124 -20M44 190Q36 260 44 350M156 190Q164 260 158 350','#E0A100',5)+p('M102 -34 108 -58 128 -56 134 -31Z','#7A4A22')
    if k==5:
        s=p('M100 14Q172 20 178 150Q190 260 172 360H28Q10 260 22 150Q28 20 100 14Z',c)+'<clipPath id="pa"><path d="M100 14Q172 20 178 150Q190 260 172 360H28Q10 260 22 150Q28 20 100 14Z"/></clipPath><g clip-path="url(#pa)">'+''.join(line(f'M{x} 0L{x+360} 360M{x+360} 0L{x} 360','#C46A05',4) for x in range(-360,220,40))+'</g>'
        return s+''.join(p(d,'#22A045') for d in('M100 26Q40 0 26 -34Q70 -24 100 22Z','M100 26Q160 0 174 -34Q130 -24 100 22Z','M100 26Q58 -20 62 -62Q92 -38 100 20Z','M100 26Q142 -20 138 -62Q108 -38 100 20Z','M100 28Q82 -30 100 -78Q118 -30 100 28Z'))
    if k==8: return p(BODY,c)+(el(100,286,46,74,'#F3D3A5') if F else el(100,330,16,16,'#F3D3A5'))
    s=p(BODY,c); clip=lambda inner:f'<clipPath id="bo{k}"><path d="{BODY}"/></clipPath><g clip-path="url(#bo{k})">{inner}</g><path d="{BODY}" fill="none" {S}/>'
    if k==1: s+=(f'<text x="100" y="262" font-family="DaveNum" font-size="66" text-anchor="middle" fill="#E11D2E">T20</text>' if F else '')+line('M70 160Q100 182 130 160','#CBD5E1',5)
    if k==2: s+=clip(''.join(f'<rect x="{x}" y="150" width="15" height="220" fill="{INK}"/>' for x in range(22,190,31)))+(p('M80 156 100 184 120 156','#F8FAFC') if F else '')
    if k==3: s+=clip(f'<rect x="0" y="290" width="200" height="26" fill="{INK}"/>'+(f'<rect x="88" y="155" width="24" height="210" fill="#F8FAFC"/><rect x="80" y="284" width="40" height="38" rx="5" fill="#FFD23F" stroke="{INK}" stroke-width="5"/>' if F else ''))
    if k==4: s+=p('M14 236Q24 158 100 152Q176 158 186 236Q170 226 158 242Q144 228 130 246Q114 232 100 250Q86 232 70 246Q56 228 42 242Q30 226 14 236Z','#E7DCC8')+(line('M100 260V350','#5B3A22',5) if F else '')
    if k==6: s+=p('M22 228Q26 156 100 152Q174 156 178 228Q140 252 100 252Q60 252 22 228Z','#F8FAFC')+''.join(f'<path d="M{x} {y}l-4 12h8z" fill="{INK}"/>' for x,y in((48,200),(72,224),(100,228),(128,224),(152,200)))+(line('M100 254V360','#FFD23F',9) if F else '')
    if k==7 and F: s+=line('M100 186V360','#CBD5E1',4)+''.join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{INK}"/>' for x in(78,122) for y in(222,256,290,324))+p('M66 158Q100 186 134 158L128 180Q100 200 72 180Z','#E11D2E')
    if k==7 and not F: s+=p('M66 158Q100 176 134 158L128 176Q100 190 72 176Z','#E11D2E')
    if k==9: s+=''.join(star(x,y,9,'#FFD23F') for x,y in((48,230),(152,250),(60,300),(140,320),(36,340),(164,190)))
    if k==10: s+=line('M70 160Q100 186 130 160','#CA8A04',6)
    if k==11: s+=clip('<rect x="0" y="236" width="200" height="22" fill="#FFD23F"/><rect x="0" y="276" width="200" height="22" fill="#FFD23F"/>')+(p('M82 156 100 182 118 156','#F8FAFC') if F else '')
    return s
def neck(k): return '' if k in(0,5,8,20,21,33,35,13) or k in HOOD else f'<rect x="88" y="128" width="24" height="34" fill="{SKIN[k]}" {S}/>'
def head2(k,o,look):
    c=SUIT[k]; inner=lambda z,y=98,ears=False:(f'<g transform="translate(100 {y}) scale({z}) translate(-100 -95)">{face(k,o,look,ears)}</g>' if F else ''); hair='M47 88Q40 40 96 36Q152 36 154 88Q146 66 118 62Q84 66 62 62Q52 70 47 88Z'
    if k==20: return inner(.84,112)
    if k==21: return inner(.74,92)
    if k==33: return inner(.84,94)
    if k==13: return el(100,86,82,82,'#F8FAFC')+(el(100,92,64,64,'#1E3A8A')+inner(.96,96)+line('M56 58Q66 44 80 40','#fff',7,.8) if F else f'<rect x="60" y="60" width="80" height="16" rx="8" fill="#E11D2E" {S}/>')+f'<rect x="8" y="72" width="20" height="38" rx="8" fill="#E11D2E" {S}/><rect x="172" y="72" width="20" height="38" rx="8" fill="#E11D2E" {S}/>'
    if k==35:
        q=''; R=[(96,'#111827',0),(86,0,1),(58,0,2),(50,0,1)]
        def ring(a,b,f1,f2): return ''.join(f'<path d="M{100+a*math.sin(t):.1f} {92-a*math.cos(t):.1f}A{a} {a} 0 0 1 {100+a*math.sin(t+w):.1f} {92-a*math.cos(t+w):.1f}L{100+b*math.sin(t+w):.1f} {92-b*math.cos(t+w):.1f}A{b} {b} 0 0 0 {100+b*math.sin(t):.1f} {92-b*math.cos(t):.1f}Z" fill="{f1 if i%2 else f2}"/>' for i in range(20) for w in(math.pi/10,) for t in(i*w-w/2,))
        q=el(100,92,98,98,'#111827')+(ring(88,78,'#22A045','#E11D2E')+ring(78,40,'#FDE9C9','#27272A')+f'<circle cx="100" cy="92" r="88" fill="none" stroke="#CBD5E1" stroke-width="2"/>'+inner(.86,96) if F else f'<circle cx="100" cy="92" r="80" fill="none" stroke="#374151" stroke-width="6"/>'); return q
    if k in HOOD:
        s=''
        if k==18: s+=''.join(el(x,24,25,25,c)+(el(x,22,14,14,'#fff')+f'<circle cx="{x+look}" cy="24" r="7" fill="{INK}"/>' if F else '') for x in(58,142))
        if k==32: s+=p('M70 34Q58 0 80 -8Q86 -30 102 -18Q122 -30 124 -6Q142 2 130 34Z','#E11D2E')
        if k==31: s+=line('M76 30Q66 0 46 -10M124 30Q134 0 154 -10',INK,6)+el(46,-12,9,9,'#FACC15')+el(154,-12,9,9,'#FACC15')
        if k==19: s+=p('M84 34Q100 -40 142 -52Q128 -8 134 34Z',c)
        s+=el(100,92,70,72,c if k!=31 else '#27272A')
        if not F: return s
        if k==17: s+=el(100,104,58,56,'#F8FAFC','')
        s+=inner(.86,104)
        if k==17: s+=p('M80 48Q100 38 120 48L100 68Z','#F59E0B')+''.join(f'<circle cx="{x}" cy="38" r="6" fill="#fff"/>' for x in(74,126))
        if k==32: s+=p('M84 46H116L100 68Z','#F59E0B')+''.join(f'<circle cx="{x}" cy="38" r="5" fill="{INK}"/>' for x in(72,128))
        if k==19: s+=''.join(f'<path d="M{100+54*math.sin(a):.1f} {104-54*math.cos(a):.1f}L{100+36*math.sin(a+.17):.1f} {104-38*math.cos(a+.17):.1f}L{100+54*math.sin(a+.34):.1f} {104-54*math.cos(a+.34):.1f}Z" fill="#fff" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>' for a in [-.85+.34*i for i in range(5)])+''.join(f'<circle cx="{x}" cy="42" r="6" fill="{INK}"/>' for x in(56,144))
        return s
    if k==24: return line('M100 34V2',INK,6)+el(100,-4,11,11,'#E11D2E')+f'<rect x="26" y="78" width="18" height="38" rx="5" fill="#64748B" {S}/><rect x="156" y="78" width="18" height="38" rx="5" fill="#64748B" {S}/><rect x="40" y="32" width="120" height="118" rx="18" fill="#CBD5E1" {S}/>'+(''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#64748B"/>' for x in(54,146) for y in(46,136))+face(k,o,look,False).split('</ellipse>')[0].replace(el(100,95,52,55,SKIN[k]),'') if F else ''.join(line(f'M70 {y}H130','#64748B',6) for y in(70,90,110)))
    s=''
    if k==26: s+=''.join(p(f'M{100+a*46} 60Q{100+a*98} 40 {100+a*92} 104Q{100+a*90} 142 {100+a*74} 146Q{100+a*66} 110 {100+a*50} 92Z',HAIR[k])+el(100+a*54,64,9,9,'#F472B6') for a in(-1,1))
    if k==28: s+=el(100,72,88,80,HAIR[k])
    if k==30: s+=p('M44 90Q30 10 100 14Q170 10 156 90Q168 150 176 206Q150 220 132 204H68Q50 220 24 206Q32 150 44 90Z',HAIR[k])
    if k==14: s+=''.join(el(round(100+58*math.cos(a)),round(74+52*math.sin(a)),24,22,HAIR[k]) for a in [i*2*math.pi/12 for i in range(12)] if not(F and math.sin(a)>.75))+f'<ellipse cx="100" cy="72" rx="60" ry="54" fill="{HAIR[k]}"/>'
    if k==25: s+=''.join(el(x,y,25,24,HAIR[k]) for x,y in((38,66),(30,94),(162,66),(170,94)))
    if k==23: s+=p('M44 40Q100 -4 156 40Q176 100 184 190H138L132 60H68L62 190H16Q24 100 44 40Z','#F59E0B')+''.join(line(d,'#1D4ED8',8) for d in('M34 90 60 92','M28 116 60 116','M24 142 60 142','M22 168 60 168','M166 90 140 92','M172 116 140 116','M176 142 140 142','M178 168 140 168'))
    if k in(27,):
        s+=p('M100 16Q172 18 168 96Q172 150 150 176Q100 206 50 176Q28 150 32 96Q28 18 100 16Z','#14B8A6'); return s+(inner(.86,98)+line('M52 158Q100 192 150 156','#0F766E',5) if F else line('M60 60Q100 90 140 60M52 158Q100 186 150 156','#0F766E',5))
    s+=face(k,o,look)
    if not F and k in(23,): s+=p('M44 40Q100 -4 156 40L170 190Q100 210 30 190Z','#F59E0B')+''.join(line(f'M40 {y}H160','#1D4ED8',8) for y in range(50,190,26))
    if not F and k==30: s+=p('M46 90Q40 30 100 30Q160 30 154 90L166 200Q100 220 34 200Z',HAIR[k])
    if not F and k==28: s+=el(100,72,88,80,HAIR[k])
    if not F and k==14: s+=el(100,78,64,60,HAIR[k])
    if F and k in(15,22,34,12): s+=p(hair,HAIR[k])
    if k==12: s+=p('M46 66Q44 34 100 32Q156 34 154 66Q100 52 46 66Z','#E11D2E')+p('M14 46Q40 40 52 8Q100 -50 148 8Q160 40 186 46Q150 70 100 44Q50 70 14 46Z',INK)+(f'<circle cx="100" cy="6" r="13" fill="#F8FAFC"/><circle cx="95" cy="5" r="3" fill="{INK}"/><circle cx="105" cy="5" r="3" fill="{INK}"/><path d="M95 16V21M100 16V22M105 16V21" stroke="#F8FAFC" stroke-width="4"/><path d="M80 22 120 32M120 22 80 32" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round"/>' if F else '')+(el(152,116,6,6,'none',f'stroke="#FACC15" stroke-width="4"') if F else '')
    if k==14 and F: s+=''.join(el(x,y,20,17,HAIR[k]) for x,y in((58,48),(84,38),(112,38),(140,48)))
    if k==15: s+=p('M4 52Q40 40 60 44Q58 -16 80 -20Q100 -8 120 -20Q142 -16 140 44Q160 40 196 52Q170 76 100 66Q30 76 4 52Z','#A16207')+line('M60 36Q100 48 140 36','#451A03',9)
    if k==16: s+=p('M84 48Q66 20 62 -18L80 -2 82 -42 98 -14 108 -50 118 -10 134 -34 132 4 142 -4Q136 30 118 48Q100 40 84 48Z','#22C55E')+line('M92 30 88 0M104 30 106 -8M114 32 120 6','#15803D',4)
    if k==22 and F: s+=p('M84 46Q100 20 124 34Q112 36 112 50Z',HAIR[k])
    if k==23: s+=p('M46 66Q48 26 100 22Q152 26 154 66Q100 44 46 66Z','#F59E0B')+line('M60 48Q100 30 140 48','#1D4ED8',7)+(p('M94 40Q84 14 100 2Q116 14 106 40Z','#22C55E') if F else '')
    if k==25: s+=p('M84 34 100 -28 116 34Q100 42 84 34Z','#2563EB')+el(100,-30,9,9,'#FACC15')+el(100,34,24,8,'#FACC15')
    if k==26: s+=p('M47 90Q38 34 100 32Q162 34 153 90Q148 64 130 58Q116 70 92 60Q66 66 47 90Z' if F else 'M47 100Q38 34 100 32Q162 34 153 100Q100 150 47 100Z',HAIR[k])
    if k==28 and F: s+=p('M50 76Q56 34 100 36Q144 34 150 76Q126 54 100 56Q74 54 50 76Z',HAIR[k])+''.join(el(x,122,11,13,'none',f'stroke="#FACC15" stroke-width="5"') for x in(46,154))+line('M44 58Q100 28 156 58','#FACC15',9)
    if k==29: s+=line('M74 52Q84 46 94 48','#fff',5,.7)
    if k==30 and F: s+=p('M47 92Q38 32 100 30Q162 32 153 92Q150 62 108 48Q82 70 47 92Z',HAIR[k])
    if k==34: s+=line('M150 124Q176 118 174 80V4',INK,17)+line('M150 124Q176 118 174 80V4','#FACC15',9)+line('M174 14V0','#EF4444',9)
    return s
def head(k,o,look):
    if k>11: return head2(k,o,look)
    if k==0: return f'<g transform="translate(100 95) scale(.86) translate(-100 -95)">{face(k,o,look,False)}</g>' if F else ''
    if k==5: return f'<g transform="translate(100 104) scale(.84) translate(-100 -95)">{face(k,o,look,False)}</g>' if F else ''
    if k==8:
        s=''.join(el(x,40,21,21,SUIT[8])+(el(x,42,10,10,'#F3D3A5','') if F else '') for x in(50,150))+el(100,92,68,70,SUIT[8]); return s+(f'<g transform="translate(100 98) scale(.9) translate(-100 -95)">{face(k,o,look,False)}</g>' if F else '')
    s=''
    if k==10:
        b=[(100+66*math.cos(a),76+62*math.sin(a)) for a in [i*2*math.pi/14 for i in range(14)]]; s+=''.join(el(round(x),round(y),24,24,'#FF4FA3') for x,y in b if not(F and y>118))+f'<ellipse cx="100" cy="76" rx="68" ry="62" fill="#FF4FA3"/>'+line('M58 30Q70 20 82 26M120 22Q136 24 144 36M44 66Q42 54 50 46M150 60Q158 66 156 78','#FF9CCB',5)
        return s+(face(k,o,look) if F else '')
    s+=face(k,o,look)
    if F and k in(1,2,6,7,11): s+=p('M47 88Q40 40 96 36Q152 36 154 88Q146 66 118 62Q84 66 62 62Q52 70 47 88Z',HAIR[k])
    if k==1: s+=p('M36 48Q100 66 164 48L160 34Q100 48 40 34Z','#F97316')+p('M54 40 92 -62H108L146 40Q100 54 54 40Z','#F97316')+p('M69 4 80 -26H120L131 4Q100 14 69 4Z','#F8FAFC')
    if k==2: s+=p('M46 66Q44 18 100 16Q156 18 154 66Q100 50 46 66Z',INK)+(p('M52 62Q100 40 148 62Q152 76 146 78Q100 58 54 78Q48 74 52 62Z','#312E81') if F else '')+f'<circle cx="100" cy="17" r="6" fill="#312E81" {S}/>'
    if k==3: s+=p('M50 56Q56 -6 112 -22Q164 -24 172 34Q152 8 138 20Q150 40 150 56Z','#E11D2E')+f'<rect x="40" y="46" width="120" height="25" rx="12" fill="#F8FAFC" {S}/><circle cx="173" cy="42" r="15" fill="#F8FAFC" {S}/>'
    if k==4: s+=p('M40 52Q0 40 6 -10Q26 18 56 26Z','#FEF3C7')+p('M160 52Q200 40 194 -10Q174 18 144 26Z','#FEF3C7')+p('M44 66Q44 6 100 4Q156 6 156 66Q100 50 44 66Z','#94A3B8')+p('M92 5H108V56H92Z','#FBBF24')+p('M42 68Q100 50 158 68L156 54Q100 36 44 54Z','#FBBF24')
    if k==6: s+=p('M46 54 40 -4 68 22 84 -14 100 18 116 -14 132 22 160 -4 154 54Q100 42 46 54Z','#FBBF24')+''.join(f'<circle cx="{x}" cy="{y}" r="6" fill="{c}" stroke="{INK}" stroke-width="3.5"/>' for x,y,c in((40,-6,'#E11D2E'),(84,-16,'#0EA5E9'),(116,-16,'#0EA5E9'),(160,-6,'#E11D2E'),(100,34,'#E11D2E'),(72,38,'#22A045'),(128,38,'#22A045')))
    if k==7: s+=p('M56 56 50 14Q22 4 38 -22Q56 -42 76 -30Q100 -52 124 -30Q148 -42 164 -20Q176 6 150 14L144 56Q100 44 56 56Z','#F8FAFC')+line('M80 44 76 16M120 44 124 16M100 42V16','#CBD5E1',4)
    if k==9: s+=p('M52 50Q70 -20 118 -66Q124 -30 122 -18Q142 10 148 50Z','#2563EB')+p('M20 58Q100 24 180 58Q160 74 100 66Q40 74 20 58Z','#1D4ED8')+star(92,18,11,'#FFD23F')+star(118,-10,8,'#FFD23F')+star(124,34,8,'#FFD23F')
    if k==11: s+=p('M42 66Q38 22 100 18Q160 20 158 62Q100 50 42 66Z','#64748B')+(p('M48 62Q100 40 152 60Q164 74 152 78Q100 58 50 80Q38 74 48 62Z','#475569') if F else '')+line('M70 32Q90 24 112 28','#94A3B8',4)
    return s
# hands and elbows, left then right, on a 200 x 300 card; head tilt; mouth; lift
P=[((52,262,30,226),(148,262,170,226),2,0,0),((50,258,28,224),(150,258,172,224),-2,.25,3),((66,226,34,248),(134,226,166,248),2,.55,2),((92,216,44,250),(108,216,156,250),-2,.7,0),((30,56,34,132),(170,56,166,132),4,1,6),((60,40,40,118),(140,40,160,118),-4,.95,0),((62,238,26,238),(158,42,166,124),-6,1,5),((42,42,34,124),(138,238,174,238),6,1,5)]
K=.72; T=f'translate(100 {128}) scale({K}) translate(-100 -95)'
def arm(k,h,sx,fist,up):
    x,y,ex,ey=h; a,b=(62,206) if sx<0 else (138,206); c=SUIT[k]; sleeve=c; d=f'M{a} {b}Q{ex} {ey} {x} {y}'; s=f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="29" stroke-linecap="round"/>'
    bare=k in BARE; s+=f'<path d="{d}" fill="none" stroke="{SKIN[k] if bare else sleeve}" stroke-width="22" stroke-linecap="round"/>'
    if bare: mx,my=.25*a+.5*ex+.25*x,.25*b+.5*ey+.25*y; mx,my=a+(mx-a)*.55,b+(my-b)*.55; s+=f'<path d="M{a} {b}L{mx} {my}" stroke="{INK}" stroke-width="32"/><path d="M{a} {b}L{mx} {my}" stroke="{c}" stroke-width="25" stroke-linecap="round"/>'
    if k in(3,6,13,14,22,25): s+=f'<circle cx="{x+(ex-x)*.16}" cy="{y+(ey-y)*.16}" r="15.5" fill="#F8FAFC" stroke="{INK}" stroke-width="3.6"/>'
    st=f'stroke="{INK}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round"'; sk=SKIN[k] if F or True else ''
    if fist: s+=f'<circle cx="{x}" cy="{y}" r="14" fill="{sk}" {st}/>'+(f'<path d="M{x-6} {y-7}v9M{x} {y-8}v10M{x+6} {y-7}v9" {st} stroke-width="2.6" fill="none"/>' if F else '')
    else:
        g=-1 if up else 1; s+=f'<g transform="translate({x} {y}) rotate({(sx*14 if up else -sx*12)})">'+''.join(f'<path d="M{dx*.55} 0L{dx} {g*(21-abs(dx)*.32)}" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>' for dx in(-9,-3,3,9))+f'<path d="M0 0L{-sx*15} {g*5}" stroke="{INK}" stroke-width="12.5" stroke-linecap="round"/><circle r="13" fill="{sk}" {st}/>'+''.join(f'<path d="M{dx*.55} 0L{dx} {g*(21-abs(dx)*.32)}" stroke="{sk}" stroke-width="6.4" stroke-linecap="round"/>' for dx in(-9,-3,3,9))+f'<path d="M0 0L{-sx*15} {g*5}" stroke="{sk}" stroke-width="6.8" stroke-linecap="round"/><circle r="10" fill="{sk}"/></g>'
    return s
def fan(k,q):
    L,Rr,tilt,o,lift=P[q]; look=(-1.5,1.5,0,0,2,-2,2,-2)[q]
    if k==11: x,y,r=[(100,256,2),(102,254,-2),(100,232,3),(100,228,-3),(98,62,4),(102,56,-4),(108,60,9),(92,60,-9)][q]; L,Rr=(x-52,y+6,24,(y+206)/2+8),(x+52,y+6,176,(y+206)/2+8)
    arms=arm(k,L,-1,q==7 or k==11,L[1]<150)+arm(k,Rr,1,q==6 or k==11,Rr[1]<150); s=''
    pint=k in(4,7) and q in(0,1)
    if not F: s+=arms
    s+=f'<g transform="{T}">{body(k)}{neck(k)}</g><g transform="rotate({tilt} 100 170)"><g transform="{T}">{head(k,o,look)}</g></g>'
    if F:
        s+=arms
        if pint: x,y=Rr[0]-2,Rr[1]-24; s+=f'<path d="M{x-15} {y-16}h30l-3 42h-24z" fill="#F59E0B" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/><path d="M{x-17} {y-14}q-3 -12 9 -11q8 -9 16 0q12 -1 9 11z" fill="#fff" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
    if k==11: s+=f'<g transform="translate({x} {y}) rotate({r})"><rect x="-56" y="-34" width="112" height="66" rx="7" fill="#fff" stroke="{INK}" stroke-width="4.5"/><text y="21" font-family="DaveNum" font-size="62" text-anchor="middle" fill="#E11D2E">180</text></g>'
    a,b=BUILD.get(k,(1,1)); return f'<g transform="translate(100 {300-lift}) scale({a} {b}) translate(-100 -300)">{s}</g>'
cells=''.join(f'<svg x="{(k*8+q)%COLS*200}" y="{(k*8+q)//COLS*300}" width="200" height="300" viewBox="0 0 200 300">{fan(k,q).replace("url(#",f"url(#q{q}").replace("clipPath id=\"",f"clipPath id=\"q{q}")}</svg>' for q in range(8) for k in range(PEOPLE)); ROWS=-(-PEOPLE*8//COLS)
import base64; font=base64.b64encode(open('/home/claude/darts/www/fonts/barlow-condensed-latin-700-normal.woff2','rb').read()).decode()
W,H=CW*COLS,int(CW*1.5)*ROWS; html=f'<style>@font-face{{font-family:DaveNum;font-weight:700;src:url(data:font/woff2;base64,{font})}}body{{margin:0;background:transparent}}text{{font-weight:700}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {COLS*200} {ROWS*300}">{cells}</svg>'
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport=dict(width=W,height=H)); g.set_content(html); g.evaluate('document.fonts.load("700 40px DaveNum")'); g.wait_for_timeout(400); g.screenshot(path=OUT,omit_background=True); b.close()
