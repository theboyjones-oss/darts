# Draws the fancy-dress crowd in the same flat, thick-outlined style as Dave from SpeedQuiz: his head, eyes, brows and mouth, new costumes.
# 12 people across, 8 poses down. Usage: toons.py <front|back> <pixels per person> <out.png>
import sys,math,subprocess
SIDE,CW,OUT=sys.argv[1],int(sys.argv[2]),sys.argv[3]; F=SIDE=='front'; INK='#1E1B4B'; S=f'stroke="{INK}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
SK=['#F6CBA8','#C98A5E','#8A5636','#F9D8BC','#6B4430','#E0A67C']; PEOPLE=12
SKIN=[SK[i] for i in(0,1,3,3,0,2,5,0,4,3,1,0)]; HAIR=['#57534E','#2A211C','#7A4A22','#F5F1E8','#C9571C','#1C1512','#6B3D1D','#2B1D14','#1C1512','#F5F1E8','#FF4FA3','#8A8178']
SUIT=['#FFD23F','#F8FAFC','#F8FAFC','#E11D2E','#8B5E3C','#F59E0B','#7C3AED','#F8FAFC','#A16A43','#2563EB','#FACC15','#16A34A']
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
    up=8*min(1,o); s+=f'<ellipse cx="80" cy="92" rx="11" ry="13" fill="#fff" stroke="{INK}" stroke-width="4"/><ellipse cx="120" cy="92" rx="11" ry="13" fill="#fff" stroke="{INK}" stroke-width="4"/><circle cx="{82+look}" cy="95" r="5" fill="{INK}"/><circle cx="{118+look}" cy="95" r="5" fill="{INK}"/>'
    if k!=10: s+=line(f'M66 {74-up}Q80 {64-up} 92 {72-up}M108 {72-up}Q120 {64-up} 134 {74-up}',h if k not in(3,9) else '#CBD5E1',6)
    s+='<circle cx="64" cy="112" r="7" fill="#FF7A90" opacity=".45"/><circle cx="136" cy="112" r="7" fill="#FF7A90" opacity=".45"/>'
    if k in(1,11): s+=f'<g fill="{INK}" opacity=".45">'+''.join(f'<circle cx="{x}" cy="{y}" r="1.6"/>' for x,y in((70,132),(80,138),(120,138),(130,132),(68,124),(132,124)))+'</g>'
    s+=mouth(o)
    if k in(2,7): s+=p('M100 106Q84 98 70 112Q84 120 100 113Q116 120 130 112Q116 98 100 106Z',h)
    if k in(3,9,4): s+=p('M100 107Q82 99 66 112Q84 121 100 113Q116 121 134 112Q118 99 100 107Z','#F8FAFC' if k!=4 else '#D9651F')
    if k==10: s+=f'<path d="M66 92H134" stroke="{INK}" stroke-width="5"/>'+star(79,93,24,'#0EA5E9',S)+star(121,93,24,'#0EA5E9',S)+line('M70 88 78 80M112 88 120 80','#fff',4)
    return s
def body(k):
    c=SUIT[k]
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
def neck(k): return '' if k in(0,5,8) else f'<rect x="88" y="128" width="24" height="34" fill="{SKIN[k]}" {S}/>'
def head(k,o,look):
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
    bare=k==10; s+=f'<path d="{d}" fill="none" stroke="{SKIN[k] if bare else sleeve}" stroke-width="22" stroke-linecap="round"/>'
    if bare: mx,my=.25*a+.5*ex+.25*x,.25*b+.5*ey+.25*y; mx,my=a+(mx-a)*.55,b+(my-b)*.55; s+=f'<path d="M{a} {b}L{mx} {my}" stroke="{INK}" stroke-width="32"/><path d="M{a} {b}L{mx} {my}" stroke="{c}" stroke-width="25" stroke-linecap="round"/>'
    if k in(3,6): s+=f'<circle cx="{x+(ex-x)*.16}" cy="{y+(ey-y)*.16}" r="15.5" fill="#F8FAFC" stroke="{INK}" stroke-width="3.6"/>'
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
    return f'<g transform="translate(0 {-lift})">{s}</g>'
cells=''.join(f'<svg x="{(k if F else 11-k)*200}" y="{q*300}" width="200" height="300" viewBox="0 0 200 300">{fan(k,q).replace("url(#",f"url(#q{q}").replace("clipPath id=\"",f"clipPath id=\"q{q}")}</svg>' for q in range(8) for k in range(PEOPLE))
import base64; font=base64.b64encode(open('/home/claude/darts/www/fonts/barlow-condensed-latin-700-normal.woff2','rb').read()).decode()
W,H=CW*12,int(CW*1.5)*8; html=f'<style>@font-face{{font-family:DaveNum;font-weight:700;src:url(data:font/woff2;base64,{font})}}body{{margin:0;background:transparent}}text{{font-weight:700}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 2400 2400">{cells}</svg>'
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport=dict(width=W,height=H)); g.set_content(html); g.evaluate('document.fonts.load("700 40px DaveNum")'); g.wait_for_timeout(400); g.screenshot(path=OUT,omit_background=True); b.close()
