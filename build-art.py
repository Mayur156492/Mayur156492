"""Generate Nightfall's original, self-contained SVG illustrations."""
from pathlib import Path
from math import sin, cos, pi
from html import escape

ROOT = Path(__file__).resolve().parent
OUT = ROOT
OUT.mkdir(exist_ok=True)
BG = "#0A0B10"
FROST = "#E1E9EF"
BLUE = "#9BC5DA"
ACCENT = "#819CF5"
LINE = "#354455"
FONT = 'ui-monospace, SFMono-Regular, Consolas, monospace'
def svg(w,h,title,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><style>text{{font-family:{FONT}}}@media(prefers-reduced-motion:reduce){{.animated{{display:none}}.still{{display:inline}}}}</style><rect width="100%" height="100%" fill="{BG}"/>{body}</svg>'
def write(name, content):
    (OUT / name).write_text(content, encoding="utf-8")
def text(x,y,t,size=13,color=BLUE,anchor='start',extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" {extra}>{escape(t)}</text>'
def grid(w,h):
    return f'<defs><pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" stroke="{LINE}" stroke-opacity=".16" fill="none"/></pattern></defs><rect width="{w}" height="{h}" fill="url(#grid)"/>'
def frame(w,h):
    return f'<path d="M12 32V12H32 M{w-32} 12H{w-12}V32 M12 {h-32}V{h-12}H32 M{w-32} {h-12}H{w-12}V{h-32}" stroke="{LINE}" fill="none"/>'
# Each ASCII row moves along an independently animated spline; the phase repeats exactly.
def banner():
    w,h=960,384
    defs=[]; rows=[]; still=[]
    chars=".:--=+*#"
    for z in range(30):
        x0=480-(39*(6.0+z*.17))
        span=2*(480-x0)
        def curve(phase):
            pts=[]
            for j in range(17):
                x=x0+span*j/16
                u=j*78/16
                y=75+z*7.4+35*sin(u*.10-z*.16-phase)+15*sin(u*.05+z*.15-2*phase)
                pts.append((x,y))
            return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in pts)
        initial=curve(0)
        keyframes=';'.join(curve(2*pi*k/16) for k in range(17))
        defs.append(f'<path id="r{z}" d="{initial}"><animate attributeName="d" values="{keyframes}" dur="12s" repeatCount="indefinite"/></path><path id="s{z}" d="{initial}"/>')
        glyphs="".join(chars[int((1+sin(i*.17-z*.24))/2*(len(chars)-1))] for i in range(79))
        font=7.8+z*.16
        attributes=f'font-size="{font:.2f}" fill="{BLUE}" opacity="{.20+z*.024:.2f}" letter-spacing="{.9+z*.07:.2f}"'
        rows.append(f'<text {attributes}><textPath href="#r{z}" startOffset="50%" text-anchor="middle">{glyphs}</textPath></text>')
        still.append(f'<text {attributes}><textPath href="#s{z}" startOffset="50%" text-anchor="middle">{glyphs}</textPath></text>')
    body=frame(w,h)+f'<defs>{"".join(defs)}<clipPath id="wave"><rect x="18" y="15" width="924" height="295"/></clipPath></defs><g clip-path="url(#wave)"><g class="animated">{"".join(rows)}</g><g class="still" style="display:none">{"".join(still)}</g></g>'
    # CSS inline display would override the media rule; use attribute instead.
    body=body.replace('class="still" style="display:none"','class="still" display="none"')
    body+=text(480,338,"MAYUR KAITHWAS",27,FROST,"middle",'letter-spacing="7"')+text(480,361,"BUILD. EXPLORE. EVOLVE.",11,BLUE,"middle",'letter-spacing="4"')
    return svg(w,h,"Mayur Kaithwas — animated ASCII mathematical sheet",body)
write("banner.svg",banner())
# A compact four-layer architecture diagram (native README disclosures provide interactions).
body=grid(960,202)+frame(960,202)
for i,(label,sub) in enumerate([
    ("PHYSICAL & EMBEDDED","ESP32 / embedded C++ / sensors"),
    ("AI, VISION & SIGNAL PROCESSING","Python / forecasting / computer vision / DSP"),
    ("WEB & CLIENT EDGE","React / TypeScript / FastAPI / WebAssembly"),
    ("SOFTWARE & INFRASTRUCTURE","Modular architecture / simulation / Git")]):
    y=16+i*45;x=24+i*12;w=912-i*24
    body+=f'<rect x="{x}" y="{y}" width="{w}" height="38" fill="#11151E" stroke="{LINE}"/>'
    body+=text(x+14,y+24,label,13,FROST)+text(x+w-14,y+24,sub,12,BLUE,"end")
write("stack.svg",svg(960,202,"Four architectural engineering layers",body))
# CityFlow route animation
w,h=960,175
body=grid(w,h)+frame(w,h)
for x in range(64,920,80):
    body+=f'<path d="M{x} 24V151" stroke="{LINE}" fill="none"/>'
for y in [38,87,136]:
    body+=f'<path d="M40 {y}H920" stroke="{LINE}" fill="none"/>'
    for x in range(64,920,80):
        body+=f'<rect x="{x-3}" y="{y-3}" width="6" height="6" fill="{BLUE}" opacity=".8"/>'
route="M64 136H304V38H624V87H864"
body+=f'<path d="{route}" stroke="{ACCENT}" stroke-width="2" fill="none"/><circle class="animated" r="5" fill="{FROST}"><animateMotion path="{route}" dur="8s" repeatCount="indefinite"/></circle>'
write("cityflow.svg",svg(w,h,"CityFlow — illustrative city network and data route",body))
# OptiTriage signal processing, explicitly illustrative.
body=grid(w,h)+frame(w,h)+f'<path d="M36 88H924" stroke="{LINE}" stroke-dasharray="4 6"/>'
points=[]
for i in range(441):
    x=40+i*2
    y=88+30*sin(i*.11)*sin(i*.014)**2+8*sin(i*.31)
    points.append(f"{x},{y:.1f}")
body+=f'<polyline points="{" ".join(points)}" fill="none" stroke="{BLUE}" stroke-width="1.8"/><rect class="animated" x="38" y="23" width="2" height="130" fill="{ACCENT}" opacity=".65"><animate attributeName="x" values="38;918;38" dur="12s" repeatCount="indefinite"/></rect>'
body+=text(920,158,"ILLUSTRATIVE OPTICAL SIGNAL",10,BLUE,"end",'letter-spacing="2"')
write("optitriage.svg",svg(w,h,"OptiTriage — illustrative optical signal, not patient data",body))
# Embedded schematic
body=grid(w,h)+frame(w,h)
for x,label,sub in [(42,"SENSORS","DHT11 / LDR"),(369,"ESP32","CONTROL"),(696,"OUTPUT","TELEMETRY")]:
    body+=f'<rect x="{x}" y="44" width="222" height="86" fill="#111B26" stroke="{LINE}"/>'
    body+=text(x+111,80,label,17,FROST,"middle",'letter-spacing="2"')+text(x+111,105,sub,11,BLUE,"middle")
for x1,x2 in [(264,369),(591,696)]:
    body+=f'<path d="M{x1} 87H{x2}" stroke="{BLUE}" stroke-dasharray="4 6"/><circle class="animated" cy="87" r="4" fill="{ACCENT}"><animate attributeName="cx" values="{x1};{x2}" dur="3.5s" repeatCount="indefinite"/></circle>'
write("classroom.svg",svg(w,h,"Smart Classroom — abstract sensor, controller and output data flow",body))
# Footer waveform
body=frame(960,76)
p=' '.join(f'{i*8},{37+9*sin(i*.22)*sin(i*pi/120):.1f}' for i in range(121))
body+=f'<polyline points="{p}" fill="none" stroke="{LINE}"/><path class="animated" d="M16 37H944" stroke="{BLUE}" stroke-width="1" stroke-dasharray="24 904"><animate attributeName="stroke-dashoffset" values="0;-928" dur="12s" repeatCount="indefinite"/></path>'
body+=text(480,64,"CURIOUS BY DEFAULT. SYSTEMS BY NATURE.",10,BLUE,"middle",'letter-spacing="2"')
write("footer.svg",svg(960,76,"Nightfall footer",body))
