"""Names and words, English and Thai."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); RP, BP = f"{HERE}/../addon/RP", f"{HERE}/../addon/BP"
from spec import S
C = """
mossback|Mossback|ยักษ์หลังมอส|A hill that woke up. It lifts both fists before it slams, so roll through, not away.|เนินเขาที่ตื่นขึ้นมา มันยกสองกำปั้นก่อนทุบเสมอ ให้พุ่งสวนเข้าไป อย่าถอยตรงๆ
thornling|Thornling|เจ้าหนามน้อย|Small, rude and never alone. It crouches before it jumps.|ตัวเล็ก ปากดี ไม่เคยมาตัวเดียว มันจะย่อตัวก่อนกระโดด
briarstalker|Briar Stalker|ตั๊กแตนหนาม|Two scythes, both poisoned. The second cut comes faster than the first.|เคียวสองข้างอาบพิษ ฟันครั้งที่สองมาไวกว่าครั้งแรก
sporecap|Sporecap|เห็ดพ่นสปอร์|Hug it and you will regret it. Fight it from outside the cloud.|ใครกอดเป็นต้องเสียใจ สู้จากนอกกลุ่มควันดีกว่า
gloamwing|Gloamwing|ผีเสื้อราตรี|Its dust takes your eyes, then it dives.|โปรยผงให้ตามืดก่อน แล้วค่อยโฉบลงมา
hollowstag|Hollow Stag|กวางกลวง|When it rears up, roots will run at you in three lines. Stand between them.|พอมันยกขาหน้า รากไม้จะวิ่งมาสามแถว ยืนตรงช่องว่างระหว่างแถว
frostfang|Frostfang|หมาป่าเขี้ยวน้ำแข็ง|Hunts in packs. The howl makes the whole pack faster, so stop the howler first.|ล่าเป็นฝูง ถ้าหอนเมื่อไหร่ทั้งฝูงวิ่งไวขึ้น จัดการตัวที่หอนก่อน
iciclewraith|Icicle Wraith|วิญญาณแท่งน้ำแข็ง|Throws shards from afar and freezes whoever comes close.|ไกลก็ปาน้ำแข็ง ใกล้ก็แช่แข็ง
glaciercrab|Glacier Crab|ปูธารน้ำแข็ง|While the shell is shut nothing gets in. Wait for it to open.|ตอนหุบกระดองตีไม่เข้าเลย รอให้มันเปิดก่อน
snowlurker|Snow Lurker|หนอนหิมะ|It never walks. Watch the ground: the circle is where it comes up.|ไม่เดินแต่มุดดิน ดูวงบนพื้นให้ดี มันจะโผล่ตรงนั้น
rimeharpy|Rime Harpy|ฮาร์ปีน้ำค้างแข็ง|The gust throws you, the talons follow.|พัดให้ปลิวก่อน แล้วกรงเล็บค่อยตามมา
hoarram|Hoar Ram|แกะเขาน้ำแข็ง|It scrapes the ground, then charges in a straight line. Step aside.|ตะกุยพื้นเมื่อไหร่ แปลว่าจะพุ่งเป็นเส้นตรง หลบข้างได้เลย
dunescorpion|Dune Scorpion|แมงป่องเนินทราย|Pincers in front, venom from above.|ข้างหน้าก้ามหนีบ ข้างบนหางพิษ
sandserpent|Sand Serpent|งูทราย|It rises before it strikes, and coils before it slams.|ชูคอก่อนฉก ขดตัวก่อนฟาด
tombjackal|Tomb Jackal|ยามสุสานหัวหมาใน|Guards kings nobody remembers. Its curse opens under your feet.|เฝ้าสุสานของราชาที่ไม่มีใครจำได้ คำสาปจะผุดขึ้นใต้เท้า
bombscarab|Bomb Scarab|ด้วงระเบิด|Three shots, all of them explode.|ยิงสามลูก ระเบิดทุกลูก
dustdjinn|Dust Djinn|จินนี่ฝุ่น|The whirlwind pulls you in. Run before it spins up.|พายุหมุนจะดูดเข้าไป รีบวิ่งออกก่อนมันหมุนเต็มที่
needleback|Needleback|กระบองเพชรจอมกอด|It wants a hug. It also has nine hundred needles.|อยากให้กอดจริงๆ แต่มีหนามเก้าร้อยเล่ม
geodetortoise|Geode Tortoise|เต่าผลึก|Spins like a top and grows crystals in rings. Jump in between.|หมุนเป็นลูกข่าง แล้วปล่อยผลึกเป็นวง หลบระหว่างวง
lanternangler|Lantern Angler|ปลาตะเกียง|A friendly light in the dark. It is not friendly.|แสงอบอุ่นในความมืด ที่ไม่อบอุ่นเลยสักนิด
screech|Screech|ปีศาจกรีดร้อง|You hear it first, and then you hear nothing.|จะได้ยินเสียงมันก่อน แล้วจะไม่ได้ยินอะไรอีก
ribcrawler|Ribcrawler|ตะขาบซี่โครง|Somebody's ribs. Now they run.|เคยเป็นซี่โครงของใครสักคน ตอนนี้มันวิ่งได้แล้ว
gazer|Gazer|ตายักษ์|A thin line means it is aiming. A bright one means move.|เส้นบางคือกำลังเล็ง พอเส้นสว่างต้องขยับแล้ว
vaultsentinel|Vault Sentinel|ผู้พิทักษ์ห้องนิรภัย|Slow, heavy and very sure of itself. The hammer splits the floor.|ช้า หนัก และมั่นใจมาก ค้อนทุบทีพื้นแตกเป็นแนว
magmatoad|Magma Toad|คางคกลาวา|The tongue brings you close, the stomp does the rest.|ลิ้นลากเข้าไปใกล้ ที่เหลือให้เท้าจัดการ
cinderknight|Cinder Knight|อัศวินถ่านไฟ|Three cuts in a row. Wait for the third, then answer.|ฟันสามทีติด รอให้ครบสามแล้วค่อยสวน
ashwing|Ashwing|ไวเวิร์นขี้เถ้า|A small dragon with a big opinion of itself.|มังกรตัวเล็กที่คิดว่าตัวเองใหญ่
slagsnail|Slag Snail|หอยทากปล่องไฟ|The slowest gunner in the world. Look down for the circles.|พลปืนใหญ่ที่ช้าที่สุดในโลก ดูวงไฟบนพื้นไว้
cinderimp|Cinder Imp|ภูตถ่าน|If it vanishes, turn around.|ถ้ามันหายตัว ให้หันหลังทันที
bonfiretotem|Bonfire Totem|เสาโทเทมกองไฟ|Three faces, three fireballs, one very hard fall.|สามหน้า สามลูกไฟ แล้วล้มทับอีกหนึ่งที
riftweaver|Riftweaver|แมงมุมทอมิติ|It bites from a place you have not looked at yet.|มันกัดจากมุมที่คุณยังไม่ได้มอง
starjelly|Star Jelly|แมงกะพรุนดวงดาว|Lifts you up gently, then the lightning comes.|ยกตัวลอยเบาๆ แล้วสายฟ้าก็มา
mimic|Mimic|หีบปลอม|Real chests do not breathe.|หีบจริงมันไม่หายใจ
eldroot|Eldroot, the First Tree|เอลดรูท ต้นไม้ต้นแรก|Heart of the Gloamwood. Roots run in lines: stand in the gaps and hit its legs after each slam.|หัวใจแห่งป่าสนธยา รากวิ่งเป็นแถว ให้ยืนตรงช่องว่าง แล้วตีตอนมันทุบเสร็จ
skarn|Skarn, the Frost Jarl|สการ์น ราชายักษ์น้ำแข็ง|He leaps when you run far. Stay close, stay behind him.|ยิ่งหนีไกลยิ่งโดดใส่ อยู่ใกล้ๆ แล้ววนไปข้างหลัง
khepra|Khepra, Riddle of the Sun|เคปรา สฟิงซ์แห่งสุริยะ|Every circle on the sand is a pillar of sunlight about to fall.|ทุกวงบนทรายคือเสาแสงที่กำลังจะตกลงมา
umbrath|Umbrath, the Hollow Crown|อัมบราธ มงกุฎกลวง|When everything pulls toward him, run out before the pull ends.|ตอนที่ทุกอย่างถูกดูดเข้าไป ต้องวิ่งออกให้ทันก่อนมันระเบิด
ignarok|Ignarok, the Forge Wyrm|อิกนารอค มังกรเตาหลอม|The breath sweeps slowly. Run round the side, never straight back.|ไฟที่พ่นจะกวาดช้าๆ วิ่งอ้อมข้าง อย่าถอยตรง
astraeon|Astraeon, the Last Star|แอสเทรออน ดาวดวงสุดท้าย|It carries everything the other five knew. The great circle means leave, now.|มีทุกอย่างที่บอสทั้งห้าเคยมี ถ้าเห็นวงใหญ่บนพื้น ต้องออกเดี๋ยวนี้
""".strip().splitlines()
WE = """
briarfang|Briarfang|เขี้ยวหนาม|Dash through your enemies and poison them.|พุ่งทะลุศัตรูแล้ววางยาพิษ|Gloam Essence ×4 + iron sword, or treasure|หยดพลังป่า ×4 + ดาบเหล็ก หรือเจอในหีบ
frostfang_blades|Frostfang Blades|ดาบคู่เขี้ยวน้ำแข็ง|Throw a fan of seven ice blades.|ปาใบมีดน้ำแข็งเจ็ดเล่มเป็นพัด|Frost Essence ×2 + iron, or treasure|หยดพลังหิมะ ×2 + เหล็ก หรือเจอในหีบ
scorpion_glaive|Scorpion Glaive|ง้าวแมงป่อง|Spin three times and poison everything around you.|หมุนตัวสามรอบ ใส่พิษทุกตัวรอบข้าง|Sun Essence ×3 + sticks, or treasure|หยดพลังตะวัน ×3 + ไม้ หรือเจอในหีบ
geode_staff|Geode Staff|คทาผลึก|Three void bolts that chase and burst.|ยิงลูกพลังสามลูกที่วิ่งตามแล้วระเบิด|Deep Essence ×3 + amethyst shard, or treasure|หยดพลังใต้พิภพ ×3 + เศษอเมทิสต์ หรือเจอในหีบ
cinder_cleaver|Cinder Cleaver|มีดอีโต้เถ้าถ่าน|A burning cut and a wave of fire along the ground.|ฟันติดไฟ แล้วปล่อยคลื่นเพลิงไปตามพื้น|Ember Essence ×4 + iron axe, or treasure|หยดพลังเพลิง ×4 + ขวานเหล็ก หรือเจอในหีบ
rift_dagger|Rift Dagger|กริชเปิดมิติ|Look at an enemy to appear behind it and stab. Look away to blink.|มองศัตรูแล้ววาร์ปไปแทงข้างหลัง มองที่ว่างก็วาร์ปหนี|Star Essence ×2 + ender pearl, or treasure|หยดพลังดารา ×2 + เอนเดอร์เพิร์ล หรือเจอในหีบ
grovebreaker|Grovebreaker|ค้อนทลายพงไพร|Leap up and crash down. Roots burst out in a ring.|กระโดดแล้วทุบลงมา รากไม้พุ่งขึ้นเป็นวง|Heart of the Grove + Gloam Essence + diamond|หัวใจพงไพร + หยดพลังป่า + เพชร
avalanche_maul|Avalanche Maul|ค้อนหิมะถล่ม|Three walls of ice race away from you.|ทุบแล้วกำแพงน้ำแข็งสามแถววิ่งออกไป|Heart of Frost + Frost Essence + diamond|หัวใจเหมันต์ + หยดพลังหิมะ + เพชร
sun_disc|Sun Disc|จักรสุริยะ|Throw it. It burns on the way out and on the way back.|ขว้างไปแล้ววนกลับมา เผาทั้งขาไปขากลับ|Heart of the Sun + Sun Essence + diamonds|หัวใจตะวัน + หยดพลังตะวัน + เพชร
crown_reaper|Crown Reaper|เคียวมงกุฎ|Pull everyone in, reap them, and heal.|ดูดทุกตัวเข้ามาแล้วเกี่ยวทีเดียว ได้เลือดคืน|Heart of the Deep + Deep Essence + diamond|หัวใจใต้พิภพ + หยดพลังใต้พิภพ + เพชร
dragonmaw_cannon|Dragonmaw Cannon|ปืนใหญ่ปากมังกร|Breathe fire, then finish with a cannonball.|พ่นไฟเป็นทาง แล้วปิดด้วยลูกระเบิด|Heart of the Forge + Ember Essence + diamond|หัวใจเตาหลอม + หยดพลังเพลิง + เพชร
starfall|Starfall|ดาบดาวตก|Stars fall on every enemy in front of you.|เรียกดาวตกใส่ทุกตัวที่อยู่ข้างหน้า|Defeat Astraeon, the Last Star|ชนะแอสเทรออน ดาวดวงสุดท้าย
""".strip().splitlines()
R = dict(gloam=("Gloamwood", "ป่าสนธยา", "Gloam", "ป่า", "Heart of the Grove", "หัวใจพงไพร"), frost=("Frostmere", "ทุ่งเหมันต์", "Frost", "หิมะ", "Heart of Frost", "หัวใจเหมันต์"), sun=("Sunscar", "แผลเป็นตะวัน", "Sun", "ตะวัน", "Heart of the Sun", "หัวใจตะวัน"), deep=("Deepvault", "ห้องลับใต้พิภพ", "Deep", "ใต้พิภพ", "Heart of the Deep", "หัวใจใต้พิภพ"),
         ember=("Emberforge", "เตาหลอมเพลิง", "Ember", "เพลิง", "Heart of the Forge", "หัวใจเตาหลอม"), star=("Starfall", "แดนดาวตก", "Star", "ดารา", "", ""), none=("Anywhere", "เจอได้ทุกที่", "", "", "", ""))
en, th = {}, {}
def t(k, e, h): en[k] = e; th[k] = h
for l in C:
    i, e, h, le, lh = l.split("|"); t(f"entity.rw:{i}.name", e, h); t(f"item.spawn_egg.entity.rw:{i}.name", f"Spawn {e}", f"ไข่เกิด {h}"); t(f"rw.lore.{i}", le, lh)
for l in WE:
    i, e, h, le, lh, ge, gh = l.split("|"); t(f"item.rw:{i}", e, h); t(f"rw.w.{i}", le, lh); t(f"rw.get.{i}", "§6How to get it:§r " + ge, "§6หาได้จาก:§r " + gh)
for k, (e, h, a, b, he, hh) in R.items():
    t(f"rw.realm.{k}", e, h)
    if k == "none": continue
    t(f"item.rw:essence_{k}", f"{a} Essence", f"หยดพลัง{b}"); t(f"item.rw:sigil_{k}", f"{a} Sigil", f"ตราอัญเชิญ{b}")
    if k != "star": t(f"item.rw:heart_{k}", he, hh)
for b, e, h in (("eldroot", "It remembers when the world was all forest", "มันยังจำวันที่ทั้งโลกเป็นป่าได้"), ("skarn", "Winter kneels to him", "ฤดูหนาวยังต้องคุกเข่าให้"), ("khepra", "Answer, or burn", "ตอบมา ไม่งั้นก็ไหม้"), ("umbrath", "A king with nothing left to rule", "ราชาที่ไม่เหลืออะไรให้ปกครอง"), ("ignarok", "The mountain opens its eyes", "ภูเขาลืมตาขึ้นแล้ว"), ("astraeon", "The sky has come down to look at you", "ท้องฟ้าลงมาดูหน้าคุณแล้ว")): t(f"rw.boss.{b}", e, h)
t("item.rw:wayfinder", "Wayfinder", "เข็มทิศนำทางรูน"); t("item.rw:journal", "Runewilds Journal", "สมุดบันทึกนักล่า"); t("item.rw:rift_horn", "Rift Horn", "แตรเปิดมิติ"); t("item.rw:wild_heart", "Wild Heart", "หัวใจแห่งพงไพร")
for a, e, h in (("helmet", "Runeguard Helm", "หมวกเกราะรูน"), ("chestplate", "Runeguard Plate", "เสื้อเกราะรูน"), ("leggings", "Runeguard Greaves", "กางเกงเกราะรูน"), ("boots", "Runeguard Boots", "รองเท้าเกราะรูน")): t(f"item.rw:runeguard_{a}", e, h)
t("item.rw:stag_charm", "Stag Charm", "เครื่องรางเรียกกวาง"); t("item.rw:wyvern_whistle", "Wyvern Whistle", "นกหวีดเรียกไวเวิร์น"); t("entity.rw:pet_hollowstag.name", "Hollow Stag", "กวางกลวงคู่ใจ"); t("entity.rw:pet_ashwing.name", "Ashwing", "ไวเวิร์นคู่ใจ")
t("rw.j.mounts", "Mounts", "สัตว์ขี่"); t("rw.mounts", "§6Stag Charm§r\\n4 Gloam Essence, 4 leather, 1 gold ingot. Use it to call a fast stag that jumps high. Use it again to send it home.\\n\\n§6Wyvern Whistle§r\\nHeart of the Forge, 4 Ember Essence, 2 diamonds, 2 bones. Fly where you look. Hold jump to climb. Use the whistle while riding to breathe a fireball, and on the ground to send it home.", "§6เครื่องรางเรียกกวาง§r\\nหยดพลังป่า 4 หนัง 4 ทองแท่ง 1 ใช้แล้วกวางจะมาให้ขี่ วิ่งไวและกระโดดสูง ใช้อีกครั้งเพื่อส่งกลับ\\n\\n§6นกหวีดเรียกไวเวิร์น§r\\nหัวใจเตาหลอม หยดพลังเพลิง 4 เพชร 2 กระดูก 2 มองไปทางไหนก็บินไปทางนั้น กดกระโดดค้างเพื่อบินขึ้น เป่าตอนขี่เพื่อพ่นลูกไฟ เป่าตอนยืนบนพื้นเพื่อส่งกลับ")
for k, e, h, se, sh in (("castle", "The Forsaken Castle", "ปราสาทร้างยุคกลาง", "The garrison never left", "ทหารยามยังไม่เคยไปไหน"), ("wizard", "The Leaning Spire", "หอคอยพ่อมด", "Something is still studying up there", "ข้างบนยังมีบางอย่างนั่งอ่านหนังสืออยู่"), ("arena", "The Sand Arena", "สนามประลองทราย", "The crowd is gone. The show is not", "คนดูหายไปแล้ว แต่การแสดงยังไม่จบ"), ("graveyard", "The Quiet Yard", "สุสานเงียบ", "The stairs go further down", "บันไดยังลงไปลึกกว่านี้"),
    ("nest", "The Wyvern Nest", "รังไวเวิร์น", "Mind the mother", "ระวังแม่มันด้วย"), ("titan", "The Fallen Titan", "ยักษ์หินที่ล้มลง", "It is looking at you", "มันกำลังมองคุณอยู่"), ("airship", "The Drifting Airship", "เรือเหาะลอยลำ", "Climb the mast", "ปีนเสาขึ้นไปได้เลย"), ("windmill", "The Old Windmill", "กังหันลมเก่า", "The bread is long gone", "ขนมปังหมดไปนานแล้ว"), ("mushrooms", "The Mushroom Village", "หมู่บ้านเห็ด", "The houses are the locals", "บ้านกับเจ้าของบ้านคือสิ่งเดียวกัน")): t(f"rw.place.{k}", e, h); t(f"rw.placeof.{k}", se, sh)
t("item.rw:rift_key", "Skylands Key", "กุญแจแดนลอยฟ้า"); t("rw.sky.name", "§dThe Skylands", "§dแดนลอยฟ้า"); t("rw.sky.sub", "Use the key again to go home", "ใช้กุญแจอีกครั้งเพื่อกลับบ้าน"); t("rw.sky.opening", "§dThe sky is opening. Stay here a moment", "§dกำลังเปิดประตูสู่แดนลอยฟ้า รอแป๊บนะ"); t("rw.sky.wind", "§bThe wind throws you back", "§bสายลมพัดคุณกลับขึ้นมา")
t("rw.sky.old", "§cThe Skylands need a newer Minecraft", "§cแดนลอยฟ้าต้องใช้ Minecraft รุ่นใหม่กว่านี้"); t("rw.sky.fail", "§cThe sky would not open. Try again", "§cประตูยังไม่เปิด ลองใหม่อีกครั้ง")
t("rw.j.places", "Places", "สถานที่"); t("rw.way.place", "Nearest new place", "สถานที่ใหม่ที่ใกล้สุด"); t("rw.way.castle", "Nearest castle", "ปราสาทที่ใกล้สุด")
t("rw.places", "§6In the world§r\\nCastles, wizard spires, arenas, graveyards with crypts, wyvern nests, fallen titans, airships, windmills and mushroom villages. Sneak and use the Wayfinder to find them.\\n\\n§6New biomes§r\\nGloamwood, Frostmere, Sunscar, the Amethyst Barrens, the Emberwaste and the Fungal Glade. They only appear in land nobody has visited yet.\\n\\n§6The Skylands§r\\nA dimension of floating islands. Craft the Skylands Key: an ender pearl with Gloam, Frost, Sun and Deep Essence around it. Use it to go, and again to come back.", "§6ในโลกปกติ§r\\nปราสาท หอคอยพ่อมด สนามประลอง สุสานที่มีห้องใต้ดิน รังไวเวิร์น ยักษ์หิน เรือเหาะ กังหันลม และหมู่บ้านเห็ด ย่อตัวแล้วใช้เข็มทิศนำทางรูนเพื่อหาได้\\n\\n§6ไบโอมใหม่§r\\nป่าสนธยา ทุ่งเหมันต์ แผลเป็นตะวัน ที่ราบอเมทิสต์ ทุ่งเถ้าเพลิง และทุ่งเห็ด จะเกิดเฉพาะพื้นที่ที่ยังไม่เคยมีใครไป\\n\\n§6แดนลอยฟ้า§r\\nมิติใหม่ที่เป็นเกาะลอยฟ้า คราฟต์กุญแจแดนลอยฟ้า: เอนเดอร์เพิร์ลตรงกลาง ล้อมด้วยหยดพลังป่า หิมะ ตะวัน และใต้พิภพ ใช้เพื่อไป แล้วใช้อีกครั้งเพื่อกลับ")
t("rw.fly", "§6Look where you want to fly. Whistle to breathe fire", "§6มองไปทางที่อยากบิน เป่านกหวีดเพื่อพ่นไฟ")
t("tile.rw:altar.name", "Rune Altar", "แท่นบูชารูน")
t("rw.dodged", "§bDodged!", "§bหลบพ้น!"); t("rw.new_entry", "§dNew in the journal:§r", "§dบันทึกใหม่:§r"); t("rw.boss_down", "§6Victory", "§6ชนะแล้ว!"); t("rw.sanctum", "Boss sanctum", "วิหารของบอส")
t("rw.rises", "§dSomething old rises from the ground nearby", "§dมีบางอย่างเก่าแก่ผุดขึ้นจากพื้นดินใกล้ๆ"); t("rw.busy", "§cA boss is already awake here", "§cตรงนี้มีบอสตื่นอยู่แล้ว"); t("rw.altar_help", "§eHold a sigil and touch the altar to call its boss", "§eถือตราอัญเชิญแล้วแตะแท่นบูชา เพื่อเรียกบอส")
t("rw.wave", "§dWave %s", "§dระลอกที่ %s"); t("rw.left", "Wave %s of 5  •  %s left", "ระลอก %s จาก 5  •  เหลือ %s ตัว"); t("rw.rift_lost", "§7The rift closes", "§7มิติปิดลงแล้ว"); t("rw.rift_won", "§6The rift is yours", "§6พิชิตมิติแล้ว!")
t("rw.heart_up", "§c+1 heart, for good", "§cหัวใจเพิ่ม 1 ดวงถาวร"); t("rw.heart_full", "§7You carry all the hearts you can", "§7หัวใจเพิ่มเต็มแล้ว"); t("rw.back", "Back", "กลับ")
t("rw.way.no", "§7The wayfinder only works in the Overworld", "§7เข็มทิศนี้ใช้ได้แค่ในโลกปกติ"); t("rw.way.pick", "Which realm are you looking for?", "อยากไปดินแดนไหน?")
for k, e, h in (("n", "north", "ทิศเหนือ"), ("ne", "north-east", "ตะวันออกเฉียงเหนือ"), ("e", "east", "ทิศตะวันออก"), ("se", "south-east", "ตะวันออกเฉียงใต้"), ("s", "south", "ทิศใต้"), ("sw", "south-west", "ตะวันตกเฉียงใต้"), ("w", "west", "ทิศตะวันตก"), ("nw", "north-west", "ตะวันตกเฉียงเหนือ")): t(f"rw.dir.{k}", e, h)
t("rw.j.goal", "§6Next:§r", "§6เป้าหมายต่อไป:§r"); t("rw.j.found", "Creatures defeated: %s of %s", "ล้มมาแล้ว %s จาก %s ชนิด"); t("rw.j.how", "How to play", "วิธีเล่น"); t("rw.j.weapons", "Weapons", "อาวุธ"); t("rw.j.bosses", "Bosses", "บอส")
t("rw.j.kills", "Defeated %s", "ล้มไปแล้ว %s ตัว"); t("rw.j.unmet", "Not met yet", "ยังไม่เคยล้ม"); t("rw.j.unmet_long", "Defeat one to fill in this page.", "ล้มมันให้ได้สักตัว แล้วหน้านี้จะเปิดเผย"); t("rw.j.stats", "Health %s  •  Damage %s", "เลือด %s  •  ความแรง %s")
for k, e, h in (("gloam", "Eldroot in the Gloamwood", "เอลดรูท ในป่าสนธยา"), ("frost", "Skarn in Frostmere", "สการ์น ในทุ่งเหมันต์"), ("sun", "Khepra in the Sunscar", "เคปรา ในแผลเป็นตะวัน"), ("deep", "Umbrath in the Deepvault", "อัมบราธ ในห้องลับใต้พิภพ"), ("ember", "Ignarok in the Emberforge", "อิกนารอค ในเตาหลอมเพลิง"), ("star", "Join five hearts into a Star Sigil and call Astraeon", "รวมหัวใจห้าดวงเป็นตราอัญเชิญดารา แล้วเรียกแอสเทรออน"), ("done", "You have beaten them all. Blow a Rift Horn!", "ล้มครบทุกตัวแล้ว ลองเป่าแตรเปิดมิติดูสิ!")): t(f"rw.goal.{k}", e, h)
t("rw.welcome", "§dRunewilds§r  Use the §eWayfinder§r to find a sanctum, and the §eJournal§r to see how everything works.", "§dRunewilds§r  ใช้ §eเข็มทิศนำทางรูน§r หาวิหารของบอส แล้วเปิด §eสมุดบันทึกนักล่า§r ดูวิธีเล่นได้เลย")
t("rw.guide", "§61. Find a sanctum§r\\nUse the Wayfinder. Sneak and use it to choose a realm.\\n\\n§62. Get a sigil§r\\nSanctum chests hold one, or craft it: 4 essence, 4 stone, 1 gold ingot. Creatures drop essence.\\n\\n§63. Call the boss§r\\nHold the sigil and touch the altar.\\n\\n§64. Make its weapon§r\\nBosses drop hearts. One heart makes a weapon, and five different hearts make the Star Sigil.\\n\\n§6In a fight§r\\nUse a weapon for its skill. Tap sneak or jump twice quickly to dash: blows pass through you for a moment. A circle on the ground is a warning, so step out. A heavy hit while a creature winds up breaks its attack.\\n\\n§6Rift Horn§r\\nFive waves of random creatures, anywhere you like.",
  "§61. หาวิหาร§r\\nใช้เข็มทิศนำทางรูน ย่อตัวแล้วใช้เพื่อเลือกดินแดน\\n\\n§62. หาตราอัญเชิญ§r\\nอยู่ในหีบของวิหาร หรือคราฟต์เอง: หยดพลัง 4 หิน 4 ทองแท่ง 1 มอนสเตอร์ดรอปหยดพลัง\\n\\n§63. เรียกบอส§r\\nถือตราแล้วแตะแท่นบูชา\\n\\n§64. ทำอาวุธของบอส§r\\nบอสดรอปหัวใจ หนึ่งดวงทำอาวุธได้หนึ่งชิ้น ครบห้าแบบทำตราอัญเชิญดาราได้\\n\\n§6ตอนสู้§r\\nกดใช้อาวุธเพื่อปล่อยสกิล แตะปุ่มย่อตัวหรือกระโดดสองทีเร็วๆ เพื่อพุ่งหลบ ช่วงนั้นการโจมตีจะทะลุตัว วงบนพื้นคือคำเตือน ให้รีบออก ถ้าตีแรงๆ ตอนมอนสเตอร์ง้างอยู่ ท่ามันจะหลุด\\n\\n§6แตรเปิดมิติ§r\\nมอนสเตอร์สุ่มห้าระลอก เป่าที่ไหนก็ได้")
# Minecraft has no Thai of its own, so the default language speaks Thai here, with both names on things; British English is all English.
BOSS = {k for k, v in S.items() if v.get("boss")}
both = {k: (h if not k.startswith(("entity.", "item.", "tile.")) or any(b in k for b in BOSS) else f"{en[k]} ({h.replace('ไข่เกิด ', '')})") for k, h in th.items()}
for d, sub in ((RP, "texts"),):
    os.makedirs(f"{d}/{sub}", exist_ok=True)
    for n, m in (("en_US", both), ("en_GB", en), ("th_TH", th)): open(f"{d}/{sub}/{n}.lang", "w", encoding="utf8").write("".join(f"{k}={v}\n" for k, v in m.items()))
    open(f"{d}/{sub}/languages.json", "w").write('["en_US","en_GB","th_TH"]')
assert set(S) <= {l.split("|")[0] for l in C}
print("words", len(en))
