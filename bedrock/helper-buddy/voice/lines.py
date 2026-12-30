"""What the helper says aloud. One entry = one recording in Thai and one in English.

  L(id, pattern, Thai as it is spoken, English as it is spoken)

`pattern` is a regular expression for the start of the chat message (colour codes taken out, spaces squeezed); the first
one that fits is played. Numbers, places and item names are not recorded (they are in the chat text); names that come from
a fixed list (its own names, clothes, buildings) are. "@name" is the introduction of a helper with that name."""
import re

LINES = []


def L(id, pat, th, en):
    LINES.append({"id": id, "pat": pat, "th": th, "en": en})


# ---------------------------------------------------------------- hello, who am I
NAMES = ["โมจิ", "ข้าวปั้น", "ขนมปัง", "พุดดิ้ง", "คุกกี้", "ทองหยอด", "ฝอยทอง", "ข้าวตัง", "ถั่วแดง", "น้ำผึ้ง", "มะพร้าว", "ลำไย", "ชมพู่", "ส้มโอ", "มะปราง",
         "ทับทิม", "ข้าวหอม", "ข้าวโพด", "ขนุน", "ส้มจี๊ด", "มะลิ", "ใบเตย", "ปุยฝ้าย", "ปุยเมฆ", "ฟ้าใส", "ดาวเหนือ", "ไข่มุก", "อำพัน", "หยก", "มรกต", "คาราเมล",
         "ชิฟฟอน", "ซันนี่", "ลัคกี้", "บัดดี้", "เปปเปอร์", "มัฟฟิน", "วาฟเฟิล", "โกโก้", "เต้าหู้", "ภูผา", "สายฟ้า", "พายุ", "อัคนี", "เมฆา", "นิล", "เพชร", "สิงห์",
         "ไกรสร", "เหมันต์", "โนวา", "เบลซ", "เร็กซ์", "แม็กซ์", "ลีโอ", "โอไรออน", "แอตลาส", "ไคโร", "เซน", "ริว", "ไค", "ฟินน์", "ร็อคกี้", "เอโค่", "โบลต์", "ฟลินท์",
         "แอช", "แจสเปอร์", "โคบอลต์", "คอเมท"]
NAMES_EN = ["Mochi", "Onigiri", "Bread", "Pudding", "Cookie", "Thong Yot", "Foi Thong", "Khao Tang", "Red Bean", "Honey", "Coconut", "Longan", "Rose Apple", "Pomelo",
            "Maprang", "Ruby", "Jasmine Rice", "Corn", "Jackfruit", "Kumquat", "Jasmine", "Pandan", "Cotton", "Cloudy", "Blue Sky", "North Star", "Pearl", "Amber", "Jade",
            "Emerald", "Caramel", "Chiffon", "Sunny", "Lucky", "Buddy", "Pepper", "Muffin", "Waffle", "Cocoa", "Tofu", "Phupha", "Lightning", "Storm", "Akkanee", "Mekha",
            "Onyx", "Diamond", "Singh", "Kraisorn", "Winter", "Nova", "Blaze", "Rex", "Max", "Leo", "Orion", "Atlas", "Cairo", "Zen", "Ryu", "Kai", "Finn", "Rocky", "Echo",
            "Bolt", "Flint", "Ash", "Jasper", "Cobalt", "Comet"]
assert len(NAMES) == len(NAMES_EN) == 70
for i, (a, b) in enumerate(zip(NAMES, NAMES_EN)):
    L(f"name{i:02d}", f"@{a}", f"สวัสดีครับ! ผมชื่อ{a} เป็นผู้ช่วยของคุณครับ", f"Hi! My name is {b}, and I'm your helper!")
L("greet", "สวัสดีครับ! ผมเป็นผู้ช่วยของคุณแล้ว", "สวัสดีครับ! ผมเป็นผู้ช่วยของคุณแล้วนะ มีอะไรให้ทำบอกได้เลย", "Hello! I'm your helper now. Just tell me what to do!")
L("mine_now", "ตอนนี้ผมเป็นผู้ช่วยของคุณแล้ว", "ตอนนี้ผมเป็นผู้ช่วยของคุณแล้วนะครับ!", "I'm your helper now!")
L("who", "ผมชื่อ ", "ผมเป็นผู้ช่วยของคุณครับ ขุดแร่ ตัดไม้ สร้างบ้าน หาอาหาร แล้วก็ช่วยสู้ได้ด้วย", "I'm your helper! I can mine, chop wood, build houses, find food, and fight.")
L("rename", "จากนี้ไปเรียกผมว่า", "ชื่อใหม่เหรอ? ชอบเลยครับ!", "A new name? I love it!")
L("hello", "สวัสดีครับ! ตอนนี้ผมกำลัง", "สวัสดีครับ! มีอะไรให้ช่วยไหม?", "Hello there! Need a hand?")
L("bye_forever", "ขอบคุณที่ใช้งานนะครับ ลาก่อน", "ขอบคุณที่ดูแลผมนะครับ ลาก่อน!", "Thanks for taking care of me. Goodbye!")
L("settings", "บันทึกการตั้งค่าแล้ว", "บันทึกการตั้งค่าแล้ว!", "Settings saved!")
L("voice_test", "ทดสอบเสียง", "ทดสอบเสียงครับ ได้ยินผมไหม? ถ้าดังไปก็เบาได้นะ", "Voice test! Can you hear me? Turn me down if I'm too loud.")

# ---------------------------------------------------------------- come, follow, stay
L("follow", "หยุดงานแล้ว จะเดินตามคุณ", "หยุดงานแล้ว จะเดินตามคุณไปนะครับ", "Okay, I'm right behind you!")
L("stay", "โอเค ผมจะหยุดรออยู่ตรงนี้", "โอเค ผมจะรออยู่ตรงนี้นะ", "Okay, I'll wait right here.")
L("sit", "นั่งรออยู่ตรงนี้", "นั่งรออยู่ตรงนี้นะครับ", "I'll sit here and wait.")
L("come", "มาแล้วครับ!", "มาแล้วครับ! จะเดินตามคุณไปนะ", "I'm here! Lead the way.")
L("coming", "กำลังไปหาคุณ", "กำลังไปหาคุณครับ จะเดินตามไปนะ", "On my way to you!")
L("arrived", "ถึงแล้วครับ", "ถึงแล้วครับ!", "I made it!")
L("wrong_dim", "ผู้ช่วยอยู่คนละมิติ", "ผมอยู่คนละมิติกับบ้านที่กำลังสร้าง พาผมกลับไปที่เดิมก่อนนะ", "The house is in another dimension. Please take me back there first.")

# ---------------------------------------------------------------- work
L("mine_go", "ไปหาแร่แล้วนะ", "ไปหาแร่แล้วนะ! เดี๋ยวขุดมาให้", "Off to find some ores!")
L("mine_no_tool", "โหมดขุดแร่! แต่ผมยังไม่มี|ยังไม่มีอีเต้อ", "ผมยังไม่มีอีเต้อเลย ส่งให้ผมหน่อยนะ", "I don't have a pickaxe yet. Could you give me one?")
L("chop_go", "ไปตัดไม้แล้วนะ", "ไปตัดไม้แล้วนะ! ตัดเสร็จจะปลูกคืนให้ด้วย", "Off to chop some wood! I'll plant new trees too.")
L("chop_no_tool", "โหมดตัดไม้! แต่ผมยังไม่มี|ยังไม่มีขวาน", "ผมยังไม่มีขวานเลย ส่งให้ผมหน่อยนะ", "I don't have an axe yet. Could you give me one?")
L("gather", "ไปเก็บ.*แล้วนะ!(?!.*ต้องใช้)", "ไปเก็บให้แล้วนะ!", "I'll go get it!")
L("gather_tool", "ไปเก็บ.*แล้วนะ!", "ไปเก็บให้แล้วนะ แต่ผมต้องใช้เครื่องมือด้วย ส่งมาให้หน่อยนะ", "I'll go get it, but I need the right tool first.")
L("food_go", "ไปหาอาหารแล้วนะ", "ไปหาอาหารแล้วนะ! เดี๋ยวกลับมา", "I'm off to find some food!")
L("dig_go", "สร้างเหมือง!(?!.*ต้องใช้)", "ไปสร้างเหมืองแล้วนะ! ใส่คบเพลิงให้ผมด้วยก็ดี", "Time to dig a mine! Some torches would help.")
L("dig_tool", "สร้างเหมือง!", "ไปสร้างเหมืองแล้วนะ แต่ผมยังขาดเครื่องมือ ส่งมาให้ผมด้วยนะ", "I'm ready to dig a mine, but I still need tools.")
L("dig_ok", "รับทราบ! สร้างเหมือง", "รับทราบครับ! เดี๋ยวขุดเหมืองให้", "Got it! One mine coming up.")
L("cancel", "ยกเลิกงานแล้ว", "ยกเลิกงานแล้ว ผมรออยู่ตรงนี้นะ", "Job cancelled. I'll wait here.")
L("cancel_none", "โอเค ไม่มีงานค้างอยู่", "ไม่มีงานค้างอยู่ครับ ผมรออยู่ตรงนี้นะ", "Nothing to cancel. I'll wait here.")
L("cancel_mine", "ยกเลิกงานสร้างเหมือง", "ยกเลิกงานสร้างเหมืองแล้วครับ", "I've stopped digging the mine.")
L("cancel_house", "ยกเลิกงานสร้างบ้าน", "ยกเลิกงานสร้างบ้านแล้วครับ", "I've stopped building the house.")
L("resume_mine", "ไปสร้างเหมืองต่อ", "ไปสร้างเหมืองต่อละนะ!", "Back to digging the mine!")
L("resume_house", "ไปสร้างบ้านต่อ", "ไปสร้างบ้านต่อละนะ!", "Back to building the house!")
L("resume_none", "ไม่มีงานค้างไว้เลย", "ไม่มีงานค้างไว้เลยครับ สั่งงานใหม่ได้เลย", "There's nothing to continue. Give me a new job!")
L("all_ores", "ตั้งให้ขุด ทุกแร่", "โอเค ผมจะขุดทุกแร่เลย", "Okay, I'll mine every ore!")
L("some_ores", "ตั้งให้ขุด เฉพาะ", "โอเค ผมจะขุดเฉพาะแร่ที่สั่งนะ", "Okay, I'll only mine the ores you picked.")
L("need_pickaxe", "ผมต้องการอีเต้อ", "ผมต้องการอีเต้อครับ ส่งให้ผมหน่อยนะ", "I need a pickaxe, please!")
L("need_shovel", "ผมต้องการพลั่ว", "ผมต้องการพลั่วครับ ส่งให้ผมหน่อยนะ", "I need a shovel, please!")
L("need_axe", "ผมต้องการขวาน", "ผมต้องการขวานครับ ส่งให้ผมหน่อยนะ", "I need an axe, please!")
L("too_hard", "เจอ .*แต่อีเต้อนี้ขุดไม่ได้|ทางเหมืองมี", "เจอแร่ดีแล้ว แต่อีเต้อนี้ขุดไม่ได้ ขออันที่ดีกว่านี้หน่อยนะ", "I found something good, but this pickaxe can't break it. I need a better one.")
L("broke_spare", ".*พังแล้ว! ผมเปลี่ยนไปใช้", "เครื่องมือพังแล้ว ผมใช้อันสำรองแทนนะ", "My tool broke! I'll use the spare one.")
L("broke_weapon", ".*พังแล้ว! ส่งอาวุธ", "อาวุธพังแล้ว! ส่งอันใหม่ให้หน่อยนะ", "My weapon broke! Please send me a new one.")
L("broke", ".*พังแล้ว!", "เครื่องมือพังแล้ว! ส่งอันใหม่ให้หน่อยนะ", "My tool broke! Please send me a new one.")
L("bag_full_chest", "กระเป๋าเต็ม เลยเอาของ", "กระเป๋าเต็ม ผมเลยเอาของไปเก็บในหีบให้แล้วนะ", "My bag was full, so I put things in the chest.")
L("bag_full_skip", "กระเป๋าเต็มแล้ว ได้", "กระเป๋าเต็มแล้ว ข้ามไปขั้นต่อไปนะ", "My bag is full, moving on to the next step.")
L("bag_full_stop", "กระเป๋าเต็มแล้ว!", "กระเป๋าเต็มแล้ว! ผมหยุดพักก่อนนะ มารับของหน่อย", "My bag is full! I'll take a break. Come get your stuff!")
L("bag_full_mine", "กระเป๋าผมเต็มแล้ว ใช้ของ", "กระเป๋าผมเต็มแล้ว ใช้ของไปก่อนนะ แล้วค่อยส่งมาใหม่", "My bag is full. Let me use some of this first.")
L("bag_full", "กระเป๋าผมเต็มแล้ว", "กระเป๋าผมเต็มแล้ว รับของออกไปก่อนนะ", "My bag is full. Please take something out first.")
L("roam_mine", "แถวนี้ไม่เหลือแร่", "แถวนี้ไม่เหลือแร่แล้ว ลองพาผมไปที่ถ้ำหรือใต้ดินดูนะ", "There are no ores left here. Take me to a cave!")
L("roam_chop", "แถวนี้ไม่เหลือต้นไม้", "แถวนี้ไม่เหลือต้นไม้แล้ว ลองพาผมไปที่ป่านะ", "There are no trees left here. Take me to a forest!")
L("roam_gather", "แถวนี้ไม่เหลือบล็อก", "แถวนี้ไม่เหลือแล้ว ลองพาผมไปที่อื่นนะ", "There's nothing left here. Let's try another place.")
L("roam_food", "แถวนี้ไม่มีสัตว์", "แถวนี้ไม่มีอาหารให้หาแล้ว ลองพาผมไปที่อื่นนะ", "There's no more food around here. Let's try another place.")
# the mine
L("mine_deep", "ลงลึกต่อไม่ได้", "ลงลึกต่อไม่ได้แล้ว ผมขุดอุโมงค์ที่ชั้นนี้แทนนะ", "I can't go any deeper, so I'll dig at this level.")
L("mine_blocked", "อุโมงค์หลักไปต่อไม่ได้", "อุโมงค์ไปต่อไม่ได้แล้ว งานเหมืองจบแค่นี้นะ", "The tunnel is blocked. The mine ends here.")
L("mine_done", "สร้างเหมืองเสร็จแล้ว", "สร้างเหมืองเสร็จแล้ว! ผมรออยู่ในเหมืองนะ", "The mine is finished! I'm waiting inside.")
L("mine_torch", "ถ้าใส่ คบเพลิง", "ถ้าให้คบเพลิงผม ผมจะปักไฟในเหมืองให้ด้วยนะ", "Give me some torches and I'll light up the mine.")
L("mine_dim", "เหมืองที่สั่งไว้อยู่คนละมิติ", "เหมืองอยู่คนละมิติกับผม พาผมกลับไปก่อนนะ", "The mine is in another dimension. Please take me back first.")
L("mine_progress", "สร้างเหมืองไปแล้ว", "เหมืองคืบหน้าไปเรื่อยๆ แล้วนะ", "The mine is coming along nicely.")
# plans
L("plan", "รับทราบ! ผมจะทำตามนี้", "รับทราบครับ! ผมจะทำตามที่สั่งเลย", "Got it! I'll do all of that.")
L("plan_last", "ขั้นสุดท้าย:", "ขั้นสุดท้ายแล้ว ผมจะทำไปเรื่อยๆ จนกว่าจะสั่งใหม่นะ", "Last step! I'll keep going until you tell me to stop.")
L("plan_step_next", "✔.*ต่อไป:", "เสร็จไปหนึ่งอย่าง ไปทำอันต่อไปนะ", "One thing done, on to the next!")
L("plan_step", "✔", "เสร็จแล้วครับ!", "All done!")
L("plan_done", "ทำครบทุกอย่างที่สั่งแล้ว", "ทำครบทุกอย่างที่สั่งแล้วครับ!", "I finished everything you asked for!")
L("plan_short", "หา.*ได้ไม่ครบ", "หาได้ไม่ครบนะ ข้ามไปขั้นต่อไปละกัน", "I couldn't find enough. Moving on to the next step.")
L("skip", "ข้าม \"|ไม่เข้าใจ \"", "อันนี้ผมไม่เข้าใจ ขอข้ามไปก่อนนะ", "I didn't get that part, so I'll skip it.")
L("repeat", "ได้ครับ ทำซ้ำ", "ได้ครับ ทำอีกรอบ!", "Sure, one more time!")
L("repeat_none", "ยังไม่มีงานก่อนหน้า", "ยังไม่มีงานก่อนหน้าให้ทำซ้ำเลยครับ", "There's no earlier job to repeat.")
L("unknown", "ขอโทษครับ ผมไม่แน่ใจ", "ขอโทษครับ ผมไม่แน่ใจว่าหมายถึงอะไร ลองเลือกจากรายการดูนะ", "Sorry, I'm not sure what you mean. Try picking from the list.")
L("speed_max", "นี่ก็เร็วสุดแล้ว", "นี่ก็เร็วสุดแล้วครับ!", "This is my top speed!")
L("speed_same", "ทำงานความเร็วปกติอยู่แล้ว|ความเร็วตอนนี้", "ตอนนี้ก็ความเร็วนี้อยู่แล้วครับ", "I'm already at that speed.")
L("speed_turbo", "ได้เลย! ทำงานแบบเทอร์โบ", "ได้เลย! เปิดเทอร์โบแล้ว!", "You got it! Turbo mode, on!")
L("speed_up", "ได้เลย! ทำงานแบบ", "ได้เลย! เร่งมือแล้วนะ", "You got it! Speeding up!")
L("speed_down", "โอเค ทำแบบ", "โอเค ผมจะทำช้าลงนะครับ", "Okay, I'll slow down.")

# ---------------------------------------------------------------- things handed over
L("got_tool", "ได้รับ .*ขอบคุณครับ!", "ได้เครื่องมือแล้ว ขอบคุณครับ!", "A new tool! Thank you!")
L("got_item", "เก็บ .* ไว้ในกระเป๋าแล้ว", "เก็บไว้ในกระเป๋าแล้วครับ", "I'll keep it in my bag.")
L("gave", "ส่งของคืนให้แล้ว|ส่งของที่ขุด|เอาของมาส่งให้แล้ว", "เอาของมาให้แล้วครับ!", "Here's your stuff!")
L("gave_tool", "คืน .* ให้แล้ว$", "คืนเครื่องมือให้แล้วครับ", "Here's your tool back.")
L("gave_none", "กระเป๋าผมว่างอยู่|ผมไม่มีของจะให้|ยังไม่มีของที่ขุด", "ผมไม่มีของจะให้เลยครับ", "I don't have anything to give you.")
L("hold", "ถือของที่จะให้", "ถือของที่จะให้ผมไว้ในมือก่อนนะ", "Hold the item in your hand first.")
L("book", "หนังสือเล่มนี้เก็บไว้", "หนังสือเล่มนี้เก็บไว้สั่งงานผมนะครับ", "Keep that book, you use it to give me orders!")
L("your_bag_full", "กระเป๋าคุณเต็มอยู่", "กระเป๋าคุณเต็มอยู่ ทำที่ว่างก่อนนะ", "Your bag is full. Make some room first.")
L("chest_put", "เก็บของเข้าหีบแล้ว", "เก็บของเข้าหีบแล้วครับ!", "Everything's in the chest!")
L("chest_full", "หีบเต็ม", "หีบเต็มหมดแล้ว เก็บไม่ได้เลย", "The chests are all full!")
L("chest_none", "ไม่เจอหีบแถวนี้", "ไม่เจอหีบแถวนี้เลย ของยังอยู่ที่ผมนะ", "I can't find a chest here, so I'll hold on to it.")

# ---------------------------------------------------------------- health, food, fighting
L("level2", "เลเวลอัป! ตอนนี้ผม เลเวล 2", "เลเวลอัป! ตอนนี้ผมเลเวลสองแล้ว!", "Level up! I'm level two now!")
L("level3", "เลเวลอัป! ตอนนี้ผม เลเวล 3", "เลเวลอัป! ตอนนี้ผมเลเวลสามแล้ว!", "Level up! I'm level three now!")
L("level4", "เลเวลอัป! ตอนนี้ผม เลเวล 4", "เลเวลอัป! ผมเลเวลสูงสุดแล้ว!", "Level up! I've reached the top level!")
L("level_info", "เลเวล \\d", "เลเวลของผมอยู่ในแชทนะครับ ยิ่งทำงานยิ่งเก่งขึ้น", "My level is in the chat. The more I work, the stronger I get!")
L("ko", "ผมสลบแล้ว", "ผมสลบแล้ว... เอาอาหารมาให้กินหน่อย อะไรก็ได้", "I'm down! Please bring me some food, anything!")
L("ko_still", "ผมยังสลบอยู่|ผมสลบอยู่", "ผมยังสลบอยู่เลย ให้อาหารผมก่อนนะ", "I'm still knocked out. Please feed me first.")
L("wake", "ผมฟื้นแล้ว", "ผมฟื้นแล้ว! พร้อมลุยต่อครับ", "I'm back on my feet! Let's go!")
L("rotten", "ไม่เอาเนื้อเน่า", "ไม่เอาเนื้อเน่านะครับ! กินแล้วท้องเสีย", "No rotten meat, please! It makes my tummy hurt.")
L("full", "อิ่มแล้วครับ|ยังอิ่มอยู่", "ผมยังอิ่มอยู่ครับ เลือดเต็มแล้ว", "I'm full, thanks! My health is at the top.")
L("eat_ko", "อร่อย! \\(", "อร่อย! แต่ยังลุกไม่ไหว ขออีกหน่อยนะ", "Yum! But I still can't get up. A little more, please.")
L("eat", "ขอบคุณครับ อร่อยมาก", "ขอบคุณครับ อร่อยมาก!", "Thank you, that was delicious!")
L("eat_self", "กิน .* ไป 1 ชิ้น|ผมเจ็บนิดหน่อย", "ผมขอกินอะไรหน่อยนะ เจ็บนิดหน่อย", "I'm a little hurt, so I had a snack.")
L("eat_none", "ในกระเป๋าผมไม่มีอาหาร", "ในกระเป๋าผมไม่มีอาหารเลย", "There's no food in my bag.")
L("hungry_go", "ผมหิวแล้ว .*ขอไปหาอาหาร", "ผมหิวแล้ว ขอไปหาอาหารก่อนนะ เดี๋ยวกลับมา", "I'm hungry! I'll go find some food and be right back.")
L("hungry_ask", "ผมหิวแล้ว|เลือดผม \\d", "ผมหิวแล้ว มีอะไรให้กินไหม?", "I'm hungry. Do you have anything to eat?")
L("hungry_back", "ได้อาหารแล้ว", "ได้อาหารแล้ว กลับไปทำงานต่อนะ", "I got some food. Back to work!")
L("cooked", "ทำอาหารเสร็จแล้ว", "ทำอาหารเสร็จแล้วครับ!", "Dinner's ready!")
L("cook_no", "ทำอาหารไม่ได้", "ยังทำอาหารไม่ได้ ผมต้องมีเนื้อดิบกับถ่านหินก่อนนะ", "I can't cook yet. I need raw meat and some coal.")
L("no_fight", "โอเค ผมจะไม่สู้", "โอเค ผมจะไม่สู้กับมอนสเตอร์แล้ว", "Okay, no more fighting.")
L("fight_go", "ลุยเลย!", "ลุยเลย! เดี๋ยวผมจัดการให้", "Let's go! I'll take care of it!")
L("fight_ok", "จัดให้ครับ!", "จัดให้ครับ!", "I'm on it!")
L("fight_ready", "พร้อมสู้ครับ!", "พร้อมสู้ครับ! ใครเข้ามาผมจัดการเอง", "Ready to fight! I'll protect you.")
L("no_target", "ไม่เห็น.*แถวนี้", "ไม่เห็นแถวนี้เลยครับ", "I don't see any around here.")
L("which_one", "ตัวไหนครับ", "ตัวไหนครับ? มองไปที่มัน แล้วสั่งอีกทีนะ", "Which one? Look at it and tell me again.")

# ---------------------------------------------------------------- building
HOUSES = [  # as the game writes it, as it is spoken, English
    ("บ้านไม้คันทรี", None, "a cottage"), ("บ้านยุคกลางไม้ครึ่งปูน", None, "a Tudor house"), ("บ้านยุคกลาง", None, "a medieval house"), ("บ้านโมเดิร์นขาวดำ", None, "a black and white modern house"),
    ("บ้านโมเดิร์นกระจก", None, "a modern glass house"), ("บ้านโมเดิร์นไม้", None, "a modern wooden house"), ("บ้านโมเดิร์น", None, "a modern house"), ("เรือนไทย", None, "a Thai house"),
    ("บ้านสแกนดิเนเวีย", None, "a Scandinavian house"), ("บ้านญี่ปุ่น", None, "a Japanese house"), ("บ้านเมดิเตอร์เรเนียน", None, "a Mediterranean villa"), ("บ้านโกธิคมืด", None, "a gothic house"),
    ("บ้านซากุระ", None, "a cherry blossom cottage"), ("บ้านลอฟท์อิฐ", None, "a brick loft"), ("บ้านริมทะเล", None, "an ocean villa"), ("บ้านเนเธอร์", None, "a Nether chalet"),
    ("บ้านทะเลทราย", None, "a desert house"), ("บ้านไม้ไผ่ทรอปิคอล", None, "a tropical bamboo house"), ("บ้านหินคันทรี", None, "a stone manor"), ("บ้านป่าโกงกาง", None, "a mangrove hut"),
    ("บ้านชาเลต์หิมะ", None, "a snowy chalet"), ("บ้านหรูขาวทอง", None, "a white and gold luxury house"), ("บ้านเห็ดเทพนิยาย", None, "a fairy mushroom house"),
    ("บ้านทรงไทยไม้สัก", None, "a Thai teak house"), ("บ้านฟาร์มคันทรี", None, "a red farmhouse"),
    ("บ้านใต้ดิน", None, "an underground house"), ("หอคอย", None, "a tower"), ("ปราสาท", None, "a castle"), ("บ้านต้นไม้", None, "a treehouse"), ("บ้านหรู / คฤหาสน์", "คฤหาสน์", "a mansion"),
    ("บ้านหลบภัย / เซฟเฮาส์", "บ้านหลบภัย", "a safe house"), ("ประภาคาร", None, "a lighthouse"), ("อิกลู", None, "an igloo"), ("ปิรามิด", "พีระมิด", "a pyramid"), ("ป้อมเนเธอร์", None, "a Nether fortress"),
    ("บ้านทรงกล่อง", None, "a box house"), ("โรงแรม", None, "a hotel"), ("โรงพยาบาล", None, "a hospital"), ("คุก", None, "a prison"), ("โรงเรียน", None, "a school"), ("ห้องสมุด", None, "a library"),
    ("โบสถ์", None, "a church"), ("โรงนา / คอกม้า / ฟาร์ม", "โรงนา", "a barn"), ("ตลาด / ร้านค้า", "ตลาด", "a market"), ("รูปปั้น / โมเดลพิกเซล", "รูปปั้น", "a statue"), ("ประตูเนเธอร์", None, "a Nether portal"),
    ("บ้านลับ", None, "a secret house"), ("บ้านมีเบสเมนต์", "บ้านมีห้องใต้ดิน", "a house with a basement"), ("บ้านเก็บของ", None, "a storage house"), ("ธนาคาร", None, "a bank"), ("ตึกระฟ้า", None, "a skyscraper"),
    ("ลิฟต์น้ำ", None, "a water elevator"), ("กังหันลม", None, "a windmill"), ("เรือใบ/เรือโจรสลัด", "เรือ", "a ship"),
    ("ประตูอัตโนมัติ", None, "an automatic door"), ("ไฟพื้นเปิดปิด", None, "a floor lamp"), ("เตาเผาอัตโนมัติ", None, "an auto smelter"), ("ซูเปอร์สเมลเตอร์", "ซุปเปอร์สเมลเตอร์", "a super smelter"),
    ("เครื่องคัดแยกของ", None, "an item sorter"), ("เครื่องปั๊มหิน", None, "a cobblestone generator"), ("เครื่องเล่นเพลงโน้ตบล็อก", "เครื่องเล่นเพลง", "a music player"), ("ฟาร์มอ้อยอัตโนมัติ", "ฟาร์มอ้อย", "a sugar cane farm"),
    ("ฟาร์มไผ่อัตโนมัติ", "ฟาร์มไผ่", "a bamboo farm"), ("ฟาร์มกระบองเพชร", None, "a cactus farm"), ("ฟาร์มฟักทอง/แตงโม", "ฟาร์มฟักทองแตงโม", "a pumpkin and melon farm"), ("ฟาร์มผักกดปุ่ม", "ฟาร์มผัก", "a vegetable farm"),
    ("ฟาร์มรวงผึ้ง", None, "a honey farm"), ("เครื่องอบไก่อัตโนมัติ", "เครื่องอบไก่", "a chicken cooker"), ("ห้องค้าขายชาวบ้าน", None, "a trading hall"), ("ฟาร์มม็อบ/XP", "ฟาร์มม็อบ", "a mob farm"),
    ("ฟาร์มเหล็ก", None, "an iron farm"),
]
for i, (game, spoken, en) in enumerate(HOUSES):
    s = spoken or game
    L(f"built{i:02d}", f"สร้าง{re.escape(game)}เสร็จแล้ว", f"สร้าง{s}เสร็จแล้ว! มาดูเร็ว!", f"Your {re.sub('^an? ', '', en)} is finished! Come and see!")
    L(f"build{i:02d}", f"รับทราบ! {re.escape(game)}", f"รับทราบ! เดี๋ยวสร้าง{s}ให้ครับ", f"Got it! I'll build you {en}.")
L("built", "สร้าง.*เสร็จแล้ว", "สร้างเสร็จแล้ว! มาดูเร็ว!", "It's finished! Come and see!")
L("build_ok", "รับทราบ! ", "รับทราบครับ! เดี๋ยวสร้างให้เลย", "Got it! I'll build it for you.")
L("build_start", "เริ่มสร้างบ้านแล้ว", "เริ่มสร้างแล้วนะ! รอดูได้เลย", "I'm starting to build! Watch this!")
L("build_which", "อยากได้บ้านแบบไหน", "อยากได้บ้านแบบไหนครับ? เลือกได้เลย", "What kind of house would you like? Pick one!")
L("build_as_said", "เข้าใจแล้ว!|จัดให้ตามนั้น", "เข้าใจแล้ว! จัดให้ตามนั้นครับ", "Understood! Just the way you want it.")
L("build_unsure", "ผมยังไม่แน่ใจว่า", "ผมยังไม่แน่ใจว่าหมายถึงบ้านแบบไหน ลองเลือกในหน้าต่างดูนะ", "I'm not sure which house you mean. Try picking one in the window.")
L("build_portal", "ประตูเนเธอร์ต้องใช้ของจริง", "ประตูเนเธอร์ต้องใช้ออบซิเดียนสิบก้อน กับเหล็กไฟหนึ่งอันนะ", "A Nether portal needs ten obsidian and one flint and steel.")
L("build_way", "ขอทางหน่อย", "ขอทางหน่อยครับ จะวางบล็อก", "Excuse me, I need to put a block there.")
L("build_empty", "บล็อกหมดแล้ว", "บล็อกหมดแล้ว รอเอามาให้อยู่นะ!", "I'm out of blocks! Please bring me some more.")
L("build_got", "รับบล็อกจากคุณแล้ว", "ได้บล็อกแล้ว ขอบคุณครับ!", "Thanks for the blocks!")
L("build_none", "ในกระเป๋าคุณไม่มีบล็อก", "ในกระเป๋าคุณไม่มีบล็อกที่ต้องใช้เลย ไปหามาให้ผมหน่อยนะ", "You don't have the blocks I need. Could you find some?")
L("build_missing", "ยังขาดอีก", "ยังขาดบล็อกอีกนิดหน่อยนะ ดูในแชทได้เลย", "I still need a few more blocks. Check the chat.")
L("no_flying", "เครื่องบินสไลม์", "เครื่องบินสไลม์บินในเกมนี้ไม่ได้ครับ ลองเครื่องอื่นดูไหม?", "The slime flying machine can't fly in this edition. Want to try another machine?")
# how to use what it built
L("use_autodoor", "เดินเหยียบแผ่นหน้าประตู", "เดินเหยียบแผ่นหน้าประตูได้เลย ประตูจะเปิดเอง", "Just step on the plate, and the door opens by itself.")
L("use_lamp", "กดคันโยกเพื่อเปิด", "กดคันโยกเพื่อเปิดปิดไฟได้เลย", "Flip the lever to turn the lights on and off.")
L("use_smelter", "ใส่ของที่จะเผาในหีบบน", "ใส่ของที่จะเผาในหีบบน ใส่ถ่านในหีบข้าง แล้วรอเก็บที่หีบล่างนะ", "Put items in the top chest and coal in the side chest. Collect them at the bottom.")
L("use_supersmelter", "ใส่ของที่จะเผากับถ่าน", "ใส่ของกับถ่านในหีบด้านบน แล้วรอเก็บที่หีบข้างล่างนะ", "Put items and coal in the top chests, and collect everything at the bottom.")
L("use_music", "กดปุ่มเพื่อเล่นเพลง", "กดปุ่มเพื่อเล่นเพลงได้เลย", "Press the button to play the song.")
L("use_growfarm", "พออ้อยสูง|พอไผ่สูง|พอกระบองเพชรสูง|พอลูกโต", "พอโตแล้วลูกสูบจะตัดให้เอง แล้วไหลลงหีบ อยู่ใกล้ๆ ฟาร์มไว้นะ", "When it grows, the pistons cut it and it goes into the chest. Stay close to the farm.")
L("use_cropfarm", "ผักโตแล้วกดปุ่ม", "ผักโตแล้วกดปุ่มทีนึง น้ำจะพัดผักลงหีบให้", "When the crops are ready, press the button and the water brings them to the chest.")
L("use_chicken", "มีไก่ 3 ตัว", "ไก่สุกจะลงหีบเอง อยู่ใกล้ๆ ไก่ไว้นะ มันถึงจะออกไข่", "Cooked chicken lands in the chest. Stay close so the hens lay eggs.")
L("use_trading", "ชาวบ้านเข้าห้องครบ", "ชาวบ้านเข้าห้องครบแล้ว ค้าขายได้เลย อย่าทุบเตียงบนหลังคานะ", "The villagers are all in. Start trading, and don't break the beds on the roof!")
L("use_honey", "ปล่อยผึ้งไว้", "พอรังเต็ม รวงผึ้งจะลงหีบเอง กรรไกรพังแล้วเติมใหม่ด้วยนะ", "When a hive is full, the honeycomb drops into the chest. Add new shears when they break.")
L("use_sorter", "ใส่ของในหีบบนสุด", "ใส่ของในหีบบนสุดได้เลย เครื่องจะคัดแยกให้เอง", "Put your items in the top chest, and the machine sorts them for you.")
L("use_mobfarm", "ฟาร์มม็อบต้องมืด", "ยืนห่างจากชั้นบนหน่อยนะ ม็อบถึงจะเกิด แล้วตีผ่านช่องข้างล่างได้เลย", "Stay away from the top floor so mobs can spawn, then hit them through the gap below.")
L("use_cobble", "ขุดหินตรงช่อง", "ขุดหินตรงช่องได้เรื่อยๆ เดี๋ยวก้อนใหม่ก็มาเอง", "Keep mining the stone, a new one always comes back.")
L("use_ironfarm", "ฟาร์มเหล็กเริ่มทำงาน", "อยู่ใกล้ๆ ฟาร์มนะ อย่าทุบเตียงหรือบล็อกงานของชาวบ้าน", "Stay near the farm, and don't break the villagers' beds or work blocks.")
L("use_secret", "ดึงคันโยกแล้วชั้นหนังสือ", "ดึงคันโยกแล้วชั้นหนังสือจะเปิดทางเข้าห้องลับ อย่าบอกใครล่ะ", "Pull the lever and the bookshelf opens. Don't tell anyone!")
L("use_elevator", "เข้าช่องฟองอากาศ|ในตึกมีลิฟต์น้ำ", "มีลิฟต์น้ำนะ ช่องนึงพาขึ้น อีกช่องพาลง", "There's a water elevator. One side goes up, the other goes down.")
# trees and tearing down
L("planted", "ปลูกต้นไม้เสร็จแล้ว", "ปลูกต้นไม้เสร็จแล้วครับ!", "The trees are planted!")
L("planted_some", "ปลูกไป", "ปลูกได้แค่นี้ก่อนนะครับ", "That's all I could plant for now.")
L("no_saplings", "ผมไม่มีต้นกล้า", "ผมไม่มีต้นกล้าเลย ส่งให้ผมก่อนนะ", "I don't have any saplings. Please give me some.")
L("no_soil", "แถวนี้ไม่มีดินว่าง", "แถวนี้ไม่มีที่ปลูกต้นไม้เลย ไปที่โล่งๆ กันเถอะ", "There's no room for trees here. Let's go somewhere open.")
L("wreck_start", "เริ่มรื้อแล้วนะ", "เริ่มรื้อแล้วนะ! หีบผมไม่แตะหรอก", "Tearing it down! I won't touch the chests.")
L("wreck_done", "รื้อเสร็จแล้ว", "รื้อเสร็จแล้ว! ของอยู่ในกระเป๋าผมนะ", "All torn down! The blocks are in my bag.")
L("break_done", "ทุบเสร็จแล้ว", "ทุบเสร็จแล้วครับ!", "All smashed!")
L("wreck_none", "ไม่เจอสิ่งก่อสร้าง", "ไม่เจอสิ่งก่อสร้างให้รื้อครับ มองไปที่มันแล้วสั่งใหม่นะ", "I don't see a building to tear down. Look at it and ask again.")
L("break_none", "แถวนี้ไม่(?:เจอ|มี).*(?:ทุบ|บล็อก)", "แถวนี้ไม่มีบล็อกแบบนั้นเลยครับ", "There are no blocks like that around here.")

# ---------------------------------------------------------------- clothes
OUTFITS = [("ชุดช่างสีน้ำเงิน", "blue work clothes"), ("ชุดช่างสีแดง", "red work clothes"), ("ชุดช่างสีเขียว", "green work clothes"), ("ชุดช่างสีม่วง", "purple work clothes"),
           ("ชุดช่างสีส้ม", "orange work clothes"), ("ชุดช่างสีดำ", "black work clothes"), ("ชุดอัศวิน", "a knight"), ("ชุดนินจา", "a ninja"), ("ชุดเชฟ", "a chef"), ("ชุดโจรสลัด", "a pirate"),
           ("ชุดนักบินอวกาศ", "an astronaut"), ("ชุดพ่อมด", "a wizard"), ("ชุดซานต้า", "Santa"), ("ชุดชาวนา", "a farmer"), ("ชุดหุ่นยนต์", "a robot"), ("ชุดคนงานเหมือง", "a miner"),
           ("ชุดหมอ", "a doctor"), ("ชุดตำรวจ", "a police officer")]
for i, (a, b) in enumerate(OUTFITS):
    L(f"outfit{i:02d}", f"เปลี่ยน(?:ชุดใหม่)?เป็น{a}", f"เปลี่ยนเป็น{a}แล้ว! หล่อไหมล่ะ?", f"Look, I'm wearing {b}! Do I look good?" if i < 6 else f"Look, I'm {b} now! Do I look good?")
L("outfits", "ผมมี \\d+ ชุด", "ผมมีตั้งสิบแปดชุดเลยนะ อยากให้ใส่ชุดไหนบอกได้เลย", "I have eighteen outfits! Tell me which one to wear.")

# ---------------------------------------------------------------- feelings
for tag, rows in {
    "refuse": [("ไม่อยากทำอ่ะ ขี้เกียจ", "ไม่อยากทำอ่ะ ขี้เกียจ... ขอพักก่อน", "I don't wanna... I feel lazy. Let me rest first."), ("เดี๋ยวก่อนนะ ยังไม่อยากลุก", "เดี๋ยวก่อนนะ ยังไม่อยากลุก", "Later... I don't want to get up yet."),
               ("\\.\\.\\.ไม่ทำ", "ไม่ทำ... ยังงอนอยู่", "No... I'm still upset."), ("ขอไม่ทำได้ไหม", "ขอไม่ทำได้ไหมครับ ตอนนี้ไม่อยากคุยด้วย", "Can I say no? I don't feel like talking right now."),
               ("ไม่ทำ! ใจร้าย", "ไม่ทำ! ใจร้ายกับผมก่อนนี่ ง้อก่อนสิ", "No! You were mean to me first. Say something nice!"), ("งอนแล้ว ไม่ทำให้หรอก", "งอนแล้ว ไม่ทำให้หรอก เว้นแต่จะง้อ", "I'm sulking! I won't do it unless you make it up to me."),
               ("ไม่ทำ! ยังโกรธ", "ไม่ทำ! ยังโกรธอยู่ ไปทำเองเลย", "No! I'm still angry. Do it yourself!"), ("ไม่ล่ะครับ", "ไม่ล่ะครับ ตอนนี้ไม่อยากทำอะไรให้ทั้งนั้น", "No thanks. I don't want to do anything right now."),
               ("ไม่อยากทำอ่ะ งอน", "ไม่อยากทำอ่ะ งอนอยู่", "I don't want to. I'm sulking."), ("เหอะ ตอนนี้ไม่ทำ", "เหอะ ตอนนี้ไม่ทำหรอก", "Hmph! Not right now."), ("ไม่ทำ ขอเวลา", "ไม่ทำ ขอเวลาอารมณ์ดีก่อน", "No. Give me time to cheer up.")],
    "grumble": [("เฮ้อ\\.\\.\\. ก็ได้", "เฮ้อ... ก็ได้ ทำก็ได้", "Sigh... fine, I'll do it."), ("งานอีกแล้วเหรอ", "งานอีกแล้วเหรอ เหนื่อยนะ", "More work? I'm tired!"), ("ทำให้ก็ได้ แต่ขอนอน", "ทำให้ก็ได้ แต่ขอนอนต่อทีหลังนะ", "Okay, but I get a nap after this."),
                ("เออๆ ทำก็ได้", "เออๆ ทำก็ได้ สั่งอยู่นั่นแหละ", "Alright, alright, I'm doing it."), ("ทำก็ได้\\.\\.\\. บ่น", "ทำก็ได้... บ่นก่อนนะ", "I'll do it... but I'll complain first."), ("ไม่เคยถามเลย", "ไม่เคยถามเลยว่าผมอยากทำไหม", "You never ask if I want to."),
                ("\\.\\.\\.ก็ได้", "อืม... ก็ได้", "Mm... okay."), ("อืม\\.\\.\\. ไปทำ", "อืม... ไปทำให้ก็ได้", "Mm... I'll go do it."), ("ก็ได้ๆ ทำก็ได้", "ก็ได้ๆ ทำก็ได้ แต่ยังงอนอยู่นะ", "Fine, I'll do it, but I'm still upset."),
                ("ทำให้ก็ได้\\.\\.\\. เพราะ", "ทำให้ก็ได้... เพราะขอดีๆ หรอกนะ", "I'll do it... only because you asked nicely."), ("เฮ้อ ไปก็ได้", "เฮ้อ ไปก็ได้", "Sigh... okay, I'm going.")],
    "madeup": [("\\.\\.\\.อืม หายงอน", "อืม... หายงอนแล้วก็ได้", "Mm... okay, I'm not upset anymore."), ("ฮื่อ ง้อแบบนี้", "ฮื่อ ง้อแบบนี้ใจอ่อนเลย หายงอนแล้ว!", "Aww, how could I stay mad? We're good!"), ("รู้งี้งอนบ่อย", "รู้งี้งอนบ่อยๆ ดีกว่า", "Maybe I should sulk more often!"),
               ("เหอะ\\.\\.\\. ก็ได้ ยกโทษ", "เหอะ... ก็ได้ ยกโทษให้ครั้งนี้", "Hmph... fine, I forgive you this time."), ("หายงอนแล้ว! ดีกันนะ", "หายงอนแล้ว! ดีกันนะ", "I'm not mad anymore! Friends?"), ("ก็ได้ๆ หายงอน", "ก็ได้ๆ หายงอนแล้ว", "Okay, okay, I'm over it."),
               ("เห็นแก่ที่ง้อ", "เห็นแก่ที่ง้อหรอกนะ หายแล้ว", "Only because you said sorry. All good now.")],
    "hurt": [("ทำไมพูดงั้น", "ทำไมพูดงั้นอ่ะ", "Why would you say that?"), ("งอนแล้วนะ!", "งอนแล้วนะ!", "Now I'm upset!"), ("ใจร้ายอ่ะ", "ใจร้ายอ่ะ", "That's so mean!"), ("จำไว้เลยนะ", "จำไว้เลยนะ", "I'll remember that!"), ("เออ ด่าไป", "เออ ด่าไป เดี๋ยวก็รู้", "Keep talking, you'll see!"),
             ("เจ็บใจนะเนี่ย", "เจ็บใจนะเนี่ย", "Ouch, that hurts."), ("งอนละ$", "งอนละ", "I'm sulking now."), ("พูดงี้ไม่ช่วย", "พูดงี้ไม่ช่วยแล้วนะ", "Talk like that and I won't help!")],
    "happy": [("ขะ\\.\\.\\.ขอบคุณ", "ขะ... ขอบคุณครับ", "Th... thank you."), ("เขินนะ", "เขินนะเนี่ย", "You're making me blush."), ("เหอะ รู้แล้วน่า", "เหอะ รู้แล้วน่า", "Hmph, I know, I know."), ("\\.\\.\\.ก็ไม่เลว", "อืม... ก็ไม่เลว", "Hm... not bad."),
              ("เย้! รักเหมือนกัน", "เย้! รักเหมือนกันนะ", "Yay! I love you too!"), ("อีกๆ ชมอีก", "อีกๆ ชมอีก!", "More, more! Say it again!"), ("เย้! ดีใจจัง", "เย้! ดีใจจัง", "Yay! I'm so happy!"), ("แหม พูดงี้ก็เขิน", "แหม พูดงี้ก็เขินดิ", "Aw, stop it, I'm blushing!"),
              ("ขอบคุณครับ!$", "ขอบคุณครับ!", "Thank you!")],
    "work": [("งานเยอะจังวะ", "งานเยอะจังวันนี้", "So much work today."), ("มือจะหัก", "มือจะหักแล้วเนี่ย", "My hands are about to fall off!"), ("ไม่มีใครเห็นค่า", "ไม่มีใครเห็นค่าเลย...", "Nobody appreciates me..."), ("อยากนอน", "อยากนอนจัง", "I want to sleep..."),
             ("เมื่อไหร่จะเสร็จ", "เมื่อไหร่จะเสร็จเนี่ย", "When will this be done?")],
    "lonely": [("เหงาอ่ะ", "เหงาอ่ะ คุยกับผมหน่อยสิ", "I'm lonely. Talk to me!"), ("ไม่สนใจผมเลย", "ไม่สนใจผมเลยนะ งอนแล้ว", "You're ignoring me! Now I'm sulking.")],
    "boo": [("แฮ่!!!", "แฮ่! ตกใจไหม?", "Boo! Did I scare you?"), ("เจอแล้วเหรอ", "เจอแล้วเหรอ? แฮ่!", "You found me? Boo!"), ("บู้!!!", "บู้! หน้าเหวอเลย!", "Boo! You should see your face!"), ("ข้างหลังนะ", "ข้างหลังนะ! ล้อเล่น!", "Behind you! Just kidding!")],
}.items():
    for i, (p, a, b) in enumerate(rows):
        L(f"{tag}{i}", p, a, b)
L("sorry_ok", "ไม่เป็นไร", "ไม่เป็นไรหรอก ไม่ได้โกรธอะไรเลย", "It's okay, I'm not mad at all.")
L("feel_great", "อารมณ์ดีสุดๆ", "ตอนนี้อารมณ์ดีสุดๆ เลยครับ!", "I'm in a great mood!")
L("feel_ok", "ก็ปกติดีครับ", "ก็ปกติดีครับ", "I'm doing fine.")
L("feel_meh", "เซ็งๆ นิดหน่อย", "เซ็งๆ นิดหน่อย", "I'm a little bored.")
L("feel_sulk", "งอนอยู่! ไม่รู้ตัวเหรอ", "งอนอยู่! ไม่รู้ตัวเหรอ?", "I'm upset! Didn't you notice?")
L("feel_mad", "โกรธอยู่", "โกรธอยู่ อย่าเพิ่งมายุ่ง", "I'm angry. Leave me alone.")
L("gift_fav", "ห๊ะ! ", "หา! ของโปรดผมเลย! รักที่สุด!", "Whoa! My favorite! I love you!")
L("gift", "ให้ผมเหรอ", "ให้ผมเหรอ? ขอบคุณครับ!", "For me? Thank you!")
L("pranks_on", "ได้เลย! ระวังหลัง", "ได้เลย! ระวังหลังไว้ให้ดีนะ", "Deal! Better watch your back!")
L("pranks_off", "โอเค ไม่แกล้งแล้ว", "โอเค ไม่แกล้งแล้วครับ", "Okay, no more pranks.")
L("sulk_set", "ตกลง ต่อไปผมจะ", "ตกลงครับ ผมจะจำไว้นะ", "Alright, I'll remember that.")
for t, a, b in [("ร่าเริง", "ร่าเริง", "cheerful"), ("ขี้เกียจ", "ขี้เกียจ", "lazy"), ("ขี้บ่น", "ขี้บ่น", "grumpy"), ("ขี้แกล้ง", "ขี้แกล้ง", "playful"), ("ขี้อาย", "ขี้อาย", "shy"), ("ขี้อ้อน", "ขี้อ้อน", "clingy")]:
    L("trait_" + b, "ได้ครับ ต่อไปผมจะเป็นคน" + t, f"ได้ครับ ต่อไปผมจะเป็นคน{a}", f"Okay, from now on I'll be {b}.")
L("trait_now", "ตอนนี้ผมเป็นคน", "นิสัยผมเปลี่ยนได้นะ อยากให้เป็นแบบไหนบอกได้เลย", "You can change my character. Just tell me what you'd like.")
L("snack_took", "\\(แอบหยิบ", "ไม่ได้ทำอะไรนะ...", "I didn't do anything...")
L("snack_ate", "กิน .* ที่หยิบมาไปแล้ว", "กินไปแล้ว อร่อยดี ขอบใจนะ", "I already ate it. Yum, thanks!")
L("snack_back", "เอ้า คืนให้", "เอ้า คืนให้ ล้อเล่นน่า", "Here, you can have it back. Just kidding!")
L("beg", "ขอ .* หน่อยได้ไหม|อยากได้ .* จัง", "ขอของโปรดหน่อยได้ไหม นะๆๆ", "Can I have my favorite thing? Pretty please?")
L("hide_bored", "ไม่มาหาผมเลย", "ไม่มาหาผมเลยอ่ะ แอบตั้งนาน เบื่อละ", "You never came looking for me. I hid for ages!")
L("cake_all", "\\(ปากเลอะครีม\\)", "เค้กอะไร? ไม่เห็นมีเลย...", "Cake? What cake?")
L("cake", "ขอชิมเค้ก", "ขอชิมเค้กนิดนึงนะ อร่อยมาก!", "I just had a little cake. So good!")

# ---------------------------------------------------------------- small talk
for i, (p, a, b) in enumerate([
    ("ทำไมครีปเปอร์", "ทำไมครีปเปอร์ไม่มีเพื่อน? เพราะมันชอบระเบิดอารมณ์ใส่ทุกคนไงครับ!", "Why does the creeper have no friends? Because it always blows up at everyone!"),
    ("ซอมบี้ไปสมัครงาน", "ซอมบี้ไปสมัครงาน เขาถามว่าเก่งอะไร มันตอบว่า ผมถนัดเดินตามคนอื่นครับ!", "A zombie went to a job interview. What's your skill? I'm great at following people!"),
    ("ผมไม่กลัวมอนสเตอร์", "ผมไม่กลัวมอนสเตอร์หรอกนะ แต่กลัวคุณลืมเอาอาหารมาให้ผมมากกว่า!", "I'm not scared of monsters. I'm scared you'll forget to feed me!"),
    ("เอนเดอร์แมนไม่ชอบ", "เอนเดอร์แมนไม่ชอบให้ใครมองตา เพราะมันขี้อายครับ!", "Endermen don't like it when you look at them. They're just shy!"),
    ("ทำไมโครงกระดูก", "ทำไมโครงกระดูกไม่ไปปาร์ตี้? เพราะมันไม่มีเนื้อคู่ไปด้วยครับ!", "Why didn't the skeleton go to the party? It had no body to go with!"),
    ("ชาวบ้านพูดแต่", "ชาวบ้านพูดแต่ฮึม ทั้งวัน ผมว่าเขาคงมีความลับเยอะ!", "Villagers say hmm all day. I think they have a lot of secrets!")]):
    L(f"joke{i}", p, a, b)
for i, (p, a, b) in enumerate([
    ("ยินดีครับ!", "ยินดีครับ!", "You're welcome!"), ("เพื่อคุณ ผมทำได้", "เพื่อคุณ ผมทำได้ทุกอย่าง!", "Anything for you!"), ("ขอบคุณที่ชม", "ขอบคุณที่ชมครับ!", "Thanks for the kind words!"), ("งานสบายมาก", "งานสบายมากครับ!", "Easy peasy!")]):
    L(f"welcome{i}", p, a, b)
L("love0", "ขอบคุณครับ ผมก็ชอบ", "ขอบคุณครับ ผมก็ชอบทำงานกับคุณมากเลย", "Thank you! I love working with you too.")
L("love1", "อิอิ เขินเลย", "เขินเลย! ไปทำงานต่อกันเถอะ", "Now I'm blushing! Let's get back to work.")
L("smart", "ขอบคุณครับ ผมพยายาม", "ขอบคุณครับ ผมพยายามอยู่!", "Thank you, I'm trying my best!")
L("dumb", "ขอโทษครับ ผมยังเรียนรู้", "ขอโทษครับ ผมยังเรียนรู้อยู่ ลองบอกผมอีกทีนะ", "Sorry, I'm still learning. Please tell me one more time.")
L("bye", "แล้วเจอกันนะครับ", "แล้วเจอกันนะครับ ผมจะรอตรงนี้!", "See you soon! I'll be right here.")
L("chat", "ผมอยู่นี่ครับ คุยได้เลย", "ผมอยู่นี่ครับ คุยได้เลย!", "I'm right here. Let's talk!")
L("fine", "ผมสบายดี", "ผมสบายดีครับ พร้อมลุยต่อ!", "I'm great, and ready for more!")
L("tired", "ผมเริ่มเหนื่อย", "ผมเริ่มเหนื่อยแล้ว ขออาหารหน่อยนะ", "I'm getting tired. Some food would be nice.")
L("time_night", "ตอนนี้ในเกมเวลา .*กลางคืน", "ตอนนี้กลางคืนแล้ว มอนสเตอร์ออกมา ระวังด้วยนะ", "It's night. Monsters are out, so be careful!")
L("time_dawn", "ตอนนี้ในเกมเวลา .*เช้ามืด", "ตอนนี้เช้ามืดครับ", "It's early morning.")
L("time_day", "ตอนนี้ในเกมเวลา .*กลางวัน", "ตอนนี้กลางวันครับ", "It's daytime.")
L("time_evening", "ตอนนี้ในเกมเวลา .*เย็นแล้ว", "ตอนนี้เย็นแล้วครับ ใกล้มืดแล้วนะ", "It's evening. It'll be dark soon.")
L("time_no", "ผมดูเวลาในเกม", "ตอนนี้ผมดูเวลาไม่ได้ครับ", "I can't tell the time right now.")
L("idea_night", "ตอนนี้กลางคืนแล้ว แนะนำ", "ตอนนี้กลางคืนแล้ว สร้างบ้านหลบภัยแล้วนอนรอเช้ากันดีไหม?", "It's night. How about a safe house and a good sleep?")
L("idea_hurt", "เลือดผมเหลือ", "เลือดผมเหลือน้อยแล้ว ให้อาหารผมก่อนนะ แล้วค่อยไปลุยกัน", "I'm low on health. Feed me first, then we'll go!")
L("idea0", "ลองสั่ง \"ตัดไม้", "ให้ผมไปตัดไม้กับขุดหินมาให้ดีไหม? จะได้เอาไว้สร้างบ้าน", "Want me to get some wood and stone? We could build a house!")
L("idea1", "ลองสร้างบ้านสักหลัง", "ลองสร้างบ้านสักหลังไหม? บ้านต้นไม้ก็น่ารักดีนะ", "How about building a house? A treehouse would be cute!")
L("idea2", "ไปขุดเพชรกัน", "ไปขุดเพชรกันเถอะ!", "Let's go find some diamonds!")
L("idea3", "ให้ผมไปหาอาหารมาเก็บ", "ให้ผมไปหาอาหารมาเก็บไว้ดีไหม?", "Should I go and find some food for later?")
# what it knows
L("kb_diamond", "เพชรอยู่ลึกมาก", "เพชรอยู่ลึกมาก ดีสุดที่ระดับลบห้าสิบเก้า ต้องใช้อีเต้อเหล็กขึ้นไปนะ", "Diamonds are very deep. The best level is minus fifty nine, and you need an iron pickaxe.")
L("kb_debris", "เศษโบราณอยู่", "เศษโบราณอยู่ในเนเธอร์ ดีสุดที่ระดับสิบห้า ต้องใช้อีเต้อเพชรนะ", "Ancient debris is in the Nether, best at level fifteen. You need a diamond pickaxe.")
L("kb_copper", "ทองแดงเจอเยอะ", "ทองแดงเจอเยอะที่ระดับสี่สิบแปด ใช้อีเต้อหินก็ขุดได้", "Copper is common around level forty eight. A stone pickaxe is enough.")
L("kb_iron", "เหล็กเจอมาก", "เหล็กเจอมากที่ระดับสิบหก กับบนภูเขาสูงๆ", "Iron is common at level sixteen, and high up in the mountains.")
L("kb_gold", "ทองเจอมาก", "ทองเจอมากที่ระดับลบสิบหก ต้องใช้อีเต้อเหล็กขึ้นไปนะ", "Gold is common at level minus sixteen. You need an iron pickaxe.")
L("kb_redstone", "เรดสโตนอยู่", "เรดสโตนอยู่ลึกๆ ใกล้กับเพชรเลย", "Redstone is deep down, close to the diamonds.")
L("kb_lapis", "ลาพิสเจอมาก", "ลาพิสเจอมากที่ระดับศูนย์ ใช้อีเต้อหินก็ได้", "Lapis is common around level zero. A stone pickaxe will do.")
L("kb_emerald", "มรกตเจอเฉพาะ", "มรกตเจอเฉพาะบนภูเขาสูงๆ เท่านั้นนะ", "Emeralds are only found in the mountains.")
L("kb_portal", "ประตูเนเธอร์: ", "ใช้ออบซิเดียนทำกรอบกว้างสี่ สูงห้า แล้วจุดไฟด้วยเหล็กไฟนะ", "Make an obsidian frame, four wide and five tall, then light it with flint and steel.")
L("kb_enchant", "โต๊ะร่ายมนตร์เลเวล", "ต้องมีชั้นหนังสือสิบห้าชั้น วางห่างจากโต๊ะหนึ่งช่องนะ", "You need fifteen bookshelves, one block away from the table.")
L("kb_bed", "เตียง = ", "เตียงใช้ขนแกะสีเดียวกันสามก้อน กับไม้กระดานสามแผ่นครับ", "A bed needs three wool of the same color and three planks.")
L("kb_farm", "ฟาร์มพืช: ", "ขุดดินเป็นแปลง ใส่น้ำไว้ใกล้ๆ แล้วหว่านเมล็ดได้เลย ผมช่วยเก็บเกี่ยวให้ได้นะ", "Till the soil, keep water close, and plant seeds. I can harvest them for you!")
L("kb_creeper", "ผมไม่เข้าไปสู้กับครีปเปอร์", "ผมไม่เข้าไปสู้กับครีปเปอร์เองหรอก เพราะมันระเบิด!", "I won't fight creepers on my own, they explode!")
L("kb_monster", "มอนสเตอร์เกิดในที่มืด", "มอนสเตอร์เกิดในที่มืด วางคบเพลิงให้สว่างทั่วๆ ก็ไม่เกิดแล้ว", "Monsters spawn in the dark. Light the place up with torches and they won't.")

_seen = set()
for _l in LINES:
    assert _l["id"] not in _seen, _l["id"]
    _seen.add(_l["id"])

if __name__ == "__main__":
    print(len(LINES), "lines,", sum(len(x["th"]) for x in LINES), "Thai letters,", sum(len(x["en"]) for x in LINES), "English letters")
