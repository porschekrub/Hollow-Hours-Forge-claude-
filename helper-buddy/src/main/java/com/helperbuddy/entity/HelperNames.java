package com.helperbuddy.entity;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Locale;
import java.util.Random;

/** Names a new helper gets at random: cute or cool, never silly. A Thai owner's helper gets a Thai name. */
public final class HelperNames {
    private HelperNames() {}

    public static final String[] TH = {
            // cute: sweets, fruit and soft things
            "โมจิ", "ข้าวปั้น", "ขนมปัง", "พุดดิ้ง", "คุกกี้", "ทองหยอด", "ฝอยทอง", "ข้าวตัง", "ถั่วแดง", "น้ำผึ้ง",
            "มะพร้าว", "ลำไย", "ชมพู่", "ส้มโอ", "มะปราง", "ทับทิม", "ข้าวหอม", "ข้าวโพด", "ขนุน", "ส้มจี๊ด",
            "มะลิ", "ใบเตย", "ปุยฝ้าย", "ปุยเมฆ", "ฟ้าใส", "ดาวเหนือ", "ไข่มุก", "อำพัน", "หยก", "มรกต",
            "คาราเมล", "ชิฟฟอน", "ซันนี่", "ลัคกี้", "บัดดี้", "เปปเปอร์", "มัฟฟิน", "วาฟเฟิล", "โกโก้", "เต้าหู้",
            // cool
            "ภูผา", "สายฟ้า", "พายุ", "อัคนี", "เมฆา", "นิล", "เพชร", "สิงห์", "ไกรสร", "เหมันต์",
            "โนวา", "เบลซ", "เร็กซ์", "แม็กซ์", "ลีโอ", "โอไรออน", "แอตลาส", "ไคโร", "เซน", "ริว",
            "ไค", "ฟินน์", "ร็อคกี้", "เอโค่", "โบลต์", "ฟลินท์", "แอช", "แจสเปอร์", "โคบอลต์", "คอเมท"};

    public static final String[] EN = {
            // cute
            "Mochi", "Pudding", "Biscuit", "Maple", "Pebble", "Sprout", "Clover", "Nugget", "Muffin", "Cookie",
            "Waffle", "Pip", "Pixel", "Button", "Sunny", "Lucky", "Ziggy", "Tofu", "Peanut", "Coco",
            "Honey", "Juniper", "Willow", "Olive", "Pepper", "Caramel", "Chiffon", "Bean", "Hazel", "Poppy",
            "Mango", "Kiwi", "Plum", "Cloud", "Twinkle", "Pearl", "Amber", "Jade", "Ruby", "Topaz",
            // cool
            "Nova", "Blaze", "Rex", "Max", "Leo", "Orion", "Atlas", "Zephyr", "Echo", "Bolt",
            "Flint", "Ember", "Onyx", "Jasper", "Cobalt", "Ranger", "Scout", "Ace", "Dash", "Comet",
            "Astro", "Storm", "Ryu", "Kai", "Zen", "Finn", "Rocky", "Sparky", "Gizmo", "Cairo"};

    /** A name for a new helper: one the owner's other helpers don't have, and not one of the last few picked. */
    public static String pick(Random r, boolean thai, Collection<String> taken, List<String> recent) {
        String[] pool = thai ? TH : EN;
        List<String> free = new ArrayList<>();
        for (String n : pool)
            if (!has(taken, n) && !has(recent, n)) free.add(n);
        if (free.isEmpty())
            for (String n : pool) if (!has(taken, n)) free.add(n);
        String n = free.isEmpty() ? pool[r.nextInt(pool.length)] : free.get(r.nextInt(free.size()));
        if (recent != null) {
            recent.add(n);
            while (recent.size() > 12) recent.remove(0);
        }
        return n;
    }

    private static boolean has(Collection<String> c, String n) {
        if (c == null) return false;
        for (String x : c) if (x != null && x.toLowerCase(Locale.ROOT).equals(n.toLowerCase(Locale.ROOT))) return true;
        return false;
    }
}
