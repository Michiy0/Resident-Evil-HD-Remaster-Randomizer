# Resident Evil HD Remaster Randomizer (PC / Steam)

[English](README.en.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [日本語](README.ja.md) · **中文**

> ⚠️ **本翻译尚未经过母语人士校对。** 英文版（[README.en.md](README.en.md)）为准，内容可能更新。如发现错误，请在
> [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) 中告诉我们。

**[⬇ 下载最新版本](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** ·
[报告问题](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)

这个随机器会**打乱游戏中物品的位置**：弹药、草药、色带……不再出现在你熟悉的地方，每次新游戏都不一样。新的物品会
直接出现在地上，拾取前的预览中也能看到。

每次打乱都有一个编号，即**种子**。同一个种子总是得到完全相同的打乱结果：把编号分享给朋友，你们就能在各自的电脑或
Steam Deck 上玩同一局游戏，比较用时或打法。

> 非官方的**粉丝项目**，与 Capcom 无关。不包含任何游戏文件：你需要拥有
> [Steam 版 Resident Evil HD Remaster（生化危机 HD 重制版）](https://store.steampowered.com/app/304240/)。

## 简介

- **物品换位置**：弹药、草药、色带、匕首……如果你愿意，**钥匙和谜题物品**也可以随机，并有逻辑保证游戏始终可以通关。
- **简单的应用**：安装随机器，选择选项，生成种子，就可以开玩。一键即可恢复原版游戏。
- **无需安装其他东西**：一个小小的 DLL 随游戏加载并完成全部工作。从不修改任何游戏文件。
- **便利设置**：内置跳过开门动画、无边框窗口、120 帧、隐藏鼠标指针以及游戏的显示设置；另有 **启动游戏** 和
  **添加到 Steam** 按钮（带专属的 Steam 图片）。
- **克里斯和吉尔**：克里斯为非常简单和简单难度，吉尔为非常简单难度，支持新游戏和“二周目”；普通和困难两人都可以游玩
  （临时）。
- **Windows 和 Steam Deck**：Windows 应用，以及为 Steam Deck 准备的原生 Linux 应用。应用也可以用**手柄**操作
  （在 Steam Deck 上还可以用触控板）。
- **9 种语言**：英语、法语、德语、意大利语、日语、西班牙语、葡萄牙语、俄语和中文（默认使用系统语言）。
- **社区项目**：每位玩家都可以用内置的记录模式帮助记录游戏中的物品。
- **Archipelago（测试版）**：在 [Archipelago](https://archipelago.gg) 多世界中与其他玩家、其他游戏一起玩
  Resident Evil HD Remaster（见 [Archipelago](#archipelago测试版)）。

## 截图

<p align="center"><img src="../images/avant_apres.gif" alt="原版游戏与随机器中的同一个房间" width="640"><br><sub>同一个房间，先是原版游戏，然后是随机器：桌上的匕首变成了绿色草药，挂在墙上的霰弹枪换成了手枪弹匣——无需拾取，一眼就能看到</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="生成种子" width="420"><br><sub>生成种子：钥匙与谜题物品</sub></td>
<td align="center"><img src="../images/appli_installation_en.png" alt="安装" width="420"><br><sub>安装：一键安装 DLL</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_difficulte_en.png" alt="角色与难度：游戏中该选哪个答案" width="420"><br><sub>角色与难度：游戏中该选哪个答案</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="剧透" width="420"><br><sub>剧透：完整的变动列表，按物品类型着色</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_options_en.png" alt="疯狂玩家专用：仅保证结局、无逻辑、温室、信号弹、金色徽章" width="420"><br><sub>疯狂玩家专用：仅保证结局、无逻辑、温室、信号弹、金色徽章</sub></td>
<td align="center"><img src="../images/appli_armes_en.png" alt="武器：随机武器、开局武器和小刀、水壶" width="420"><br><sub>武器：随机武器、开局武器和小刀、水壶</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_indices_en.png" alt="提示：一次揭示一条" width="420"><br><sub>提示：一次揭示一条</sub></td>
<td align="center"><img src="../images/appli_qualite_en.png" alt="便利设置：显示设置、跳过开门动画、隐藏指针" width="420"><br><sub>便利设置：显示设置、跳过开门动画、隐藏指针</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago：状态栏、连接和远程道具箱提示" width="420"><br><sub>Archipelago：状态栏、连接和远程道具箱提示</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago，游戏中：远程道具箱的用法和按键" width="420"><br><sub>Archipelago，游戏中：远程道具箱的用法和按键</sub></td>
</tr>
</table>

## 当前状态

| 已支持 | 即将推出 |
|---|---|
| **克里斯，非常简单和简单**（已记录整个游戏，包括研究所；非常简单由 Arver 记录）；**克里斯，普通和困难：临时**（基于我们在简单难度的记录加上 Benn Powell 的数据，并通过简短记录核对；钥匙和重要物品只会放在安全位置）；**吉尔，非常简单**（Nefer 记录了整个游戏；钥匙逻辑已适配：开锁工具、打火机、榴弹发射器；V-JOLT 空瓶选项：随机或总在 Plant 42 之前）；**吉尔，普通和困难：临时**（Nefer 的非常简单记录加上 Benn Powell 的数据）。新游戏和“二周目” | 吉尔的简单难度（需要记录） |
| 164 个位置：弹药（手枪、霰弹枪、马格南）、绿色、红色和蓝色草药、色带、匕首、闪光手雷、自卫手枪、急救喷雾和急救箱 | — |
| **随机钥匙**和**随机谜题物品**选项（**带逻辑**）：游戏始终可以通关（钥匙绝不会放在它所开的门后面）。每件物品都可以勾选或取消；3 张 MO 磁盘可以逐一选择。洋馆、庭院、宿舍和研究所，包括谜题 | 蜜蜂标本和无钩鱼饵（移动它们会让水族箱谜题卡住，因此保持原位） |
| **地上可见物品**：新物品显示在房间里和预览中，包括游戏中掉落或出现的物品（狗项圈、墓碑徽章）、调查获得的物品（壁炉徽章、鱼钩）以及短暂场景中拿到的物品；**随机初始道具箱**选项（“再来一次”也适用）；**开局即有衣帽间钥匙**选项 | — |
| **随机武器**，可选择要打乱的武器（手枪、霰弹枪、突击霰弹枪、马格南；吉尔还有榴弹发射器）和**开局保证有武器**（开局连同弹药放入物品栏；使用吉尔时替换初始手枪）；**随机初始小刀**（可能开局没有武器！）；小刀（吉尔使用她自己的小刀）、无限武士之刃和无限火箭筒的真实地面模型 | 作为普通武器的火焰喷射器、随机敌人、随机门 |
| **水壶**：随机水壶（总能找到）和拾取时已装满（2 次） | — |
| **娱乐**部分：**奖励武器**（无限弹药的武士之刃和火箭筒，各自替换一件随机物品）和**燃料舱拾取时已装满**（奔跑、被攻击或开枪会爆炸！）。**疯狂玩家专用**：温室里的重要物品、**信号弹随机放置**、**金色徽章随机放置**、**火焰喷射器随机放置**（克里斯：拿巨石通道里的物品前先带上它，身后的门会关上）、**开局可能获得自卫手枪**（配合开局保证武器，只有一发子弹的自卫手枪会像其他武器一样被抽中）、**仅保证结局**和**无逻辑**（纯粹混乱，游戏几乎总会卡住） | — |
| **提示**标签页：每件重要物品在哪里（先区域，再具体房间）以及每个房间是否藏着东西，每条提示点击前都隐藏，带搜索栏。**剧透**按物品类型着色（钥匙、谜题物品、武器、回复、弹药、色带、防御道具），武器弹药数完整写出，并显示初始物品栏 | — |
| **便利设置**标签页：**跳过开门动画**、**无边框窗口**、**120 帧**（无边框或窗口模式）、**隐藏鼠标指针**，以及游戏的显示设置（分辨率、刷新率、垂直同步）；**启动游戏** 和 **添加到 Steam** 按钮（带专属图片的非 Steam 快捷方式，在 Steam Deck 上还带专属操作设置：右触控板 = 鼠标，左触控板 = 滚动） | — |
| Windows 和 **Steam Deck**（已在 Proton 下实机测试，包括 SD 卡）；Linux。应用的**手柄支持**：方向键移动，A 确认，B 取消，LT / RT 切换标签页，LB / RB 切换子标签页，右摇杆滚动 | — |
| **[Archipelago](#archipelago测试版)**（测试版）：克里斯（所有难度）和吉尔（非常简单、普通、困难）；世界可在应用中安装，`.yaml` 沿用单人模式的选项，客户端随游戏启动；其他玩家的物品显示 Archipelago 标志和真实名称，收到的物品进入远程道具箱 | DeathLink、通过剧情获得的物品（例如巴里的榴弹发射器） |

**所需游戏版本**：当前 Steam 版 `bhd.exe`（9,640,360 字节）。应用会检查版本；如果是其他版本，随机器不会启用，游戏保持原样。

## 尚待完成的内容

随机器已经可以游玩，但还有很多计划中的内容，大致顺序如下：

1. **其他难度**：吉尔的简单难度还需要记录（新游戏，*II. Gamer*）；普通和困难难度的简短记录可以确认克里斯和吉尔的
   临时数据。
2. **[Archipelago](#archipelago测试版)**（测试版）：真正的多人游戏、DeathLink，以及通过剧情获得的物品。
3. **火焰喷射器**（仅克里斯）：在游戏中测试*疯狂玩家专用*选项。
4. **随机敌人**：打乱每个房间的敌人。
5. **随机门**：每扇门通往另一个房间。

## Archipelago（测试版）

[Archipelago](https://archipelago.gg) 是一个多游戏随机器：你游戏中的物品可能出现在其他玩家的游戏里（反之亦然），
大家各玩各的游戏，同时进行。

<p align="center"><img src="../images/messages_archipelago.gif" alt="游戏内消息：从其他玩家收到和发送给他们的物品，带有游戏中的物品图标" width="720"><br><sub>从其他玩家收到的物品和你发送给他们的物品会显示在左上角，并带有游戏中的物品图标——游戏时无需查看应用</sub></p>

**所需条件**：[Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 或更高版本，以及随机器应用。

### 准备

1. **安装世界**（`re_hd_remaster.apworld`）：在应用的 *Archipelago*（*准备 apworld / yaml*） 标签页点击 **将世界安装到 Archipelago**。手动安装：
   文件在应用文件夹和发布页面中，放入 Archipelago 的 `custom_worlds` 文件夹。只有生成游戏的人需要它（通常是房主）。
2. **创建你的 `.yaml`**：在单人模式的标签页中选择选项（角色、难度、武器、钥匙和谜题物品、初始小刀和道具箱等），在
   *Archipelago*（*准备 apworld / yaml*） 标签页填写玩家名，然后点击 **创建我的 .yaml 文件**。把它发给房主，房主像其他游戏一样生成游戏。
3. **连接**：在 *Archipelago*（*游玩*） 标签页填写服务器（地址:端口）、玩家名和密码（如果有），然后点击 **启用**。之后客户端会
   **随游戏**自动启动：无需保持任何窗口打开。在 Linux / Steam Deck 上，标签页会给出一个需要复制到 Steam 的启动选项
   （尚未测试）。
4. **游戏**：用 `.yaml` 中的角色和难度开始**新游戏**。

### 游戏中

<p align="center"><img src="../images/objet_archipelago.gif" alt="游戏中的 Archipelago 物品：东翼储藏室箱子上一个发光的小 Archipelago 标志，在吉尔旁边" width="640"><br><sub>属于其他玩家的物品：带光芒的 Archipelago 标志，便于发现</sub></p>

- **Archipelago 物品**（其他玩家的物品）：一个小小的 Archipelago 标志。拾取时，游戏会显示物品的真实名称和主人（例如
  *Map Bombs (Nefer)*）；物品会发送给主人，即使物品栏已满也不会占用格子。
- **收到的物品**进入**道具箱**。由于开局时没有钥匙无法到达任何道具箱，收到第一件物品后，可以用 **B** 键（键盘）或
  **L3 + R3**（同时按下两个摇杆，手柄）在任何地方打开**远程道具箱**。一旦进入有真正道具箱的房间，本局游戏中它就会
  停用（会有消息提示）。
- **远程道具箱的按键**：可在应用的 *Archipelago* 标签页、*游戏中* 子标签页中更改（下次启动游戏时生效）。
- 收到的**防御物品**（匕首、闪光弹、吉尔的锂电池）会像拾取时一样直接进入**战术军械库**。
- **目标**：到达结局后，服务器会知道你的游戏已经完成。
- **钥匙和谜题物品**：与单人模式相同的逻辑，游戏始终可以通关。

### 测试版的限制

- **克里斯**：所有难度（普通和困难使用临时数据）；**吉尔**：非常简单、普通和困难（临时）；她的简单难度尚未记录。
- **DeathLink** 已在选项中，但在游戏中还没有效果。
- 奖励武器不在 Archipelago 中。

## 记录进度

在**新游戏**中已记录房间的比例，按角色和难度划分（见 [协助项目](#协助项目)）。详情见[英文版](README.en.md#survey-progress)。

<img src="../images/progression_en.svg" alt="记录进度" width="800">

## 安装

### Windows

1. 从 **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** 下载
   `ResidentEvilHDRemasterRandomizer-v…-windows.zip`，解压到任意位置。
2. 运行 `Resident Evil HD Remaster Randomizer.exe`。游戏文件夹会被自动找到（否则点击 **浏览…**）。
3. **安装** 标签页：点击 **安装 DLL**（只需一次）。**生成种子** 标签页随即解锁。
4. 选择选项，点击 **生成种子**（保持勾选“将种子安装到游戏”）。
5. 通过 Steam，用**应用中选择的角色和难度**启动游戏（默认是克里斯、简单）。简单难度：在询问游戏风格的问题中选择
   第 2 个答案 **“II”**。从通关存档开始（“再来一次”）：按名称选择难度。使用其他角色或难度时，种子不会生效。

更换种子：生成新的种子并重启游戏。应用会**自动更新**：启动时检查一次，保持打开时每 10 分钟检查一次（也可以用 ⟳ 按钮立即检查）。

> **SmartScreen / 杀毒软件**：exe 没有签名（业余项目）。Windows 可能显示“Windows 已保护你的电脑”→ *更多信息* →
> *仍要运行*。部分杀毒软件可能误报 DLL：它使用了硬件断点（与 Cheat Engine 相同）。全部源代码都在本仓库中。

### Steam Deck / Linux

应用提供**原生 Linux 版本**（无需 Proton）；游戏本身仍通过 Proton 运行。

1. 在**桌面模式**下载 `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` 并解压。
2. 双击 `Resident Evil HD Remaster Randomizer`（如有需要：右键 → *属性* → *权限* →“可执行”）。游戏会在你的 Steam
   库中被找到，包括 SD 卡。
3. **安装** 标签页：点击 **安装 DLL**，然后 **复制** 启动选项，并在 Steam 中粘贴一次（*游戏属性 → 启动选项*）：
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   如果你使用 **BhdTool**（或其他使用 `dinput8.dll` 的模组），请勾选 *同时加载 dinput8.dll*。
4. **生成种子**，然后启动游戏。

要在**游戏模式**中使用应用，请点击应用底部的 **添加到 Steam**（先关闭 Steam）：它会作为非 Steam 游戏加入，带有专属图片
和专属操作设置（按键操作应用，右触控板 = 鼠标，左触控板 = 滚动）。右上角的 **退出** 按钮可以正常关闭它。

**恢复原版游戏**：在应用中点击 **卸载 DLL**（在 Steam Deck 上还需删除启动选项）。

## 使用方法

应用有八个标签页，右上角可以选择语言（“自动”= 系统语言）。

- **安装** — 游戏文件夹、随机器和已安装种子的状态、安装 / 更新 / 卸载 DLL（以及 Steam Deck 上的启动选项）。
- **生成种子** — 包含八个子标签页：
  - *角色与难度*：克里斯（非常简单、简单；普通和困难为临时支持）或吉尔（非常简单；普通和困难为临时支持）；只属于某个角色的内容只在选择该角色时显示；
  - *选项*：地上可见物品、随机初始道具箱；
  - *武器*：随机武器（含武器列表）、开局保证有武器、随机初始小刀；下方是 *水壶*（随机、已装满）；
  - *钥匙与谜题物品*：随机钥匙和谜题物品，各有列表（*MO 磁盘* 可展开 3 张磁盘，*旧钥匙* 可展开 5 把旧钥匙）；
    使用吉尔时还有第三张卡片：*空瓶（V-JOLT）*；
  - *疯狂玩家专用*：仅保证结局；无逻辑；温室里的重要物品；信号弹随机放置；金色徽章随机放置；火焰喷射器随机放置（克里斯：
    先拿到火焰喷射器再拿巨石通道里的物品，身后的门会关上）；开局可能获得自卫手枪；
  - *敌人*：随机敌人（即将推出）；
  - *门*：随机门，每扇门通往另一个房间（即将推出）；
  - *娱乐*：奖励武器（武士之刃、火箭筒或两者）和燃料舱拾取时已装满；
  - **生成种子**，旁边是种子（或“随机”）——相同种子 + 相同选项 = 相同结果。
- **剧透** — 显示初始物品栏，并以表格显示完整的变动列表（按物品类型着色），可搜索和排序；勾选 *显示剧透* 之前保持隐藏。
- **提示** — 每件重要物品在哪里，以及每个房间是否藏着东西；每个单元格点击前都隐藏，带搜索栏。物品颜色与剧透中相同。
- **便利设置** — 游戏的显示设置（分辨率、刷新率、全屏／窗口／无边框窗口、30／60／120 帧、垂直同步；所选模式下
  不适用的选项会变灰），然后是跳过开门动画和隐藏指针。下次启动游戏时生效。
- **Archipelago**（测试版）— 安装世界、创建 `.yaml`、连接（客户端随游戏启动），以及远程道具箱的用法
  （见 [Archipelago](#archipelago测试版)）。
- **协助项目** — 记录模式和进度条。
- **信息** — 致谢和本页面的链接。

窗口底部的 **启动游戏** 会通过 Steam 启动游戏，**添加到 Steam** 会把应用连同图片添加到你的 Steam 库（请先退出 Steam）。

**手柄**：一碰手柄，红色边框就会标出当前选中的项目。方向键或左摇杆移动，**A** 确认（打开下拉列表，再按 A 选择），**B**
取消，**LT / RT** 切换标签页，**LB / RB** 切换子标签页，右摇杆滚动；LT / RT 和 LB / RB 会显示在标签页两侧。移动鼠标即回到
鼠标模式。

### 兼容性

- **BhdTool**：兼容（它使用 `dinput8.dll`，随机器使用 `xinput1_4.dll`）。
- **其他安装 `xinput1_4.dll` 的模组**：不兼容。应用会检测到它，并且绝不会改动它。

## 推荐模组

跳过开门动画、无边框窗口、120 帧和隐藏指针现在都已内置在随机器中（**便利设置**标签页）：不再需要另外安装便利类模组。

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102)（Arcturium）修复了游戏全部 2500 张
背景，也就是角色行走其中的预渲染场景：在游戏原始分辨率下细节更丰富、画面更干净。安装：把它的 `nativePC` 文件夹复制到
游戏文件夹并覆盖文件。

## 协助项目

随机器只会打乱已经**记录过**的物品。任何人都可以通过游玩来帮忙：

1. **协助项目** 标签页 → 勾选 **记录模式**（需已安装 DLL）。
2. 开始一局**新游戏**。
3. 不拾取任何物品地逛各个房间；在每个房间停留约 2 秒。
4. 打开日志（**打开日志** 按钮），附在一个
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) 中，并注明角色和难度。

**小提示：[BhdTool](https://github.com/eleval/BhdTool) 能节省大量时间**（直接跳到任意房间；用 **F5** 打开菜单）。

## 报告问题

创建一个 [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)，附上 `randomizer_journal.txt`
（**打开日志** 按钮），并写明种子、选项、平台以及发生了什么。

## 开发者

请参阅[英文版](README.en.md#for-developers)（工作原理、仓库内容、构建方法）。

## 致谢

- **作者**：**Jojo / Michiyo**（Delage Jordan）— [GitHub 主页](https://github.com/Michiy0)
- 🏅 **核心测试玩家**：**Nefer**（Quentin B）— 测试游玩及大部分物品记录
- **测试与物品记录**：**Nico**（De Oliveira Gomes Nicolas）— “Number One Chris Fan” 👊
- **测试与物品记录**：**Arver**（Arnaud L.）
- **[BhdTool](https://github.com/eleval/BhdTool)**（eleval，GPLv3）：房间名称与连接、*便利设置*标签页中的跳过开门动画，对记录工作帮助很大。研究所电梯音效的修正来自 FluffyQuack 的 Door Skip 模组。
- **[Archipelago](https://archipelago.gg)**：可进行多世界游戏的跨游戏随机器。**ARCtool**（FluffyQuack）帮助我们研究了游戏档案。
- 灵感来自社区随机器（BioRand、Benn Powell 的旧版随机器）。临时难度使用了 Benn Powell 随机器中的物品数据。

## 许可证

GPLv3 — 见 [LICENSE](../LICENSE)。
