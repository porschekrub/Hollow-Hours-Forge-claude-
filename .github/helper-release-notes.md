**Mighty Mini 2.23.1 (formerly Helper Buddy) — Minecraft Java 1.20.1, Forge 47.x** (put the jar in your `mods` folder; GeckoLib is inside)
**Mighty Mini 2.23.1 (เดิมชื่อ Helper Buddy) — Minecraft Java 1.20.1, Forge 47.x** (ใส่ไฟล์ในโฟลเดอร์ `mods` ได้เลย GeckoLib อยู่ในไฟล์แล้ว)

Other loaders and Minecraft versions: the last full release (v2.17.0). / ตัวโหลดอื่นและเวอร์ชันอื่น: ดู release เต็มล่าสุด (v2.17.0)

**2.23.1 — new name: Mighty Mini**
- **The mod is now called Mighty Mini**: in the Mods list, the settings screens, the item tab, the controls and the helper's chat messages. The mod id is still `helperbuddy`, so your worlds, helpers and settings carry over as they are.
  **ม็อดเปลี่ยนชื่อเป็น Mighty Mini**: ในหน้า Mods หน้าตั้งค่า แท็บไอเทม หน้าปุ่มควบคุม และข้อความแชตของผู้ช่วย mod id ยังเป็น `helperbuddy` เหมือนเดิม โลก ผู้ช่วย และค่าที่ตั้งไว้ใช้ต่อได้เลย

**2.23.0 — smoother, livelier animations**
- **Every one of the 95 moves was redone to move like hand animation.** Moves ease in and out instead of moving at one speed, a quick swing winds up first and settles after it hits, and a held pose keeps breathing a little instead of freezing.
  **ทำท่าใหม่ทั้ง 95 ท่าให้ขยับเหมือนแอนิเมชันทำมือ** ค่อยๆ เร่งค่อยๆ หยุดแทนการขยับความเร็วเดียว ท่าฟาดจะง้างก่อนแล้วสั่นนิดๆ ตอนหยุด และท่าที่ค้างไว้ยังขยับเบาๆ เหมือนหายใจ ไม่แข็งทื่อ
- **Things that hang off it follow the body**: the antenna bounces, the scarf tail swings and the backpack jiggles a beat behind every move and every hop.
  **ของที่ห้อยอยู่ขยับตามตัว**: เสาอากาศเด้ง ชายผ้าพันคอสะบัด กระเป๋าเป้โยก ตามหลังทุกท่าและทุกครั้งที่กระโดด
- **Walking and running look natural**: the body bobs on every step (before it only bobbed on one), shifts its weight from side to side and twists with the arms, and the arms trail the legs a little.
  **เดินกับวิ่งดูเป็นธรรมชาติ**: ตัวยวบขึ้นลงทุกก้าว (เดิมยวบแค่ข้างเดียว) ถ่ายน้ำหนักซ้ายขวา บิดตัวตามแขน และแขนแกว่งตามขาช้ากว่านิดหน่อย
- **Swings, attacks, placing and eating start from where the arm is** instead of snapping straight to a raised arm, and one move blends into the next more slowly so nothing jumps. A swing or place in quick succession lets the last one finish instead of restarting it.
  **ท่าฟาด ตี วางบล็อก กิน เริ่มจากท่าที่แขนอยู่** ไม่กระตุกไปยกแขนทันที และเปลี่ยนจากท่าหนึ่งไปอีกท่านุ่มขึ้น ไม่มีกระโดด ถ้าทำซ้ำติดๆ กัน มันจะเล่นท่าเดิมให้จบก่อนแทนการเริ่มใหม่
- Standing still, it breathes.
  ยืนเฉยๆ ก็หายใจเข้าออก

**2.22.0 — bamboo and cactus farms, one contract each, random names**
- **One contract per player**: you get your Helper Contract once, the first time you join (even with a full inventory it lands at your feet). It can't be crafted or bought any more, and it doesn't stack.
  **สัญญาจ้างคนละใบ**: ได้ครั้งเดียวตอนเข้าเกมครั้งแรก (กระเป๋าเต็มก็ตกอยู่ที่เท้า) คราฟต์หรือซื้อเพิ่มไม่ได้แล้ว และซ้อนกันไม่ได้
- **Every new helper gets its own name**, picked at random from 70 cute or cool names (Mochi, Nova, Pudding, Blaze ...; Thai players get Thai names like โมจิ, ข้าวปั้น, สายฟ้า, ภูผา). Your helpers never share a name, and you can still rename them.
  **ผู้ช่วยใหม่ได้ชื่อของตัวเอง** สุ่มจากชื่อน่ารักหรือเท่ 70 ชื่อ (โมจิ ข้าวปั้น พุดดิ้ง สายฟ้า ภูผา โนวา ...) ผู้ช่วยของเราจะไม่ซ้ำชื่อกัน และยังเปลี่ยนชื่อเองได้เหมือนเดิม
- **Automatic bamboo farm**: bamboo on mud, an observer and a piston over each stalk cut it above the first block, and the hoppers carry it to the chest. Say "สร้างฟาร์มไผ่" or "build a bamboo farm".
  **ฟาร์มไผ่อัตโนมัติ**: ไผ่ปลูกบนโคลน มี observer กับลูกสูบคอยตัดเหนือปล้องแรก แล้วฮอปเปอร์พาไผ่ไปลงหีบ สั่ง "สร้างฟาร์มไผ่" ได้เลย
- **Automatic cactus farm**: when a cactus grows three tall, an observer and a piston break it off, and the pieces go to the chest. Say how many cacti, for example "สร้างฟาร์มกระบองเพชร 6 ต้น".
  **ฟาร์มกระบองเพชรอัตโนมัติ**: พอโตถึง 3 ปล้อง observer กับลูกสูบจะหักให้ แล้วไหลลงหีบ บอกจำนวนต้นได้ เช่น "สร้างฟาร์มกระบองเพชร 6 ต้น"
- Both were tested in a real game before release, and the AI picks them too.
  ทั้งสองแบบเทสในเกมจริงก่อนปล่อย และ AI ก็เลือกใช้ได้ด้วย

**2.21.0 — lots of new moves, and the AI picks the tested designs**
- **Around 80 new animations, several of each, picked at random so it rarely repeats.** It waves hello when you place it (jump wave, bow, salute, spin), changes how it stands, walks and runs every so often (sway, arms crossed, skip, swagger, ninja run, happy run), runs ahead beckoning when it shows you the way, tiptoes when it sneaks up, and jumps with style. Every job has its own moves: mining, chopping, digging, placing, planting, crafting, fishing, eating, fighting, getting hurt. Moods too: cheering (pump, clap, backflip, dance), laughing, thinking, nodding, refusing, grumbling, sulking with its back turned, hugging a gift, begging, "boo!" when it pranks you. Standing around it fidgets on its own: stretch, yawn, sneeze, look around, check its backpack, air guitar, juggle, moonwalk, yoga, blow a raspberry and more.
  **ท่าใหม่ราว 80 ท่า แต่ละอย่างมีหลายแบบ สุ่มไม่ค่อยซ้ำ** วางลงมาจะโบกมือทักทาย (กระโดดโบก โค้ง ตะเบ๊ะ หมุนตัว) ท่ายืน เดิน วิ่งเปลี่ยนไปเรื่อยๆ (โยกตัว กอดอก เดินกระโดด เดินกร่าง วิ่งนินจา วิ่งชูมือ) ตอนนำทางจะวิ่งนำพร้อมกวักมือเรียก ตอนย่องจะเขย่ง และกระโดดมีท่า งานทุกอย่างมีท่าของมัน: ขุดแร่ ตัดไม้ ขุดดิน วางบล็อก ปลูกผัก คราฟต์ ตกปลา กิน ต่อสู้ โดนตี อารมณ์ก็มี: เชียร์ (ชูกำปั้น ปรบมือ ตีลังกา เต้น) หัวเราะ คิด พยักหน้า ปฏิเสธ บ่น หันหลังงอน กอดของขวัญ อ้อนขอของ และ "แฮ่!" ตอนแกล้ง ยืนว่างๆ ก็ทำท่าเองด้วย: บิดขี้เกียจ หาว จาม มองซ้ายขวา ค้นกระเป๋า แอร์กีตาร์ โยนของเล่น มูนวอล์ก โยคะ แลบลิ้นปลิ้นตา และอีกเยอะ
- **The AI builds the tested machines and houses**: when you ask for something that is one of the ready-made designs (iron farm, trading hall, bank, windmill ...), the AI now picks that design instead of making one up, and passes the size, the number of floors and extras like a pool.
  **AI เลือกแบบที่เทสแล้ว**: ถ้าสั่งของที่มีแบบสำเร็จอยู่แล้ว (ฟาร์มเหล็ก ห้องค้าขาย ธนาคาร กังหันลม ...) AI จะเลือกแบบนั้นแทนการคิดแบบเอง และส่งขนาด จำนวนชั้น และของเสริมอย่างสระน้ำให้ด้วย
- "build a nether fort" and "build a box house" are understood again without the AI.
  "สร้างป้อมเนเธอร์" กับ "build a box house" เข้าใจได้อีกครั้งโดยไม่ต้องใช้ AI

**2.20.1 — Ollama works without a key**
- **Ollama (local AI) needs no key, and the helper now says what is really wrong.** Before, any failed AI request said "check the key", even with Ollama. Now it tells you which it is: Ollama is not running (the helper starts the copy it installed), the model is not downloaded (with the exact `ollama pull` command), it took too long, or the answer was empty.
  **Ollama (AI ในเครื่อง) ไม่ต้องใช้ key และผู้ช่วยบอกสาเหตุจริงแล้ว** เดิมถ้าเรียก AI ไม่สำเร็จ มันจะบอกให้เช็ก key ทุกครั้ง แม้ใช้ Ollama ตอนนี้มันบอกว่าเป็นอะไร: Ollama ไม่ได้เปิด (ถ้าเป็นตัวที่มอดติดตั้งให้ มันจะเปิดให้เอง) ยังไม่ได้โหลดโมเดล (บอกคำสั่ง `ollama pull` ให้เลย) ตอบช้าเกินไป หรือตอบว่างเปล่า
- **Faster answers with Ollama**: thinking models (qwen3.5, qwen3 ...) are asked to answer at once instead of thinking first, which on a normal PC took longer than the wait. The wait for a local model is at least 90 seconds, so the first question (while the model loads) does not fail.
  **Ollama ตอบเร็วขึ้น**: โมเดลที่คิดก่อนตอบ (qwen3.5, qwen3 ...) ถูกสั่งให้ตอบเลยไม่ต้องคิด ซึ่งเดิมบนคอมทั่วไปคิดนานจนหมดเวลารอ และเวลารอ AI ในเครื่องอย่างน้อย 90 วินาที คำถามแรกตอนโมเดลกำลังโหลดจะได้ไม่พัง
- If the default model is not downloaded and no model is set, the helper uses a model your Ollama already has.
  ถ้ายังไม่ได้โหลดโมเดลเริ่มต้นและไม่ได้ตั้งชื่อโมเดลไว้ ผู้ช่วยจะใช้โมเดลที่มีอยู่ใน Ollama ของคุณแทน

**2.20.0 — redstone machines and farms, AI for every order, a helper with moods**
- **Working redstone machines and farms**, each one tested in a real game before release: sugar cane farm, pumpkin/melon farm, crop farm, iron farm, mob/XP farm, chicken cooker, villager trading hall, honey farm, item sorter, super smelter, cobblestone generator, note block song player, slime flying machine. Ask for one by name, for example "สร้างฟาร์มเหล็ก", "build an iron farm", "สร้างฟาร์มน้ำผึ้ง 3 รัง", "สร้างห้องค้าขายชาวบ้าน 5 ห้อง". When it is done the helper tells you how to use it.
  **เครื่อง redstone กับฟาร์มที่ใช้ได้จริง** ทุกเครื่องเทสในเกมจริงก่อนปล่อย: ฟาร์มอ้อย ฟาร์มฟักทอง/แตงโม ฟาร์มผัก ฟาร์มเหล็ก ฟาร์มม็อบ/XP เครื่องอบไก่ ห้องค้าขายชาวบ้าน ฟาร์มน้ำผึ้ง เครื่องคัดแยกของ ซูเปอร์สเมลเตอร์ เครื่องปั๊มหิน เครื่องเล่นเพลงโน้ตบล็อก เครื่องบินสไลม์ สั่งด้วยชื่อได้เลย สร้างเสร็จมันจะบอกวิธีใช้
- **More houses, a new look every time**: 16 designer themes, secret house with a piston bookshelf door, basement house, storage house, bank, skyscraper with a water elevator, windmill, sailing ship; houses for N players and any number of floors.
  **บ้านเยอะขึ้น และสุ่มแบบใหม่ทุกครั้ง**: 16 ธีม บ้านลับประตูชั้นหนังสือ บ้านมีเบสเมนต์ บ้านเก็บของ ธนาคาร ตึกระฟ้ามีลิฟต์น้ำ กังหันลม เรือใบ สั่งบ้านสำหรับกี่คนกี่ชั้นก็ได้
- **The AI understands every order**, not only building: with the AI on, anything you type goes through it (Gemini, OpenAI, Claude, Ollama ...), and it can also design a build you describe. The daily limit is set in Config (0 = no limit).
  **AI เข้าใจทุกคำสั่ง** ไม่ใช่แค่สร้างบ้าน เปิด AI แล้วพิมพ์อะไรก็ได้ และให้มันออกแบบสิ่งที่คุณบรรยายได้ด้วย จำนวนครั้งต่อวันตั้งใน Config (0 = ไม่จำกัด)
- **A helper with moods**: it has its own character (pick one or let it be random), gets moody and sulks sometimes, is easy to make up with, and plays small pranks.
  **ผู้ช่วยมีอารมณ์เหมือนคน**: มีนิสัยของตัวเอง (เลือกได้หรือสุ่ม) งอนบ้าง ง้อง่าย และแกล้งเล่นนิดๆ หน่อยๆ
- Plant trees, tear down a building, break blocks. Settings under Mods > Config (house cooldown, build speed, switches).
  ปลูกต้นไม้ รื้อสิ่งก่อสร้าง ทุบบล็อก และหน้าตั้งค่าใน Mods > Config

**2.19.0 — its own voice, any AI voice, and a local AI you set up in the game**
- 🔊 **The helper has its own voice now, made on your computer**: free, no key, no internet, no quota, with any AI (also Ollama, Claude ...) and without one. This is the default. English voices are in the mod (KittenTTS, 8 speakers); the **Thai voice** (Meta MMS-TTS) is downloaded once by itself (108 MB) the first time a helper speaks Thai, or with the button on the *Voice* page. It can't be packed into the mod: its licence (CC-BY-NC 4.0) does not allow it everywhere.
  **ผู้ช่วยมีเสียงของตัวเองแล้ว ทำในคอมของคุณเอง**: ฟรี ไม่ต้องใช้ key ไม่ต้องต่อเน็ต ไม่มีโควตา ใช้ได้กับ AI ทุกเจ้า (รวม Ollama, Claude) และตอนไม่ใช้ AI ด้วย เป็นค่าเริ่มต้น เสียงอังกฤษอยู่ในมอด (8 เสียง) **เสียงไทย** จะโหลดเองครั้งเดียว (108 MB) ตอนผู้ช่วยพูดไทยครั้งแรก หรือกดปุ่มในหน้า *Voice* (ใส่ในมอดไม่ได้เพราะสัญญาอนุญาต CC-BY-NC 4.0)
- 🎚️ **New *Voice* page** in the helper's menu: where the voice comes from (*Mod voice*, *AI voice for answers*, *AI voice cartoon*, *Babble*, *No voice*), **this helper's voice** (14 to pick from: 8 voices plus Tiny, Kid, Deep, Giant, Fast talker, Calm) with *Listen*, and the **AI voice** with its own service, key, model and voice: Gemini, OpenAI, OpenRouter, Groq (English), Ollama (Mac) or a custom URL. So the brain can be Groq or Claude and the voice Gemini. When the AI voice can't say a line (no quota, a language it doesn't speak) the helper says it in its own voice instead of going quiet.
  **หน้า *Voice* ใหม่**: เลือกแหล่งเสียง (เสียงของมอด / เสียง AI ตอนตอบ / เสียง AI แบบการ์ตูน / ตุดๆ / ปิด) **เลือกเสียงของผู้ช่วยแต่ละตัว** (14 แบบ) พร้อมปุ่มฟัง และตั้ง **เสียง AI** แยกจากสมองได้ (เจ้า key โมเดล เสียง) เช่น สมองใช้ Groq หรือ Claude เสียงใช้ Gemini ถ้าเสียง AI พูดประโยคไหนไม่ได้ จะใช้เสียงของมอดแทน ไม่เงียบ
- 🖥️ **Local AI setup (Ollama) in the game**: pick *Ollama* on the AI page and press *Local AI setup*: **Install Ollama** downloads the official release from github.com/ollama (Windows and Mac, no installer, no admin rights), starts it, and **downloads a model** from a list with what each one needs (with progress, cancel, delete, use). It starts with the world and stops when you leave. Free and private, but small local models are less clever than Gemini (Thai especially) and need a good graphics card. On Linux install Ollama yourself; the page finds it.
  **ตั้งค่า AI ในเครื่อง (Ollama) ในเกม**: เลือก *Ollama* ในหน้า AI แล้วกด *Local AI setup*: **Install Ollama** โหลดตัวทางการจาก github.com/ollama (Windows และ Mac ไม่ต้องติดตั้ง ไม่ต้องใช้สิทธิ์แอดมิน) เปิดให้เอง แล้ว**โหลดโมเดล**จากรายการพร้อมบอกว่าแต่ละตัวต้องใช้การ์ดจอแค่ไหน (มีแถบความคืบหน้า ยกเลิก ลบ เลือกใช้) เปิดพร้อมโลกและปิดตอนออก ฟรีและเป็นส่วนตัว แต่โมเดลเล็กฉลาดน้อยกว่า Gemini (โดยเฉพาะภาษาไทย) และต้องมีการ์ดจอดีพอ บน Linux ให้ติดตั้ง Ollama เองแล้วหน้านี้จะหาเจอ
- Fixed: the AI voice sometimes read out "say this like ..." before the line.
  แก้บั๊ก: เสียง AI บางทีอ่านคำสั่ง "say this like ..." ออกมาด้วย
- The jar is bigger now (about 60 MB): the speech engine for Windows, Mac and Linux and the English voices are inside.
  ไฟล์มอดใหญ่ขึ้น (ราว 60 MB) เพราะมีตัวทำเสียงสำหรับ Windows, Mac, Linux และเสียงอังกฤษอยู่ข้างใน

**2.18.3 — fighting with you**
- **It attacks what you attack**, like a tamed wolf: hit an iron golem, a villager, a wolf, an enderman ... and your helper joins in (before, it only ever fought monsters and just stood there watching). Your own pets and horses are never attacked.
  **มันตีตัวที่คุณตี** เหมือนหมาที่เลี้ยงไว้: ตีไอร่อนโกเลม ชาวบ้าน หมาป่า เอนเดอร์แมน ... ผู้ช่วยจะเข้ามาช่วยทันที (เดิมมันสู้แค่มอนสเตอร์ เลยยืนมองเฉยๆ) แต่สัตว์เลี้ยงกับม้าของคุณเองจะไม่โดน
- **"ไปล่ามัน", "ตีมัน", "ตีตัวนั้น", "kill it", "attack that"**: it goes for the one you are looking at, or the one you just hit, or the one that hit you (before, "ล่า" sent it off hunting animals for food).
  **"ไปล่ามัน", "ตีมัน", "ตีตัวนั้น"**: มันไปตีตัวที่คุณมองอยู่ หรือตัวที่คุณเพิ่งตี หรือตัวที่ตีคุณ (เดิม "ล่า" ทำให้มันไปล่าสัตว์หาอาหารแทน)
- **"ตีไอร่อนโกเลม", "attack the iron golem", "ฆ่าชาวบ้าน 2 ตัว"**: any creature by name, not only monsters. "สู้" / "fight" also goes first for whatever you are fighting.
  **"ตีไอร่อนโกเลม", "ฆ่าชาวบ้าน 2 ตัว"**: เรียกชื่อสัตว์ตัวไหนก็ได้ ไม่ใช่แค่มอนสเตอร์ และ "สู้" จะไปช่วยตีตัวที่คุณกำลังสู้อยู่ก่อน

**2.18.2 — the voice**
- The real AI voice is now used for **its answers to what you say** (the lines it says by itself while working are written only), so a free Gemini key's small speech quota lasts much longer.
  เสียง AI ใช้กับ**คำตอบที่ตอบคุณ**เท่านั้น (ประโยคที่พูดเองตอนทำงานเป็นข้อความ) โควตาเสียงของ key ฟรีจึงอยู่ได้นานขึ้นมาก
- When the voice can't be made it now **says why** in grey (speech quota used up, the key may not use speech, no speech model, no connection) instead of going quiet without a word; it tries again by itself after 5 minutes.
  ถ้าทำเสียงไม่ได้ จะ**บอกสาเหตุ**เป็นข้อความสีเทา (โควตาเสียงหมด key ใช้เสียงไม่ได้ ไม่มีโมเดลเสียง ต่อไม่ติด) แทนการเงียบไปเฉยๆ และลองใหม่เองใน 5 นาที
- A speech model that is gone is skipped at once (the same line is tried with the next one), so no answer is lost while it finds one that works.
  ถ้าโมเดลเสียงตัวไหนใช้ไม่ได้ จะลองตัวถัดไปทันทีกับประโยคเดิม ไม่มีคำตอบหาย

- 🤖 **New "AI" page in the helper's menu** (right-click your helper → *AI*): turn the AI on, pick the provider (Gemini, OpenAI, Claude, OpenRouter, Groq, Ollama, or your own URL), paste the **API key**, pick the **model**, press *Save and test the AI*. The helper tries it at once and tells you in chat whether it works (and why not). After a save the arrows next to *Model* go through the models your key really has.
  **หน้า "AI" ใหม่ในเมนูผู้ช่วย** (คลิกขวาที่ผู้ช่วย → *AI*): เปิด AI เลือกเจ้า วาง **API key** เลือก**โมเดล** แล้วกด *Save and test the AI* ผู้ช่วยลองต่อทันทีแล้วบอกในแชตว่าใช้ได้ไหม (ถ้าไม่ได้บอกสาเหตุ) หลังบันทึก ลูกศรข้างช่อง *Model* ไล่ดูโมเดลที่ key ใช้ได้จริง
- 🔑 The key is typed hidden (*Show* to see it), saved in `config/helperbuddy-common.toml`, and never sent back to anyone's screen (only its last 4 characters). Only the host of the world (or a server operator) can change the AI.
  key ถูกซ่อนตอนพิมพ์ บันทึกในไฟล์ config และไม่ถูกส่งกลับไปที่หน้าจอใคร (โชว์แค่ 4 ตัวท้าย) เฉพาะเจ้าของโลกหรือแอดมินที่ตั้งค่า AI ได้
- 🌐 **The language it speaks**: *Speaks: English* (the default), Thai, Japanese ... 25 languages, or *as I type*.
  **ภาษาที่มันพูด**: ค่าเริ่มต้นอังกฤษ เลือกไทย ญี่ปุ่น ... 25 ภาษา หรือ *as I type* (ตอบตามภาษาที่พิมพ์)
- 🗣️ **The way it talks, in your own words** (*Style*): "sweet and polite", "like a pirate", "พูดหยาบๆ กูมึง" ... empty = its normal way. Needs the AI to be on.
  **ลักษณะการพูดพิมพ์เองได้** (ช่อง *Style*) เว้นว่าง = แบบปกติ ต้องเปิด AI
- 🔊 A *Voice* button on the same page (auto / ai / cartoon / babble / off).
  ปุ่ม *Voice* ในหน้าเดียวกัน

Everything from 2.17.0 is in here too (gets anything, makes its own tools, X Y Z, calmer talk, speed levels, 18 outfits).
มีทุกอย่างของ 2.17.0 ด้วย
