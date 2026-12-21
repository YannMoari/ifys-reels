import sys, cv2, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import carnet as C
from carnet import Image, ImageDraw, cardo, fira, para, crop, frame_photo, W, H, PAPER, INK, SOFT, RED, L, R
C.D = os.environ.get('IFYS_IMG_PREFIX', '/home/claude/rv2/img/big_')
TITLE = ['CARNET DE VOYAGE']

def header(d, n, total, place):
    d.text((L, 196), TITLE[0], font=fira('ExtraBold', 30), fill=RED)
    t = f'{place} · {n}/{total}'
    d.text((R - d.textlength(t, font=fira('SemiBold', 30)), 196), t, font=fira('SemiBold', 30), fill=SOFT)
    d.line((L, 246, R, 246), fill=(214, 204, 186), width=2)
C.header = header

def quiz(n, total, place, path, q, en, gr, opts, foot, cy=0.5):
    img = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(img)
    header(d, n, total, place)
    ph = crop(path, 900, 420, 0.5, cy); frame_photo(img, ph, (90, 300, 990, 720), 0); d = ImageDraw.Draw(img)
    y = 790
    d.text((L, y), 'À toi de jouer !', font=fira('ExtraBold', 34), fill=RED); y += 56
    y = para(d, L, y, q, cardo('Bold', 66), INK, 74) + 10
    y = para(d, L, y, en, cardo('Italic', 36), SOFT, 45)
    y = para(d, L, y, gr, cardo('Italic', 36), SOFT, 45) + 26
    for letter, opt in zip('ABC', opts):
        d.rounded_rectangle((L, y, R, y + 104), 18, fill=(255, 255, 255), outline=(214, 204, 186), width=2)
        d.text((L + 30, y + 22), letter + ')', font=cardo('Bold', 52), fill=RED)
        d.text((L + 110, y + 24), opt, font=cardo('Regular', 52), fill=INK); y += 124
    d.text((L, y + 10), foot, font=cardo('Italic', 38), fill=SOFT)
    return img.convert('RGB'), y + 60

def build(title, pages, qz, prefix, out_dir='/home/claude/st/'):
    TITLE[0] = title
    total = len(pages) + 1; outs = []
    for i, s in enumerate(pages, 1):
        path, place, t, fr, en, gr, cx, cy, ang, link = s
        credit = link if (link or '').startswith('Photo') else ('Photo : Wikimedia Commons' if path.startswith('wm_') else None)
        lk = None if (link or '').startswith('Photo') else link
        if lk and not lk.startswith('Source'): lk = 'Infos → ' + lk
        img, y = C.page(path + '.jpg', i, total, place, t, fr, en, gr, cx, cy, ang, lk)
        if credit:
            dd = ImageDraw.Draw(img); f = fira('Medium', 22)
            dd.text((R - dd.textlength(credit, font=f), 1006), credit, font=f, fill=SOFT)
        if y > 1700: print('TOO TALL', prefix, i, y)
        fn = f'{prefix} {i:02d}.jpg'; img.save(out_dir + fn, quality=90); outs.append(fn)
    img, y = quiz(total, total, *qz)
    if y > 1650: print('quiz tall', y)
    fn = f'{prefix} {total:02d} quiz.jpg'; img.save(out_dir + fn, quality=90); outs.append(fn)
    tiles = [cv2.resize(cv2.imread(out_dir + f), (270, 480), interpolation=cv2.INTER_AREA) for f in outs]
    cv2.imwrite(out_dir + prefix + ' apercu.jpg', np.hstack(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return outs

GAV = [
    ('1630522560160-90e410e2c288', 'Hautes-Pyrénées', 'Le top 10 des Hautes-Pyrénées',
     "Les 10 endroits à ne pas manquer, selon les guides de voyage. Gardez cette liste pour vos prochaines vacances !",
     'The 10 places not to miss, according to travel guides. Save this list for your next holiday!',
     'Τα 10 μέρη που δεν πρέπει να χάσετε, σύμφωνα με τους ταξιδιωτικούς οδηγούς. Κρατήστε τη λίστα!', 0.5, 0.5, -1.0, 'Source : guide-toulouse-pyrenees.com'),
    ('1758876569820-e8ed5136ada9', 'N°10 · Argelès-Gazost', 'Le parc animalier',
     "Ours bruns, loups, lynx, vautours… et des marmottes partout. On peut même dormir dans un lodge, à côté des ours !",
     'Brown bears, wolves, lynx, vultures… and marmots everywhere. You can even sleep in a lodge next to the bears!',
     'Καφέ αρκούδες, λύκοι, λύγκες, γύπες… και μαρμότες παντού. Μπορείς να κοιμηθείς σε lodge δίπλα στις αρκούδες!', 0.5, 0.45, 1.0, 'parc-animalier-pyrenees.com'),
    ('wm_pont_napoleon', 'N°9 · Luz-Saint-Sauveur', 'Le pont Napoléon',
     "Construit pour Napoléon III entre 1859 et 1863. Saut à l'élastique de 65 m… ou via ferrata dessous.",
     'Built for Napoleon III in 1859–1863. A 65 m bungee jump… or the via ferrata underneath.',
     'Χτίστηκε για τον Ναπολέοντα Γ΄ το 1859-1863. Bungee 65 μέτρων… ή via ferrata από κάτω.', 0.5, 0.33, -1.0, 'luz.org'),
    ('1546608135-e5de34abc308', "N°8 · Esparros", "Le gouffre d'Esparros",
     "Une grotte classée, pleine de cristaux blancs comme des fleurs de glace. Visite guidée, réservation conseillée.",
     'A protected cave full of white crystals, like flowers of ice. Guided tour, booking recommended.',
     'Ένα προστατευμένο σπήλαιο γεμάτο λευκούς κρυστάλλους, σαν λουλούδια από πάγο. Ξενάγηση με κράτηση.', 0.5, 0.5, 1.0, 'tourisme-hautes-pyrenees.com'),
    ('1659606517452-a47c71455bc7', 'N°7 · Saint-Pé-de-Bigorre', 'Les grottes de Bétharram',
     "On descend 250 marches jusqu'à une rivière sous la terre… et on continue en bateau ! Il fait 14 °C : prenez une veste.",
     'You go down 250 steps to an underground river… and carry on by boat! It is 14 °C: bring a jacket.',
     'Κατεβαίνεις 250 σκαλιά ως ένα υπόγειο ποτάμι… και συνεχίζεις με βάρκα! Κάνει 14 °C: πάρε ζακέτα.', 0.5, 0.55, -1.0, 'betharram.com'),
    ('1790796141269-92a822114378', 'N°6 · Barèges', 'Le col du Tourmalet',
     "À 2 115 m, c'est la montée la plus célèbre du Tour de France. Les cyclistes du monde entier viennent la grimper.",
     'At 2,115 m, it is the most famous climb of the Tour de France. Cyclists come from all over the world to ride it.',
     'Στα 2.115 μ., η πιο διάσημη ανάβαση του Γύρου της Γαλλίας. Ποδηλάτες έρχονται από όλο τον κόσμο.', 0.5, 0.55, 1.0, 'tourisme-hautes-pyrenees.com'),
    ('1734639403879-fad85bceebfd', 'N°5 · Lourdes', 'Le sanctuaire de Lourdes',
     "Des millions de visiteurs chaque année. Un funiculaire monte au pic du Jer pour une vue sur toute la ville.",
     'Millions of visitors every year. A funicular climbs the Pic du Jer for a view over the whole town.',
     'Εκατομμύρια επισκέπτες κάθε χρόνο. Ένα τελεφερίκ ανεβαίνει στο Πικ ντι Ζερ για θέα σε όλη την πόλη.', 0.5, 0.45, -1.0, 'lourdes-infotourisme.com'),
    ('px_picdumidi_6604343', 'N°4 · 2 877 m', 'Le Pic du Midi',
     "En téléphérique jusqu'à 2 877 m : toute la chaîne des Pyrénées sous vos pieds. Observatoire, planétarium, nuits sous les étoiles.",
     'By cable car up to 2,877 m: the whole Pyrenees range at your feet. Observatory, planetarium, nights under the stars.',
     'Με τελεφερίκ ως τα 2.877 μ.: όλα τα Πυρηναία στα πόδια σας. Αστεροσκοπείο, πλανητάριο, νύχτες με αστέρια.', 0.5, 0.5, 1.0, 'picdumidi.com'),
    ('1718137918455-53737d435aae', "N°3 · Cauterets", "Le Pont d'Espagne",
     "Torrents, cascades et forêts de pins. Une balade facile, pour toute la famille, juste au-dessus de Cauterets.",
     'Torrents, waterfalls and pine forests. An easy walk for the whole family, just above Cauterets.',
     'Χείμαρροι, καταρράκτες και πευκοδάση. Ένας εύκολος περίπατος για όλη την οικογένεια, πάνω από το Κοτερέ.', 0.5, 0.5, -1.0, 'cauterets.com'),
    ('1678902196055-8d27d50922ea', 'N°2 · Cauterets', 'Le lac de Gaube',
     "Un lac turquoise à 1 725 m, avec le glacier du Vignemale au fond. À pied ou en télésiège depuis le Pont d'Espagne.",
     "A turquoise lake at 1,725 m, with the Vignemale glacier behind. On foot or by chairlift from the Pont d'Espagne.",
     'Μια τιρκουάζ λίμνη στα 1.725 μ., με τον παγετώνα του Βινιμάλ στο βάθος. Με τα πόδια ή με τελεφερίκ.', 0.5, 0.55, 1.0, 'cauterets.com'),
    ('wm_cirque_gavarnie', 'N°1 · Gavarnie', 'Le cirque de Gavarnie',
     "Un immense amphithéâtre de roche, classé à l'UNESCO, avec la plus haute cascade de France : 422 m !",
     "A huge rock amphitheatre, a UNESCO site, with France's highest waterfall: 422 m!",
     'Ένα τεράστιο πέτρινο αμφιθέατρο της UNESCO, με τον ψηλότερο καταρράκτη της Γαλλίας: 422 μ.!', 0.5, 0.5, -1.0, 'valleesdegavarnie.com'),
    ('1791461787224-18184c32cfe8', 'Bonus · Aventignan', 'La grotte de Gargas',
     "Il y a 27 000 ans, des chasseurs ont laissé plus de 200 mains peintes sur les murs. Visite sur réservation.",
     '27,000 years ago, hunters left more than 200 painted hands on the walls. Visits by booking only.',
     'Πριν από 27.000 χρόνια, κυνηγοί άφησαν πάνω από 200 ζωγραφισμένα χέρια στους τοίχους. Με κράτηση.', 0.5, 0.5, 1.0, 'tourisme-hautes-pyrenees.com'),
    ('1459196198227-6655e22114d8', "Bonus · L'hiver", 'Ski et bains chauds',
     "Grand Tourmalet, Cauterets, Luz Ardiden… puis les thermes : l'eau sort de la montagne naturellement chaude.",
     'Grand Tourmalet, Cauterets, Luz Ardiden… then the thermal baths: the water comes out of the mountain naturally warm.',
     'Γκραν Τουρμαλέ, Κοτερέ, Λυζ Αρντιντέν… και μετά ιαματικά λουτρά με φυσικά ζεστό νερό.', 0.5, 0.5, -1.0, 'tourisme-hautes-pyrenees.com'),
    ('1769812343936-fb9fc21f99c0', "Bonus · L'été", 'Les festivals',
     "Juillet : Jazz à Luz, au cœur des montagnes. Août : Tarbes en Tango, un des plus grands festivals de tango du monde.",
     'July: Jazz à Luz, in the heart of the mountains. August: Tarbes en Tango, one of the biggest tango festivals in the world.',
     'Ιούλιος: Jazz à Luz στα βουνά. Αύγουστος: Tarbes en Tango, από τα μεγαλύτερα φεστιβάλ τάνγκο στον κόσμο.', 0.5, 0.5, 1.0, 'luz.org · tarbesentango.fr'),
]
GAVQ = ('Le quiz', '1759772082797-6c5fef25a39c.jpg', 'Le Pic du Midi culmine à…', 'The Pic du Midi rises to…', 'Το Πικ ντι Μιντί φτάνει τα…',
        ['1 877 m', '2 877 m', '3 877 m'], 'Réponds en message : A, B ou C ? · la réponse demain', 0.4)

VIA = [
    ('1787491361774-ee587b3ce81c', 'Pau', 'Qui est Vianney ?',
     'Vianney Bureau est né le 13 février 1991 à Pau, au pied des Pyrénées. Auteur, compositeur et chanteur.',
     'Vianney Bureau was born on 13 February 1991 in Pau, at the foot of the Pyrenees. Songwriter and singer.',
     'Ο Βιανέ Μπιρό γεννήθηκε στις 13 Φεβρουαρίου 1991 στο Πο, στους πρόποδες των Πυρηναίων.', 0.5, 0.5, -1.0, None),
    ('1536594527669-2f555de54e95', 'Les débuts', 'Sa première guitare',
     "Il a sa première guitare à 12 ans. Chez lui, son père écoute beaucoup de chanson française.",
     'He got his first guitar at 12. At home, his father listened to a lot of French chanson.',
     'Πήρε την πρώτη του κιθάρα στα 12. Στο σπίτι, ο πατέρας του άκουγε πολύ γαλλικό τραγούδι.', 0.5, 0.5, 1.0, None),
    ('1785782641378-b8634b72bf9e', 'Le succès', 'La Victoire de la musique',
     "En 2016, il gagne la Victoire de la musique de l'artiste masculin de l'année. Puis viennent « Beau-papa » et « N'attendons pas ».",
     "In 2016 he won the Victoire de la musique for male artist of the year. Then came 'Beau-papa' and 'N'attendons pas'.",
     'Το 2016 κέρδισε το βραβείο Victoire de la musique ως καλλιτέχνης της χρονιάς.', 0.5, 0.5, -1.0, None),
    ('1570793005386-840846445fed', 'La forêt', 'La cabane',
     "Il construit seul une cabane en forêt, avec 15 tonnes de bois. Une fois finie, il y vit un mois : il lit, écrit et enregistre.",
     'He built a cabin in the forest by himself, with 15 tonnes of wood. Once finished, he lived there for a month.',
     'Έχτισε μόνος του μια καλύβα στο δάσος, με 15 τόνους ξύλο, και έζησε εκεί έναν μήνα.', 0.5, 0.5, 1.0, None),
    ('1587582140428-38110de9f434', 'Nouveau', "« D'or et d'étain »",
     "Sorti le 28 août 2026. Enregistré sans ordinateur, dans la cabane. Une chanson sur nos fragilités face au temps qui passe.",
     'Released on 28 August 2026. Recorded without a computer, in the cabin. A song about our fragility as time goes by.',
     'Κυκλοφόρησε στις 28 Αυγούστου 2026. Ηχογραφήθηκε χωρίς υπολογιστή, μέσα στην καλύβα.', 0.5, 0.5, -1.0, 'Le clip officiel ↓'),
]
VIAQ = ('Vianney', '1693298020278-a3f59c8cee94.jpg', "Pour « D'or et d'étain », Vianney n'a pas utilisé…",
        "For 'D'or et d'étain', Vianney did not use…", "Για το «D'or et d'étain», ο Βιανέ δεν χρησιμοποίησε…",
        ['de guitare', "d'ordinateur", 'de micro'], 'Vote avec le sticker ↓ · la réponse demain', 0.5)

EVE = [
    ('1503243368095-00d2d648be32', 'Hautes-Pyrénées', 'Le top des saveurs des Pyrénées',
     "Ce soir, on passe à table ! Les spécialités à goûter absolument, selon les guides gourmands.",
     'Tonight, dinner is served! The specialities you must taste, according to the food guides.',
     'Απόψε, στο τραπέζι! Οι σπεσιαλιτέ που πρέπει οπωσδήποτε να δοκιμάσετε.', 0.5, 0.5, -1.0, 'Source : france.fr · 6 spécialités des Pyrénées'),
    ('1672055826545-d7dcc36cc223', 'N°1 · Bigorre', 'Le jambon noir de Bigorre',
     "Le porc noir vit en liberté et mange glands, châtaignes et herbe. Son jambon AOP est l'une des spécialités les plus connues au monde.",
     'The black pig roams free, eating acorns, chestnuts and grass. Its PDO ham is one of the best-known Pyrenean specialities.',
     'Το μαύρο γουρούνι ζει ελεύθερο και τρώει βελανίδια, κάστανα και χόρτο. Το ζαμπόν του (ΠΟΠ) είναι διάσημο.', 0.5, 0.5, 1.0, 'france.fr'),
    ('1766589152485-9aafd9812a19', 'N°2 · Pays Toy', "L'agneau de Barèges-Gavarnie",
     "Moutons et agneaux passent l'été en liberté dans les estives. Une viande AOP au goût d'herbes de montagne.",
     'Sheep and lambs spend the summer free in the high pastures. A PDO meat that tastes of mountain herbs.',
     'Πρόβατα και αρνιά περνούν το καλοκαίρι ελεύθερα στα βουνά. Κρέας ΠΟΠ με γεύση από βουνίσια βότανα.', 0.5, 0.5, -1.0, 'luz.org'),
    ('1766375888707-7c918059f64b', 'N°3 · Vallée d\'Aure', 'La garbure',
     "La soupe des paysans de montagne : chou, légumes, haricots… et un morceau de porc noir ou de canard. Un vrai repas !",
     'The mountain farmers’ soup: cabbage, vegetables, beans… and a piece of black pork or duck. A real meal!',
     'Η σούπα των βουνίσιων αγροτών: λάχανο, λαχανικά, φασόλια… και κομμάτι χοιρινό ή πάπια. Ολόκληρο γεύμα!', 0.5, 0.5, 1.0, 'saintlary.com'),
    ('1633125352400-0c777c8b2e97', 'La recette', 'La garbure à la maison',
     "Faites cuire les haricots tarbais avec les légumes, puis ajoutez le chou et le confit d'oie : 15 minutes de plus… et servez avec du pain grillé !",
     'Cook Tarbais beans with the vegetables, then add the cabbage and goose confit: 15 more minutes… serve with toasted bread!',
     'Βράστε τα φασόλια με τα λαχανικά, προσθέστε λάχανο και κονφί χήνας: 15 λεπτά ακόμα… και σερβίρετε με φρυγανισμένο ψωμί!', 0.5, 0.45, -1.0, 'tourisme-occitanie.com · recette garbure'),
    ('1515347272087-685ce5a1fc8b', 'N°4 · Tarbes', 'Le haricot tarbais',
     "Label Rouge et IGP : c'est lui qu'on met dans la garbure, le ragoût de mouton ou le cassoulet.",
     'Label Rouge and PGI: it goes into garbure, mutton stew or cassoulet.',
     'Label Rouge και ΠΓΕ: μπαίνει στη γκαρμπίρ, στο αρνί κατσαρόλας ή στο κασουλέ.', 0.5, 0.5, -1.0, 'haricot-tarbais.com'),
    ('1748040584633-55bb02ca6ee7', 'N°5 · Les estives', 'Les fromages',
     "Ossau-Iraty au lait de brebis (AOP depuis 1996), tomme des Pyrénées… à goûter avec de la confiture de cerises noires.",
     "Ossau-Iraty sheep's cheese (PDO since 1996), tomme des Pyrénées… try them with black cherry jam.",
     'Ossau-Iraty από πρόβειο γάλα (ΠΟΠ από το 1996), τομ των Πυρηναίων… με μαρμελάδα μαύρο κεράσι.', 0.5, 0.5, 1.0, 'france.fr'),
    ('1692274073394-6ebd6a68d535', 'N°6 · Madiran', 'Dégustation de vin',
     "Au Château Montus, un incroyable chai sous la terre. À Crouseilles, 120 vignerons et une vue sur les Pyrénées.",
     'At Château Montus, an amazing underground cellar. At Crouseilles, 120 winegrowers and a view of the Pyrenees.',
     'Στο Château Montus, ένα υπόγειο κελάρι. Στο Crouseilles, 120 αμπελουργοί και θέα στα Πυρηναία.', 0.5, 0.5, -1.0, 'tourisme-occitanie.com · « Château Montus »'),
    ('1567327613485-fbc7bf196198', 'N°7 · Luz-Saint-Sauveur', 'La tarte aux myrtilles',
     "Avec les myrtilles sauvages cueillies l'été en montagne. Et pour la fête : le gâteau à la broche, cuit devant le feu !",
     'Made with wild blueberries picked in the mountains in summer. And for celebrations: gâteau à la broche, baked by the fire!',
     'Με άγρια μύρτιλα του βουνού. Και για γιορτές: το gâteau à la broche, ψημένο μπροστά στη φωτιά!', 0.5, 0.5, 1.0, 'luz.org'),
    ('1795255276038-8c9a02e24211', 'N°8 · Cauterets', 'Les berlingots',
     "Les bonbons colorés de Cauterets, faits à la main. Les confiseries font des démonstrations tous les jours.",
     'The colourful sweets of Cauterets, made by hand. The sweet shops give demonstrations every day.',
     'Οι πολύχρωμες καραμέλες του Κοτερέ, φτιαγμένες στο χέρι. Τα ζαχαροπλαστεία κάνουν επιδείξεις κάθε μέρα.', 0.5, 0.5, -1.0, 'cauterets.com'),
    ('1663530761401-15eefb544889', 'Au restaurant', 'Les grandes tables',
     "Gault&Millau a sélectionné 28 restaurants dans les Hautes-Pyrénées, dont le Relais du Castera.",
     'Gault&Millau has selected 28 restaurants in the Hautes-Pyrénées, including the Relais du Castera.',
     'Ο οδηγός Gault&Millau επέλεξε 28 εστιατόρια στα Ανώτερα Πυρηναία… ανάμεσά τους το Relais du Castera.', 0.5, 0.55, 1.0, 'gaultmillau.com · Hautes-Pyrénées'),
]
EVEQ = ('Le quiz', '1781714534211-3236a60d9ce4.jpg', 'Le jambon noir de Bigorre vient…', 'Jambon noir de Bigorre comes from…', 'Το ζαμπόν Noir de Bigorre προέρχεται από…',
        ["d'un mouton", "d'un cochon", "d'un canard"], 'Réponds en message : A, B ou C ? · la réponse demain', 0.5)

if __name__ == '__main__':
    print(build('CARNET DE VOYAGE', GAV, GAVQ, 'IFYS Story 16-12 matin'))
    print(build('CARNET MUSICAL', VIA, VIAQ, 'IFYS Story 17-12 midi'))
    print(build('CARNET DE VOYAGE', EVE, EVEQ, 'IFYS Story 16-12 soir'))
