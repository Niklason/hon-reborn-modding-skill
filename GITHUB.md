# Automatic GitHub publishing

**English** · [ภาษาไทย](#ภาษาไทย)

With this set up, you say "put <mod> on GitHub" and Claude uploads the mod, sets its update links and checks the upload. Players who installed your mod then get the new version through the mod manager's auto-update.

**Usually no plugin is needed.** You need three things: the Claude desktop app with your game folder connected (the skill's normal setup), Claude's built-in **GitHub Integration**, and the **Claude GitHub App** installed on your mods repo. All free.

## Part 1: GitHub account and repo (once)
1. Make a free account at github.com. You type your own password; Claude never does.
2. Make the repo: **+** (top right) → **New repository**.
   - Name: for example `yourname-hon-mods`.
   - **Public** (auto-update only works for public repos).
   - Tick **Add a README file** (the repo needs one file before Claude can add more).
   - **Create repository**.

## Part 2: Connect GitHub to Claude (once)
1. In Claude: **Customize → Connectors → GitHub Integration**.
2. **Connect**, and sign in with your GitHub account. "GitHub account connected" should get a check mark.
3. In the same panel: **Install on GitHub** next to **Claude GitHub App**.
   - Choose your own account.
   - Choose **Only select repositories** and pick your mods repo. Claude then can't touch your other repos.
   - **Install** / **Save**.
4. Back in the panel: **Check repository status**, pick your mods repo, and check that all three checks are done.

Connecting your account alone only lets Claude **read**. The Claude GitHub App with your repo selected is what lets Claude **upload**.

## Part 3: Tell the skill (once)
Start a chat in the desktop app and say:
```
Set up GitHub for my mods: my account is <account>, the repo is <repo>.
```
Claude checks that it can reach the repo with upload rights and saves it. If it can't, it says why. Usually the app isn't installed on that repo yet: redo Part 2, step 3.

## Using it
- **"Put <mod> on GitHub"**: Claude shows exactly which files go up and waits for your OK. It then uploads `<Mod>/<Mod>.honmod` and `<Mod>/version.txt`, sets the update links in the mod, and checks that GitHub serves the new version.
- **New version of a released mod**: same sentence. The file name on GitHub stays the same every time; only the version inside changes. That's what keeps auto-update working.
- **Test builds are never uploaded** and have empty update links, so the mod manager doesn't swap your test build for the released one.
- **Private mods**: tell Claude once ("<mod> stays private") and it's never uploaded.

## If Claude can't upload
1. **Check Part 2 again**, especially step 3 (the Claude GitHub App with your repo selected). That's the usual cause.
2. **Backup: the official GitHub plugin.** In Claude's plugin directory, add the plugin called **github** (made by GitHub, "Official GitHub MCP server"), and sign in to GitHub when it asks. Then start a new chat and ask Claude to upload again. (We use the route in Part 2 ourselves, so this backup is less tested.)
3. **Last resort: upload by hand.** Some apps or plans don't give Claude upload rights at all. Then Claude prepares the folder in `<game>\hon-modding\github\<repo>\` and you upload it by hand: on github.com open the repo → **Add file → Upload files** → drag the mod's folder in → **Commit changes**. Same result, one extra step.

## Troubleshooting
| Problem | Fix |
|---|---|
| No **GitHub Integration** under Customize → Connectors | On Team/Enterprise plans an admin has to turn GitHub on for the organization. |
| Claude can read the repo but can't upload | The Claude GitHub App isn't installed on that repo: Part 2, step 3. Still no luck: the official GitHub plugin (see "If Claude can't upload"). |
| "Not found" on the repo | Wrong account connected, or the repo isn't selected in the app. Check on GitHub: **Settings → Applications → Installed GitHub Apps → Claude → Configure**. |
| Everything looks right but still no access | Disconnect and reconnect GitHub Integration in Claude. It can take a second try. |
| Players don't get the update | Check the mod's `version.txt` on GitHub shows the new number, and that the `.honmod` file name didn't change. |

---

## ภาษาไทย

# ปล่อยม็อดขึ้น GitHub แบบอัตโนมัติ

เมื่อตั้งค่าแล้ว แค่พิมพ์ "เอา <ม็อด> ขึ้น GitHub" Claude จะอัปโหลดม็อด ตั้งลิงก์อัปเดต และตรวจว่าอัปโหลดสำเร็จ ผู้เล่นที่ติดตั้งม็อดของคุณจะได้เวอร์ชันใหม่ผ่านการอัปเดตอัตโนมัติของ mod manager

**ปกติไม่ต้องใช้ปลั๊กอิน** ต้องมีแค่ 3 อย่าง: แอป Claude เดสก์ท็อปที่เชื่อมโฟลเดอร์เกมแล้ว (การตั้งค่าปกติของสกิล), **GitHub Integration** ที่มีอยู่ใน Claude และ **Claude GitHub App** ที่ติดตั้งบน repo ม็อดของคุณ ฟรีทั้งหมด

## ส่วนที่ 1: บัญชีและ repo GitHub (ครั้งเดียว)
1. สมัครบัญชีฟรีที่ github.com คุณพิมพ์รหัสผ่านเอง Claude ไม่พิมพ์ให้
2. สร้าง repo: **+** (มุมขวาบน) → **New repository**
   - ชื่อ: เช่น `yourname-hon-mods`
   - **Public** (อัปเดตอัตโนมัติใช้ได้กับ repo สาธารณะเท่านั้น)
   - ติ๊ก **Add a README file** (repo ต้องมีไฟล์อย่างน้อยหนึ่งไฟล์ก่อน Claude จะเพิ่มไฟล์ได้)
   - **Create repository**

## ส่วนที่ 2: เชื่อม GitHub กับ Claude (ครั้งเดียว)
1. ใน Claude: **Customize → Connectors → GitHub Integration**
2. กด **Connect** แล้วล็อกอินบัญชี GitHub ของคุณ "GitHub account connected" ควรมีเครื่องหมายถูก
3. ในหน้าเดียวกัน: กด **Install on GitHub** ข้าง **Claude GitHub App**
   - เลือกบัญชีของคุณเอง
   - เลือก **Only select repositories** แล้วเลือก repo ม็อดของคุณ Claude จะแตะ repo อื่นไม่ได้
   - กด **Install** / **Save**
4. กลับมาที่หน้าเดิม: **Check repository status** เลือก repo ม็อด แล้วดูว่าครบทั้ง 3 ข้อ

แค่เชื่อมบัญชีอย่างเดียว Claude จะ **อ่าน** ได้อย่างเดียว ต้องติดตั้ง Claude GitHub App และเลือก repo ของคุณ Claude ถึงจะ **อัปโหลด** ได้

## ส่วนที่ 3: บอกสกิล (ครั้งเดียว)
เริ่มแชทในแอปเดสก์ท็อปแล้วพิมพ์:
```
Set up GitHub for my mods: my account is <account>, the repo is <repo>.
```
Claude จะตรวจว่าเข้าถึง repo พร้อมสิทธิ์อัปโหลดได้ แล้วบันทึกไว้ ถ้าไม่ได้ มันจะบอกเหตุผล ส่วนใหญ่คือยังไม่ได้ติดตั้งแอปบน repo นั้น ให้ทำส่วนที่ 2 ข้อ 3 ใหม่

## วิธีใช้
- **"เอา <ม็อด> ขึ้น GitHub"**: Claude จะแสดงรายการไฟล์ที่จะอัปโหลดและรอคุณตกลง แล้วอัปโหลด `<Mod>/<Mod>.honmod` และ `<Mod>/version.txt` ตั้งลิงก์อัปเดตในม็อด และตรวจว่า GitHub แสดงเวอร์ชันใหม่แล้ว
- **เวอร์ชันใหม่ของม็อดที่ปล่อยแล้ว**: พิมพ์ประโยคเดิม ชื่อไฟล์บน GitHub จะเหมือนเดิมทุกครั้ง เปลี่ยนแค่เวอร์ชันข้างใน นี่คือสิ่งที่ทำให้อัปเดตอัตโนมัติทำงาน
- **เวอร์ชันทดสอบไม่ถูกอัปโหลด** และมีลิงก์อัปเดตว่างไว้ เพื่อไม่ให้ mod manager เอาเวอร์ชันที่ปล่อยแล้วมาทับเวอร์ชันทดสอบของคุณ
- **ม็อดส่วนตัว**: บอก Claude ครั้งเดียว ("<ม็อด> เก็บไว้ส่วนตัว") แล้วจะไม่ถูกอัปโหลดเลย

## ถ้า Claude อัปโหลดไม่ได้
1. **ตรวจส่วนที่ 2 อีกครั้ง** โดยเฉพาะข้อ 3 (Claude GitHub App ที่เลือก repo ของคุณแล้ว) ส่วนใหญ่ปัญหาอยู่ตรงนี้
2. **ทางสำรอง: ปลั๊กอิน GitHub ทางการ** ในหน้ารวมปลั๊กอินของ Claude ให้เพิ่มปลั๊กอินชื่อ **github** (สร้างโดย GitHub, "Official GitHub MCP server") แล้วล็อกอิน GitHub เมื่อมันถาม จากนั้นเริ่มแชทใหม่แล้วให้ Claude อัปโหลดอีกครั้ง (เราเองใช้วิธีในส่วนที่ 2 ทางสำรองนี้จึงทดสอบน้อยกว่า)
3. **ทางสุดท้าย: อัปโหลดเอง** บางแอปหรือแพ็กเกจไม่ให้สิทธิ์อัปโหลดกับ Claude เลย กรณีนี้ Claude จะเตรียมโฟลเดอร์ไว้ใน `<game>\hon-modding\github\<repo>\` แล้วคุณอัปโหลดเอง: เปิด repo บน github.com → **Add file → Upload files** → ลากโฟลเดอร์ม็อดเข้าไป → **Commit changes** ผลเหมือนกัน เพิ่มแค่หนึ่งขั้นตอน

## แก้ปัญหา
| ปัญหา | วิธีแก้ |
|---|---|
| ไม่มี **GitHub Integration** ใน Customize → Connectors | แพ็กเกจ Team/Enterprise ต้องให้แอดมินเปิด GitHub ให้องค์กรก่อน |
| Claude อ่าน repo ได้แต่อัปโหลดไม่ได้ | ยังไม่ได้ติดตั้ง Claude GitHub App บน repo นั้น: ส่วนที่ 2 ข้อ 3 ถ้ายังไม่ได้: ใช้ปลั๊กอิน GitHub ทางการ (ดู "ถ้า Claude อัปโหลดไม่ได้") |
| ขึ้นว่าไม่พบ repo | เชื่อมผิดบัญชี หรือยังไม่ได้เลือก repo ในแอป ตรวจบน GitHub: **Settings → Applications → Installed GitHub Apps → Claude → Configure** |
| ทุกอย่างดูถูกแต่ยังเข้าไม่ได้ | ตัดการเชื่อมต่อแล้วเชื่อม GitHub Integration ใหม่ใน Claude อาจต้องลองสองครั้ง |
| ผู้เล่นไม่ได้อัปเดต | ตรวจว่า `version.txt` ของม็อดบน GitHub เป็นเลขใหม่ และชื่อไฟล์ `.honmod` ไม่ได้เปลี่ยน |
