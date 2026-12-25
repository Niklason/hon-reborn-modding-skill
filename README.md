# HoN Reborn Modding skill for Claude

**English** · [ภาษาไทย](#ภาษาไทย)

A skill that teaches Claude how to build HoN Reborn `.honmod` mods. You describe the mod; Claude builds it, checks it, puts it in your mods folder, and reads the game's log after you test.

## Quick start (copy, paste, mod)
1. Get the **Claude desktop app** for Windows from [claude.ai/download](https://claude.ai/download) and sign in.
2. Start a new chat, **paste this** and send it:
```
Set me up for HoN Reborn modding with this skill: https://raw.githubusercontent.com/Niklason/hon-reborn-modding-skill/main/skill/hon-reborn-modding-skill/SKILL.md
Read it, offer it to me as a skill I can save, then follow it right here in this chat, starting with its first-use setup.
```
3. Click **save** on the skill card Claude shows you, answer its few setup questions, and allow the two folders it asks for.
4. Then just describe your mod: "build me a mod that …".

That's it. On first launch Claude shows a short "Before we start" with everything below, then asks its setup questions. **You don't need to look for updates:** Claude checks at the start of every new chat where you use the skill, by reading a small public file here (nothing about you is sent). When there's a newer version it tells you right away and offers it the same way: click save.

If Claude says it can't create files, turn on Settings → Capabilities → **Code execution and file creation** (called **Create and edit files** in newer apps) and send the prompt again.

## What can I do with this?
Plenty, if it runs in the game client. Here's how sure we are, from real mods built this way:

**Strong (built and tested many times)**
- **New UI:** windows, panels, buttons, hover cards, menu-bar icons, chat helpers, settings pages in Mod Options, rebindable keybinds.
- **In-game HUD helpers:** timers, labels, markers on health bars, range rings, on-screen messages.
- **Lobby and hero-select helpers:** extra info next to players and heroes, pick helpers.
- **Remembering things between games:** data saved on your PC and loaded again next time.
- **Fixing mods that broke after a patch,** or bringing an old HoN mod over to Reborn. Usually the fastest win.
- **Visual swaps using the game's own art:** effects, model files, textures and shaders, for example replacing one object with another the game already has.
- **Checking and shipping:** every build checked before you test, update links and GitHub releases done for you.

**Weaker (works, but expect more test rounds)**
- **Exact visual layout:** Claude can't see your screen, so pixel-perfect placement takes a few rounds of "move it left a bit". Screenshots help a lot.
- **Sounds:** playing them works, but a sound cut short on first play is a known unsolved problem.
- **Anything you can only test with enemies:** HoN Reborn has no bots, so those tests need real matches.

**Not tried yet**
- **Avatars / skins with new art:** only fixing someone else's mod so far. Re-using and recolouring the game's own textures should be doable. Brand-new 3D models or hand-drawn art need art tools Claude doesn't have, so you'd bring the art and Claude does the mod side.
- **Map changes.**

**Won't work (by design)**
- **Gameplay changes** (abilities, items, balance): those run on the server, so they only *seem* to work in practice games.
- **Anything that needs other players to install the mod too.**
- **Anything that uses information the game hides** (enemies in fog), memory reading or patching the game's .exe/DLLs. That's cheating, and the skill refuses it.

**Good first mods:** a small settings toggle for something that annoys you, a timer or label on the HUD, a hover tooltip with extra info, or updating an old mod that stopped working.

## Before you start
**Needed**
- The **Claude desktop app** on the PC with the game. Folder access only works there; in a browser chat the skill is just a guide.
- Settings → Capabilities → **Code execution and file creation** turned on (called **Create and edit files** in newer apps).
- HoN Reborn and its mod manager.
- Two folders you allow Claude to use: your game folder and your Documents\Juvio folder (read-only). Nothing else.

**Highly recommended**
- **Checker tools** (in this repo's `tools/` folder, plain Python, no .exe). These are scripts **your Claude runs, not you**: the skill explains them to Claude, and all it needs is the folder access from setup. **They need Python 3**: Claude usually has it on its side already; if not, it tells you how to install it ([tools/README.md](tools/README.md)). Claude also recommends two small Lua checkers to go with them, because HoN mods are written in Lua and one Lua mistake can break a whole mod. Say "get the checker tools" and Claude downloads them, proves they work with a selftest and runs them on every build. They simulate the mod manager's Apply with all your ticked mods and catch broken finds, missing files, misspelled names and model mistakes before you ever start the game, and they separate the game's own log noise from real new errors.
- **lua-lsp plugin** (made by Anthropic) from Claude's plugin directory: catches Lua typos, wrong arguments and broken code before you test.

**Optional**
- **GitHub** for your released mods: players get automatic updates through the mod manager. Can be set up any time. Guide: [GITHUB.md](GITHUB.md).

**Recommended model**
- Built and tested with **Claude Opus 5.5** at **High** effort. Lighter models or lower effort can work for small mods but make more mistakes in game files.

## What's inside
| File | What it is |
|---|---|
| `skill/hon-reborn-modding-skill/SKILL.md` | The whole skill in one plain-text file: rules, workflow, GitHub publishing and the modding notes. Read it before you use it. |
| `hon-reborn-modding-skill.zip` | The same skill zipped, for manual upload. |
| `version.txt` | The newest version numbers. Claude reads it to see if there's an update. |
| `GITHUB.md` | Step-by-step guide to automatic GitHub publishing. |
| `tools/` | Optional checker tools (highly recommended). Claude fetches them for you. Details: [tools/README.md](tools/README.md). |
| `plugins/hon-reborn-modding/` | The same skill and checker tools packed as a Claude plugin (copies, made by `.github/build_plugin.py`). `.claude-plugin/marketplace.json` lists it. |

## Install as a plugin instead (optional)
Same skill, with the checker tools included. Pick this **or** the quick start, not both, or Claude gets two copies.
1. In Claude, open **Plugins** (older apps: Customize → Plugins) → **Add** → **Add marketplace**.
2. Enter `Niklason/hon-reborn-modding-skill`
3. Install **HoN Reborn Modding** from it. Already saved the skill before? Remove that one.
4. Start a new chat in the desktop app and say "build me a HoN mod that …".

**Updates:** Claude tells you when there's a new version. Then open the marketplace's **⋮** menu and click **Check for updates**. You can also turn on **Sync automatically** there, but don't count on it: people report that it doesn't always update by itself.

In the Claude Code terminal: `/plugin install hon-reborn-modding --marketplace Niklason/hon-reborn-modding-skill`

## Manual install (if you prefer)
Customize → Skills → **+** → Create skill → **Upload a skill**, and pick `hon-reborn-modding-skill.zip`. If your app has **Plugins** in the sidebar instead: Plugins → Add → Upload plugin, same zip. Then start a new chat in the desktop app and say "build me a HoN mod that …".

## What happens on first use
Claude shows a short **Before we start** (what's needed, the recommended extras, the recommended model, how testing works, the safety rules). Then it asks for your author name, your game folder and your Documents\Juvio folder, asks permission for **only those two folders** (Documents read-only), offers to set up the checker tools, recommends lua-lsp, and asks whether to set up GitHub (you can skip it and do it later). It saves the answers in a `hon-modding` folder inside your game folder and won't ask again.

**Live troubleshooting:** during or after a game, just say "check the log". The game writes its log while it runs, so Claude reads it right away, no restart needed.

## Where your game files usually are
| What | Default location |
|---|---|
| Game folder | `C:\Users\<name>\AppData\Local\Juvio` (AppData is a hidden folder: paste the path into Explorer's address bar) |
| Documents\Juvio (logs, saved mod data) | `C:\Users\<name>\Documents\Juvio` |
| Mods (HoNR_ModMan) | `<game folder>\extensions\mods` |

If you installed the game somewhere else, just tell Claude where. The `extensions` folder is made by the HoNR_ModMan mod manager. If you use another mod manager or launcher, tell Claude which one, so it can find where that one keeps your mods.

## Why Claude needs those two folders
- **Game folder (read + write):** to read the game files so edits match the live game exactly, put finished mods in `extensions\mods` (old builds go to `old versions`, nothing is deleted), and see what the mod manager actually applied.
- **Documents\Juvio (read-only):** to read `console.log` after each test, so you don't need screenshots or to describe errors.

Nothing else on your PC is touched.

## Testing a mod (every time)
1. Close the game client.
2. Open the mod manager.
3. Tick the new file. New file names start **unticked**.
4. Click the mod manager's **Apply**.
5. Start the client and test, then tell Claude. It reads the log itself.

## Publishing your mods on GitHub (recommended)
A free GitHub repo gives your players **automatic updates** through the mod manager, and it's a backup of your releases.
- You need a free GitHub account and one public repo for your mods. You create and sign in to these yourself.
- When a mod is ready, say "put <mod> on GitHub". If Claude has GitHub access in your app, it uploads for you. Otherwise it prepares the folder and tells you exactly what to drag into github.com.
- Claude sets the mod's update links for you, keeps the file names the same on every update (changing them breaks auto-update), and always shows which files go up before anything is uploaded.
- Skipped it at first? Just ask later. Claude also mentions it once when a mod looks ready.

**Full step-by-step guide (what to connect in Claude and on GitHub): [GITHUB.md](GITHUB.md).**

## Rules the skill follows
- **No cheats:** no memory reading, no patching the game's .exe or DLLs, nothing that uses information the game hides from players (like enemies in fog).
- **Other people's mods are never changed without you asking,** and the original author keeps the credit.
- **Files are never deleted.** Old builds are moved to `extensions\mods\old versions`.

## Credits and license
Skill and checker tools by **Niklason**. MIT license: use, change and share freely, keep the credit. Your own mods are yours: Claude puts **your** name as author.

---

## ภาษาไทย

สกิลที่สอน Claude ให้สร้างม็อด `.honmod` สำหรับ HoN Reborn คุณแค่บอกว่าอยากได้ม็อดแบบไหน Claude จะสร้าง ตรวจ ใส่ลงโฟลเดอร์ม็อด และอ่าน log ของเกมหลังคุณทดสอบให้เอง

### เริ่มเร็ว (คัดลอก วาง แล้วทำม็อดได้เลย)
1. ดาวน์โหลด **แอป Claude เดสก์ท็อป** สำหรับ Windows จาก [claude.ai/download](https://claude.ai/download) แล้วล็อกอิน
2. เริ่มแชทใหม่ **วางข้อความนี้** แล้วกดส่ง (วางเป็นภาษาอังกฤษได้เลย Claude จะคุยภาษาไทยกับคุณได้):
```
Set me up for HoN Reborn modding with this skill: https://raw.githubusercontent.com/Niklason/hon-reborn-modding-skill/main/skill/hon-reborn-modding-skill/SKILL.md
Read it, offer it to me as a skill I can save, then follow it right here in this chat, starting with its first-use setup.
```
3. กด **save** บนการ์ดสกิลที่ Claude แสดง ตอบคำถามตั้งค่าสั้น ๆ และอนุญาตสองโฟลเดอร์ที่มันขอ
4. จากนั้นบอกได้เลยว่าอยากได้ม็อดอะไร: "สร้างม็อดที่ … ให้หน่อย"

แค่นั้นเอง ครั้งแรกที่เปิด Claude จะแสดงหัวข้อสั้น ๆ "Before we start" ที่มีทุกอย่างด้านล่าง แล้วถามคำถามตั้งค่า **ไม่ต้องคอยเช็กอัปเดตเอง:** Claude จะตรวจให้ทุกครั้งที่เริ่มแชทใหม่และใช้สกิลนี้ โดยอ่านไฟล์สาธารณะเล็ก ๆ ที่นี่ (ไม่มีการส่งข้อมูลของคุณ) ถ้ามีเวอร์ชันใหม่ Claude จะบอกทันทีและเสนอให้แบบเดียวกัน แค่กดบันทึก (save)

ถ้า Claude บอกว่าสร้างไฟล์ไม่ได้ ให้เปิด Settings → Capabilities → **Code execution and file creation** (แอปใหม่ ๆ เรียกว่า **Create and edit files**) แล้วส่งข้อความเดิมอีกครั้ง

### ทำอะไรได้บ้าง?
ทำได้เยอะ ถ้าสิ่งนั้นทำงานบนตัวเกมฝั่งผู้เล่น นี่คือความมั่นใจของเรา จากม็อดจริงที่สร้างด้วยวิธีนี้:

**ทำได้ดี (สร้างและทดสอบมาแล้วหลายครั้ง)**
- **UI ใหม่:** หน้าต่าง แผง ปุ่ม การ์ดตอนเอาเมาส์ชี้ ไอคอนบนแถบเมนู ตัวช่วยแชท หน้าตั้งค่าใน Mod Options ปุ่มลัดที่เปลี่ยนได้
- **ตัวช่วยบนหน้าจอระหว่างเกม:** ตัวจับเวลา ป้ายข้อความ เครื่องหมายบนแถบเลือด วงระยะ ข้อความบนจอ
- **ตัวช่วยในล็อบบี้และหน้าเลือกฮีโร่:** ข้อมูลเพิ่มข้างผู้เล่นและฮีโร่ ตัวช่วยเลือกฮีโร่
- **จำข้อมูลข้ามเกม:** บันทึกข้อมูลไว้ในเครื่องแล้วโหลดใหม่ครั้งต่อไป
- **ซ่อมม็อดที่พังหลังแพตช์** หรือย้ายม็อด HoN เก่ามาใช้กับ Reborn ปกติเป็นงานที่เห็นผลเร็วที่สุด
- **เปลี่ยนภาพโดยใช้ไฟล์ภาพของเกมเอง:** เอฟเฟกต์ ไฟล์โมเดล เท็กซ์เจอร์ และเชดเดอร์ เช่น เปลี่ยนวัตถุหนึ่งเป็นอีกอันที่เกมมีอยู่แล้ว
- **ตรวจและปล่อยม็อด:** ตรวจทุกเวอร์ชันก่อนคุณทดสอบ ตั้งลิงก์อัปเดตและปล่อยขึ้น GitHub ให้

**ทำได้แต่ยากกว่า (ต้องทดสอบหลายรอบกว่า)**
- **จัดตำแหน่งให้เป๊ะ:** Claude มองไม่เห็นหน้าจอคุณ การจัดให้ตรงพิกเซลจึงต้องปรับหลายรอบ ภาพหน้าจอช่วยได้มาก
- **เสียง:** เล่นเสียงได้ แต่เสียงถูกตัดตอนเล่นครั้งแรกยังเป็นปัญหาที่แก้ไม่ได้
- **อะไรที่ต้องทดสอบกับศัตรู:** HoN Reborn ไม่มีบอท จึงต้องทดสอบในเกมจริง

**ยังไม่เคยลอง**
- **อวตาร / สกินที่มีภาพใหม่:** เคยแค่ซ่อมม็อดของคนอื่น การใช้หรือเปลี่ยนสีเท็กซ์เจอร์ของเกมเองน่าจะทำได้ แต่โมเดล 3D ใหม่หรือภาพวาดใหม่ต้องใช้โปรแกรมวาดที่ Claude ไม่มี คุณเตรียมภาพมา แล้ว Claude ทำส่วนม็อดให้
- **แก้แผนที่**

**ทำไม่ได้ (โดยการออกแบบ)**
- **เปลี่ยนเกมเพลย์** (สกิล ไอเทม สมดุลเกม): ส่วนนี้ทำงานบนเซิร์ฟเวอร์ จึง *ดูเหมือน* ใช้ได้แค่ในเกมฝึกซ้อม
- **อะไรที่ผู้เล่นคนอื่นต้องติดตั้งม็อดด้วย**
- **อะไรที่ใช้ข้อมูลที่เกมซ่อนไว้** (ศัตรูในหมอก) การอ่านหน่วยความจำ หรือการแพตช์ .exe/DLL ของเกม นั่นคือการโกง และสกิลจะปฏิเสธ

**ม็อดแรกที่ดี:** ปุ่มเปิด/ปิดเล็ก ๆ สำหรับสิ่งที่กวนใจคุณ ตัวจับเวลาหรือป้ายบนหน้าจอ คำอธิบายตอนเอาเมาส์ชี้ที่มีข้อมูลเพิ่ม หรืออัปเดตม็อดเก่าที่ใช้ไม่ได้แล้ว

### ก่อนเริ่ม
**ต้องมี**
- **แอป Claude เดสก์ท็อป** บนเครื่องที่มีเกม การเข้าถึงโฟลเดอร์ใช้ได้เฉพาะในแอปนี้ ถ้าแชทผ่านเบราว์เซอร์ สกิลจะเป็นแค่คู่มือ
- เปิด Settings → Capabilities → **Code execution and file creation** (แอปใหม่ ๆ เรียกว่า **Create and edit files**)
- HoN Reborn และ mod manager ของเกม
- สองโฟลเดอร์ที่อนุญาตให้ Claude ใช้: โฟลเดอร์เกม และโฟลเดอร์ Documents\Juvio (อ่านอย่างเดียว) ไม่มีอย่างอื่น

**แนะนำอย่างยิ่ง**
- **เครื่องมือตรวจม็อด** (ในโฟลเดอร์ `tools/` ของ repo นี้ เป็น Python ล้วน ไม่มี .exe) เป็นสคริปต์ที่ **Claude ของคุณรันเอง ไม่ใช่คุณ**: สกิลอธิบายให้ Claude รู้ และต้องการแค่สิทธิ์เข้าถึงโฟลเดอร์ที่ให้ไว้ตอนตั้งค่า **ต้องใช้ Python 3**: ปกติ Claude มีอยู่แล้วฝั่งของมัน ถ้าไม่มี มันจะบอกวิธีติดตั้ง ([tools/README.md](tools/README.md)) Claude จะแนะนำตัวตรวจ Lua เล็ก ๆ อีกสองตัวด้วย เพราะม็อด HoN เขียนด้วย Lua และข้อผิดพลาดใน Lua จุดเดียวทำให้ทั้งม็อดพังได้ พิมพ์ว่า "get the checker tools" แล้ว Claude จะดาวน์โหลดให้ พิสูจน์ว่าใช้งานได้ด้วยการทดสอบตัวเอง และใช้ตรวจทุกครั้งที่สร้างม็อด มันจำลองการกด Apply ของ mod manager กับม็อดทั้งหมดที่คุณติ๊กไว้ จับ find ที่พัง ไฟล์ที่หายไป ชื่อที่สะกดผิด และข้อผิดพลาดในโมเดล ก่อนคุณเปิดเกม และแยก error ปกติของเกมออกจาก error ใหม่จริง ๆ
- **ปลั๊กอิน lua-lsp** (สร้างโดย Anthropic) จากหน้ารวมปลั๊กอินของ Claude: จับคำพิมพ์ผิด ค่าที่ส่งผิด และโค้ดที่พังใน Lua ก่อนคุณทดสอบ

**ไม่บังคับ**
- **GitHub** สำหรับม็อดที่ปล่อยแล้ว: ผู้เล่นได้อัปเดตอัตโนมัติผ่าน mod manager ตั้งค่าเมื่อไหร่ก็ได้ คู่มือ: [GITHUB.md](GITHUB.md#ภาษาไทย)

**โมเดลที่แนะนำ**
- สร้างและทดสอบกับ **Claude Opus 5.5** ระดับความพยายาม (effort) **High** โมเดลที่เล็กกว่าหรือ effort ที่ต่ำกว่าใช้กับม็อดเล็ก ๆ ได้ แต่จะผิดพลาดกับไฟล์เกมมากกว่า

### มีอะไรบ้าง
| ไฟล์ | คืออะไร |
|---|---|
| `skill/hon-reborn-modding-skill/SKILL.md` | สกิลทั้งหมดในไฟล์ข้อความไฟล์เดียว: กฎ ขั้นตอน การปล่อยขึ้น GitHub และโน้ตการทำม็อด อ่านก่อนใช้ได้ |
| `hon-reborn-modding-skill.zip` | สกิลเดียวกันแบบ zip สำหรับอัปโหลดเอง |
| `version.txt` | หมายเลขเวอร์ชันล่าสุด Claude อ่านไฟล์นี้เพื่อดูว่ามีอัปเดตหรือไม่ |
| `GITHUB.md` | คู่มือปล่อยม็อดขึ้น GitHub แบบอัตโนมัติทีละขั้นตอน |
| `tools/` | เครื่องมือตรวจม็อด (ไม่บังคับ แต่แนะนำอย่างยิ่ง) Claude ดาวน์โหลดให้ได้ รายละเอียด: [tools/README.md](tools/README.md) |

### ติดตั้งเอง (ถ้าต้องการ)
Customize → Skills → **+** → Create skill → **Upload a skill** แล้วเลือก `hon-reborn-modding-skill.zip` ถ้าแอปของคุณมีเมนู **Plugins** ที่แถบข้างแทน: Plugins → Add → Upload plugin ใช้ zip เดียวกัน จากนั้นเริ่มแชทใหม่ในแอปเดสก์ท็อปแล้วพิมพ์ "สร้างม็อด HoN ที่ … ให้หน่อย"

### ครั้งแรกที่ใช้
Claude จะแสดงหัวข้อสั้น ๆ **Before we start** (สิ่งที่ต้องมี ส่วนเสริมที่แนะนำ โมเดลที่แนะนำ วิธีทดสอบ และกฎความปลอดภัย) จากนั้นจะถามชื่อผู้สร้างม็อดของคุณ โฟลเดอร์เกม และโฟลเดอร์ Documents\Juvio ขอสิทธิ์เข้าถึง **เฉพาะสองโฟลเดอร์นี้เท่านั้น** (Documents แบบอ่านอย่างเดียว) เสนอติดตั้งเครื่องมือตรวจม็อด แนะนำ lua-lsp และถามว่าอยากตั้งค่า GitHub ไหม (ข้ามไปทำทีหลังได้) แล้วบันทึกไว้ในโฟลเดอร์ `hon-modding` ในโฟลเดอร์เกม และจะไม่ถามซ้ำ

**แก้ปัญหาแบบสด:** ระหว่างหรือหลังเล่นเกม แค่พิมพ์ว่า "check the log" เกมเขียน log ไปเรื่อย ๆ ขณะเล่น Claude จึงอ่านได้ทันที ไม่ต้องรีสตาร์ท

### ไฟล์เกมปกติอยู่ที่ไหน
| อะไร | ตำแหน่งเริ่มต้น |
|---|---|
| โฟลเดอร์เกม | `C:\Users\<name>\AppData\Local\Juvio` (AppData เป็นโฟลเดอร์ซ่อน: วางที่อยู่นี้ในช่องที่อยู่ของ Explorer) |
| Documents\Juvio (log และข้อมูลที่ม็อดบันทึก) | `C:\Users\<name>\Documents\Juvio` |
| ม็อด (HoNR_ModMan) | `<โฟลเดอร์เกม>\extensions\mods` |

ถ้าติดตั้งเกมไว้ที่อื่น แค่บอก Claude ว่าอยู่ที่ไหน โฟลเดอร์ `extensions` สร้างโดย mod manager ชื่อ HoNR_ModMan ถ้าคุณใช้ mod manager หรือ launcher ตัวอื่น บอก Claude ว่าตัวไหน มันจะได้หาว่าตัวนั้นเก็บม็อดไว้ที่ไหน

### ทำไม Claude ต้องใช้สองโฟลเดอร์นี้
- **โฟลเดอร์เกม (อ่าน + เขียน):** เพื่ออ่านไฟล์เกมให้การแก้ไขตรงกับเกมจริง ใส่ม็อดที่เสร็จแล้วลง `extensions\mods` (เวอร์ชันเก่าย้ายไป `old versions` ไม่มีการลบไฟล์) และดูว่า mod manager ใช้อะไรไปจริง ๆ
- **Documents\Juvio (อ่านอย่างเดียว):** เพื่ออ่าน `console.log` หลังทดสอบแต่ละครั้ง คุณไม่ต้องแคปหน้าจอหรืออธิบาย error เอง

ไฟล์อื่นในเครื่องของคุณจะไม่ถูกแตะต้อง

### ทดสอบม็อด (ทุกครั้ง)
1. ปิดตัวเกม
2. เปิด mod manager
3. ติ๊กไฟล์ใหม่ ไฟล์ชื่อใหม่จะเริ่มแบบ **ไม่ได้ติ๊ก**
4. กดปุ่ม **Apply** ของ mod manager
5. เปิดเกมทดสอบ แล้วบอก Claude มันจะอ่าน log เอง

### ปล่อยม็อดบน GitHub (แนะนำ)
repo บน GitHub ฟรี ทำให้ผู้เล่นได้ **อัปเดตอัตโนมัติ** ผ่าน mod manager และเป็นที่สำรองม็อดที่ปล่อยแล้ว
- ต้องมีบัญชี GitHub ฟรี และ repo สาธารณะหนึ่งอันสำหรับม็อดของคุณ คุณสร้างและล็อกอินเอง
- เมื่อม็อดพร้อม พิมพ์ว่า "เอา <ม็อด> ขึ้น GitHub" ถ้า Claude ในแอปของคุณเข้าถึง GitHub ได้ มันจะอัปโหลดให้ ถ้าไม่ได้ มันจะเตรียมโฟลเดอร์และบอกว่าต้องลากอะไรเข้า github.com
- Claude ตั้งลิงก์อัปเดตในม็อดให้ ใช้ชื่อไฟล์เดิมทุกครั้งที่อัปเดต (ถ้าเปลี่ยน การอัปเดตอัตโนมัติจะพัง) และแสดงรายการไฟล์ที่จะอัปโหลดก่อนทุกครั้ง
- ข้ามไปตอนแรก? ขอทีหลังได้เลย Claude จะเตือนหนึ่งครั้งเมื่อม็อดดูพร้อมแล้ว

**คู่มือทีละขั้นตอนแบบเต็ม (ต้องเชื่อมอะไรใน Claude และบน GitHub): [GITHUB.md](GITHUB.md#ภาษาไทย)**

### กฎที่สกิลนี้ทำตาม
- **ห้ามโกง:** ไม่อ่านหน่วยความจำ ไม่แพตช์ .exe หรือ DLL ของเกม ไม่ใช้ข้อมูลที่เกมซ่อนจากผู้เล่น (เช่นศัตรูในหมอก)
- **ไม่แก้ม็อดของคนอื่นถ้าคุณไม่ได้สั่ง** และให้เครดิตผู้สร้างเดิมเสมอ
- **ไม่ลบไฟล์** เวอร์ชันเก่าย้ายไป `extensions\mods\old versions`

### ติดตั้งเป็นปลั๊กอินแทน (ไม่บังคับ)
สกิลเดียวกัน แต่มีเครื่องมือตรวจม็อดมาให้ด้วย เลือกวิธีนี้ **หรือ** วิธี "เริ่มเร็ว" อย่างใดอย่างหนึ่ง ไม่อย่างนั้น Claude จะมีสกิลซ้ำกันสองอัน
1. ใน Claude เปิด **Plugins** (แอปเก่า: Customize → Plugins) → **Add** → **Add marketplace**
2. ใส่ `Niklason/hon-reborn-modding-skill`
3. ติดตั้ง **HoN Reborn Modding** ถ้าเคยบันทึกสกิลนี้ไว้แล้ว ให้ลบอันเก่าออก
4. เริ่มแชทใหม่ในแอปเดสก์ท็อป แล้วบอกว่าอยากได้ม็อดอะไร

**อัปเดต:** Claude จะบอกเมื่อมีเวอร์ชันใหม่ จากนั้นเปิดเมนู **⋮** ของ marketplace แล้วกด **Check for updates** จะเปิด **Sync automatically** ไว้ด้วยก็ได้ แต่มีคนรายงานว่ามันไม่ได้อัปเดตเองทุกครั้ง

### เครดิตและไลเซนส์
สกิลและเครื่องมือตรวจม็อดโดย **Niklason** ไลเซนส์ MIT: ใช้ แก้ และแชร์ได้อิสระ แต่ให้คงเครดิตไว้ ม็อดของคุณเป็นของคุณ: Claude จะใส่ **ชื่อคุณ** เป็นผู้สร้าง
