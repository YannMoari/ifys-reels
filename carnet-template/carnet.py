import cv2, numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
C = '/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-{}.ttf'
def cardo(w, s): return ImageFont.truetype(C.format(w), s)
FS = '/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-{}.ttf'
def fira(w, s): return ImageFont.truetype(FS.format(w), s)
PAPER = (245, 239, 227); INK = (28, 36, 64); SOFT = (92, 98, 120); RED = (190, 58, 48); BLUE = (43, 77, 160)
D = os.environ.get('IFYS_IMG_DIR', '/home/claude/st/')
L, R = 80, 1000

def crop(path, w, h, cx=0.5, cy=0.5):
    im = cv2.imread(D + path); ih, iw = im.shape[:2]
    if iw / ih > w / h: ch = ih; cw = ch * w / h
    else: cw = iw; ch = cw * h / w
    x0 = min(max(cx * iw - cw / 2, 0), iw - cw); y0 = min(max(cy * ih - ch / 2, 0), ih - ch)
    c = im[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return Image.fromarray(cv2.cvtColor(cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))

def wrap(d, text, f, maxw):
    out, cur = [], ''
    for wd in text.split():
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: out.append(cur); cur = wd
    out.append(cur); return out

def para(d, x, y, text, f, fill, lh):
    for line in wrap(d, text, f, R - x):
        d.text((x, y), line, font=f, fill=fill); y += lh
    return y

def header(d, n, total, place):
    d.text((L, 196), 'CARNET DE VOYAGE', font=fira('ExtraBold', 30), fill=RED)
    t = f'{place} · {n}/{total}'
    d.text((R - d.textlength(t, font=fira('SemiBold', 30)), 196), t, font=fira('SemiBold', 30), fill=SOFT)
    d.line((L, 246, R, 246), fill=(214, 204, 186), width=2)

def frame_photo(img, ph, box, angle=0):
    x0, y0, x1, y1 = box
    framed = Image.new('RGB', (x1 - x0 + 28, y1 - y0 + 28), (255, 255, 255)); framed.paste(ph, (14, 14))
    sh = Image.new('RGBA', (framed.width + 60, framed.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((30, 38, 30 + framed.width, 38 + framed.height), fill=(60, 45, 20, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    f = framed.convert('RGBA')
    if angle: f = f.rotate(angle, expand=True, resample=Image.BICUBIC); sh = sh.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(sh, (x0 - 44, y0 - 44)); img.alpha_composite(f, (x0 - 14, y0 - 14))

def page(path, n, total, place, title, fr, en, gr, cx=0.5, cy=0.5, angle=0, link=None):
    img = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(img)
    header(d, n, total, place)
    ph = crop(path, 900, 690, cx, cy)
    frame_photo(img, ph, (90, 300, 990, 990), angle)
    d = ImageDraw.Draw(img)
    y = 1050
    y = para(d, L, y, title, cardo('Bold', 74), INK, 82) + 14
    y = para(d, L, y, fr, cardo('Regular', 44), INK, 56) + 22
    y = para(d, L, y, en, cardo('Italic', 36), SOFT, 45) + 10
    y = para(d, L, y, gr, cardo('Italic', 36), SOFT, 45)
    if link:
        y += 24
        d.text((L, y), link, font=fira('ExtraBold', 40), fill=RED); y += 56
    return img.convert('RGB'), y

def quiz(n, total, path):
    img = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(img)
    header(d, n, total, 'Mont-Saint-Michel')
    ph = crop(path, 900, 420, 0.5, 0.62); frame_photo(img, ph, (90, 300, 990, 720), 0); d = ImageDraw.Draw(img)
    y = 790
    d.text((L, y), 'À toi de jouer !', font=fira('ExtraBold', 34), fill=RED); y += 56
    y = para(d, L, y, "L'omelette la plus célèbre du monde est née…", cardo('Bold', 68), INK, 76) + 10
    y = para(d, L, y, "The world's most famous omelette was born…", cardo('Italic', 36), SOFT, 45)
    y = para(d, L, y, 'Η πιο διάσημη ομελέτα του κόσμου γεννήθηκε…', cardo('Italic', 36), SOFT, 45) + 26
    for letter, opt in (('A', 'à Paris'), ('B', 'au Mont-Saint-Michel'), ('C', 'à Lyon')):
        d.rounded_rectangle((L, y, R, y + 104), 18, fill=(255, 255, 255), outline=(214, 204, 186), width=2)
        d.text((L + 30, y + 22), letter + ')', font=cardo('Bold', 52), fill=RED)
        d.text((L + 110, y + 24), opt, font=cardo('Regular', 52), fill=INK); y += 124
    d.text((L, y + 10), 'Réponds en message : A, B ou C ? · la réponse demain', font=cardo('Italic', 38), fill=SOFT)
    return img.convert('RGB'), y + 60

S = [
    ('big_1787589152825-7a5bb2fbb0e0.jpg', 'Normandie', 'Bienvenue en Normandie !',
     "Ce soir, on part en balade gourmande : du Mont-Saint-Michel jusqu'aux vergers et aux fermes du Pays d'Auge.",
     "Welcome to Normandy! Tonight, a tasty trip: from Mont-Saint-Michel to the orchards and farms of the Pays d'Auge.",
     'Καλώς ήρθατε στη Νορμανδία! Απόψε, μια γευστική βόλτα: από το Μον-Σεν-Μισέλ ως τους οπωρώνες και τις φάρμες της.', 0.5, 0.6, -1.2),
    ('big_1760727369053-a3e6832d1b54.jpg', 'Mont-Saint-Michel', 'La Grande Rue',
     "Elle monte jusqu'à l'abbaye. Ici, depuis 1888, la Mère Poulard prépare une omelette légère comme un nuage, cuite au feu de bois.",
     'It climbs up to the abbey. Here, since 1888, La Mère Poulard has made an omelette as light as a cloud, cooked over a wood fire.',
     'Ανεβαίνει ως το αβαείο. Εδώ, από το 1888, η Mère Poulard φτιάχνει μια ομελέτα ελαφριά σαν σύννεφο, ψημένη στα ξύλα.', 0.5, 0.45, 1.0),
    ('big_1780891098421-a2607725989c.jpg', 'La baie', "L'agneau de pré-salé",
     "Les moutons broutent l'herbe des prés salés, inondés par les marées. Leur viande a un goût unique : elle est AOP.",
     'The sheep graze on salt meadows flooded by the tides. Their meat has a unique taste and an AOP label.',
     'Τα πρόβατα βόσκουν στα αλμυρά λιβάδια που πλημμυρίζει η παλίρροια. Το κρέας τους έχει μοναδική γεύση και σήμα ΠΟΠ.', 0.5, 0.5, 1.0),
    ('big_1757972367630-fbfcec63bb41.jpg', 'La baie', 'Les moules de bouchot',
     "Elles poussent sur des pieux de bois plantés dans la mer. C'est le premier produit de la mer AOP en France. Saison : de l'été à janvier.",
     'They grow on wooden stakes planted in the sea: the first French seafood with an AOP. Season: summer to January.',
     'Μεγαλώνουν πάνω σε ξύλινους πασσάλους μέσα στη θάλασσα: το πρώτο γαλλικό θαλασσινό με ΠΟΠ. Εποχή: από το καλοκαίρι ως τον Ιανουάριο.', 0.5, 0.45, -1.0),
    ('big_1729269524124-1645db0b0ff5.jpg', 'Cancale', 'Les huîtres de Cancale',
     "De l'autre côté de la baie, on les mange sur le port, avec un filet de citron… et le Mont à l'horizon.",
     'Across the bay, people eat them on the harbour with a squeeze of lemon… and the Mont on the horizon.',
     'Στην άλλη άκρη του κόλπου, τα τρώνε στο λιμάνι με λίγο λεμόνι… και το Μον στον ορίζοντα.', 0.5, 0.35, 1.2),
    ('big_1733486251706-6d0d7a135e3a.jpg', 'Le souvenir', 'Les biscuits pur beurre',
     'Dans leur jolie boîte en métal, les biscuits et caramels au beurre salé sont le souvenir préféré des visiteurs.',
     'In their pretty tin, pure-butter biscuits and salted-butter caramels are the visitors’ favourite souvenir.',
     'Στο όμορφο μεταλλικό κουτί τους, τα βουτυρένια μπισκότα και οι καραμέλες είναι το αγαπημένο σουβενίρ των επισκεπτών.', 0.5, 0.55, -1.0),
    ('big_1611244565482-602f7182e346.jpg', 'Saint-James', 'La marinière',
     'Tout près du Mont, la ville de Saint-James tricote des pulls et des marinières de marin depuis le XIXe siècle.',
     'Near the Mont, the town of Saint-James has knitted sailor jumpers and striped shirts since the 19th century.',
     'Κοντά στο Μον, η πόλη Σεν-Τζέιμς πλέκει ναυτικά πουλόβερ και ριγέ μπλούζες από τον 19ο αιώνα.', 0.5, 0.6, 1.0),
    ('big_1758243116195-3ab409f316aa.jpg', 'Honfleur', 'Le Vieux-Bassin de Honfleur',
     "Ses maisons hautes et colorées ont inspiré les peintres impressionnistes. Eugène Boudin, le maître de Monet, est né ici.",
     'Its tall, colourful houses inspired the Impressionist painters. Eugène Boudin, Monet\'s teacher, was born here.',
     'Τα ψηλά, πολύχρωμα σπίτια του ενέπνευσαν τους ιμπρεσιονιστές. Ο Εζέν Μπουντέν, ο δάσκαλος του Μονέ, γεννήθηκε εδώ.', 0.55, 0.5, -1.0),
    ('big_1664196500111-cc5770c4bd2c.jpg', 'Les vergers', 'Les pommes',
     'Douces, amères ou acidulées : en Normandie, des centaines de variétés de pommes servent à faire le cidre.',
     'Sweet, bitter or sharp: in Normandy, hundreds of apple varieties are used to make cider.',
     'Γλυκά, πικρά ή ξινά: στη Νορμανδία, εκατοντάδες ποικιλίες μήλων γίνονται μηλίτης.', 0.5, 0.45, -0.8),
    ('big_1700452667590-f85270332938.jpg', "Pays d'Auge", 'Le calvados',
     "Le cidre, distillé puis vieilli en fûts de chêne, devient le calvados. À goûter aussi : le cidre, le poiré et le pommeau.",
     'Cider, distilled and aged in oak barrels, becomes calvados. Also try cider, poiré (pear cider) and pommeau.',
     'Ο μηλίτης, αποσταγμένος και παλαιωμένος σε δρύινα βαρέλια, γίνεται καλβαντός. Δοκιμάστε και μηλίτη, αχλαδίτη και πομό.', 0.5, 0.55, 1.0),
    ('big_1624299831638-82c15fcafd2b.jpg', 'Le dessert', 'La tarte aux pommes',
     'Pour finir, une tarte aux pommes encore tiède, avec une boule de glace ou une cuillère de crème fraîche de Normandie.',
     'To finish, a warm apple tart with a scoop of ice cream or a spoonful of Normandy crème fraîche.',
     'Για το τέλος, μια χλιαρή μηλόπιτα με μια μπάλα παγωτό ή μια κουταλιά νορμανδική κρέμα γάλακτος.', 0.5, 0.5, -1.0, 'La recette : marmiton.org · « tarte aux pommes »'),
]
if __name__ == '__main__':
    total = len(S) + 1; outs = []
    for i, s in enumerate(S, 1):
        img, y = page(*s[:1], i, total, *s[1:])
        if y > 1700: print('TOO TALL', i, y)
        fn = f'IFYS Story 15-12 soir {i:02d}.jpg'; img.save(D + fn, quality=90); outs.append(fn)
    img, y = quiz(total, total, 'u_1782252152159-b3c66c176da8.jpg')
    if y > 1560: print('quiz tall', y)
    fn = f'IFYS Story 15-12 soir {total:02d} quiz.jpg'; img.save(D + fn, quality=90); outs.append(fn)
    for f in os.listdir(D):
        if f.startswith('IFYS Story 15-12') and f not in outs: os.remove(D + f)
    tiles = [cv2.resize(cv2.imread(D + f), (270, 480), interpolation=cv2.INTER_AREA) for f in outs]
    cv2.imwrite(D + 'IFYS Stories ce soir apercu.jpg', np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('ok')
