// Names a new helper gets at random: cute or cool, never silly.
const NAMES = ["โมจิ", "ข้าวปั้น", "ขนมปัง", "พุดดิ้ง", "คุกกี้", "ทองหยอด", "ฝอยทอง", "ข้าวตัง", "ถั่วแดง", "น้ำผึ้ง", "มะพร้าว", "ลำไย", "ชมพู่", "ส้มโอ", "มะปราง", "ทับทิม", "ข้าวหอม", "ข้าวโพด", "ขนุน", "ส้มจี๊ด", "มะลิ", "ใบเตย", "ปุยฝ้าย", "ปุยเมฆ", "ฟ้าใส", "ดาวเหนือ", "ไข่มุก", "อำพัน", "หยก", "มรกต", "คาราเมล", "ชิฟฟอน", "ซันนี่", "ลัคกี้", "บัดดี้", "เปปเปอร์", "มัฟฟิน", "วาฟเฟิล", "โกโก้", "เต้าหู้", "ภูผา", "สายฟ้า", "พายุ", "อัคนี", "เมฆา", "นิล", "เพชร", "สิงห์", "ไกรสร", "เหมันต์", "โนวา", "เบลซ", "เร็กซ์", "แม็กซ์", "ลีโอ", "โอไรออน", "แอตลาส", "ไคโร", "เซน", "ริว", "ไค", "ฟินน์", "ร็อคกี้", "เอโค่", "โบลต์", "ฟลินท์", "แอช", "แจสเปอร์", "โคบอลต์", "คอเมท"];
const recent = [];
/** A name the owner's other helpers don't have, and not one of the last few picked. */
export function pickName(taken) {
    let free = NAMES.filter((n) => !taken.includes(n) && !recent.includes(n));
    if (!free.length)
        free = NAMES;
    const n = free[Math.floor(Math.random() * free.length)];
    recent.push(n);
    if (recent.length > 12)
        recent.shift();
    return n;
}
