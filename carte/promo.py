import sys, json, math
sys.path.insert(0,'/home/claude/mapcard')
import mapcard as M
import cairocffi as cairo
from PIL import Image, ImageDraw
places=json.load(open('/home/claude/carte/places.json'))

def france(W,H,box,pins=True):
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(surf)
    ctx.set_source_rgb(*M.CREAM); ctx.paint()
    P=M.Proj(-5.4,9.8,41.2,51.2,box)
    seen={p['dept_code'] for p in places}
    for f in M.load('departements.geojson')['features']:
        M.poly_path(ctx,P,M.rings(f['geometry'])); on=f['properties']['code'] in seen
        ctx.set_source_rgba(*(M.RED if on else M.LAND),0.45 if on else 1); ctx.fill_preserve()
        ctx.set_source_rgba(1,1,1,.9); ctx.set_line_width(1.4); ctx.stroke()
    for f in M.load('metropole.geojson')['features']:
        M.poly_path(ctx,P,M.rings(f['geometry'])); ctx.set_source_rgba(*M.NAVY,.9); ctx.set_line_width(3); ctx.stroke()
    pts=[]
    if pins:
        for i,p in enumerate(places):
            x,y=P(p['lon'],p['lat']); M.draw_pin(ctx,x,y,84); pts.append((x,y,i+1,p['name']))
        # next pin teaser
    img=M.surface_to_pil(surf); d=ImageDraw.Draw(img)
    for x,y,n,name in pts:
        M.text_c(d,(x,y-80),str(n),M.font('Montserrat.ttf',30,'Black'),M.rgb(M.RED))
        M.tag(d,x,y+30,name,M.font('Montserrat.ttf',26,'Bold'),(255,255,255,240),M.rgb(M.NAVY),pad=(14,7))
    return img,d

# feed post 1080x1350
img,d=france(1080,1350,(90,300,990,1110))
M.text_c(d,(540,110),'La carte IFYS',M.font('Playfair.ttf',104,'Black'),M.rgb(M.NAVY))
M.text_c(d,(540,200),'La France, pin après pin',M.font('Montserrat.ttf',38,'Bold'),M.rgb(M.RED))
M.text_c(d,(540,250),'France, pin by pin  ·  Η Γαλλία, πινέζα-πινέζα',M.font('NotoSans.ttf',30),M.rgb(M.GREY))
M.tag(d,540,1178,'🗺️ La carte interactive → lien dans la bio'.replace('🗺️ ',''),M.font('Montserrat.ttf',36,'ExtraBold'),M.rgb(M.NAVY),(255,255,255,255),pad=(26,14))
M.text_c(d,(540,1262),'Interactive map: link in bio  ·  Διαδραστικός χάρτης: link in bio',M.font('NotoSans.ttf',30,'Medium'),M.rgb(M.NAVY,200))
img.convert('RGB').save('carte-post-ig.jpg',quality=93)

# feed post 1080x1350
img,d=france(1080,1350,(90,300,990,1110))
M.text_c(d,(540,110),'La carte IFYS',M.font('Playfair.ttf',104,'Black'),M.rgb(M.NAVY))
M.text_c(d,(540,200),'La France, pin après pin',M.font('Montserrat.ttf',38,'Bold'),M.rgb(M.RED))
M.text_c(d,(540,250),'France, pin by pin  ·  Η Γαλλία, πινέζα-πινέζα',M.font('NotoSans.ttf',30),M.rgb(M.GREY))
M.tag(d,540,1178,'🗺️ La carte interactive → clique sur le lien'.replace('🗺️ ',''),M.font('Montserrat.ttf',36,'ExtraBold'),M.rgb(M.NAVY),(255,255,255,255),pad=(26,14))
M.text_c(d,(540,1262),'Interactive map: click the link  ·  Πάτησε τον σύνδεσμο',M.font('NotoSans.ttf',30,'Medium'),M.rgb(M.NAVY,200))
img.convert('RGB').save('carte-post-fb.jpg',quality=93)

# story 1080x1920 with room for the link sticker
img,d=france(1080,1920,(60,330,1020,1300))
M.text_c(d,(540,170),'La carte IFYS',M.font('Playfair.ttf',110,'Black'),M.rgb(M.NAVY))
M.text_c(d,(540,262),'Tous nos voyages en France  ·  All our trips  ·  Όλα μας τα ταξίδια',M.font('NotoSans.ttf',30),M.rgb(M.GREY))
M.text_c(d,(540,1400),'Touche le lien 👇'.replace(' 👇',''),M.font('Montserrat.ttf',56,'ExtraBold'),M.rgb(M.RED))
M.text_c(d,(540,1468),'Tap the link  ·  Πάτησε τον σύνδεσμο',M.font('NotoSans.ttf',34,'Medium'),M.rgb(M.NAVY))
d.rounded_rectangle([190,1540,890,1680],radius=34,outline=M.rgb(M.RED),width=5)

M.footer(d,dict(W=1080,foot=1840))
img.convert('RGB').save('carte-story.jpg',quality=93)

# highlight cover 1080x1920: centred circle
W,H=1080,1920
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); ctx=cairo.Context(surf)
ctx.set_source_rgb(*M.NAVY); ctx.paint()
ctx.arc(540,960,330,0,2*math.pi); ctx.set_source_rgb(*M.CREAM); ctx.fill()
P=M.Proj(-5.4,9.8,41.2,51.2,(330,760,750,1180))
for f in M.load('metropole.geojson')['features']:
    M.poly_path(ctx,P,M.rings(f['geometry'])); ctx.set_source_rgb(*M.LAND); ctx.fill_preserve()
    ctx.set_source_rgb(*M.NAVY); ctx.set_line_width(4); ctx.stroke()
x,y=P(-0.01,42.73); M.draw_pin(ctx,540,1010,190)
M.surface_to_pil(surf).convert('RGB').save('carte-highlight.jpg',quality=93)
