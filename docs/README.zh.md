# Resident Evil HD Remaster Randomizer (PC / Steam)

[![release](https://img.shields.io/github/v/release/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=release&color=2563eb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest) [![License](https://img.shields.io/github/license/Michiy0/Resident-Evil-HD-Remaster-Randomizer?label=License&color=0a7bbb)](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/blob/main/LICENSE) ![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20Steam%20Deck-0078d6) [![Game](https://img.shields.io/badge/Game-Resident%20Evil%20HD%20Remaster%20%28Steam%29-a01c1c)](https://store.steampowered.com/app/304240/) [![Archipelago](https://img.shields.io/badge/Archipelago-0.6.8%2B-8b5cf6)](https://archipelago.gg) ![Languages](https://img.shields.io/badge/Languages-9-2e8b57) [![Ko-fi](https://img.shields.io/badge/Ko--fi-%E6%94%AF%E6%8C%81-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/jojo_michiy0)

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
- **便利设置**：内置跳过开门动画、无边框窗口、90 / 120 帧、隐藏鼠标指针以及游戏的显示设置；**跳过启动时的标志和视频**和**跳过新游戏开场**
  （几秒钟内就在餐厅开始游戏）；另有 **启动游戏** 和 **添加到 Steam** 按钮。
- **克里斯和吉尔**：克里斯为非常简单、简单和普通难度，吉尔为非常简单、简单和普通难度，支持新游戏和“二周目”；两人的专家难度
  仅在“二周目”中（游戏只在这里提供）。
- **Windows 和 Steam Deck**：Windows 应用，以及为 Steam Deck 准备的原生 Linux 应用。 另有为手柄和游戏模式设计的 **Steam Deck 应用**（可在应用内更新；压缩包 `…-steamdeck.tar.gz`）。
- **9 种语言**：英语、法语、德语、意大利语、日语、西班牙语、葡萄牙语、俄语和中文（默认使用系统语言）。
- **社区项目**：每位玩家都可以用内置的记录模式帮助记录游戏中的敌人，或报告问题。
- **追踪器和声音**：游戏内追踪器，带地图、物品网格和设置菜单；游戏的音乐和音效可以打乱，也可以换成你自己的。
- **Archipelago（测试版）**：在 [Archipelago](https://archipelago.gg) 多世界中与其他玩家、其他游戏一起玩
  Resident Evil HD Remaster（见 [Archipelago](#archipelago测试版)）。

## 截图

<p align="center"><img src="../images/avant_apres.gif" alt="原版游戏与随机器中的同一个房间" width="640"><br><sub>同一个房间，先是原版游戏，然后是随机器：桌上的匕首变成了绿色草药，挂在墙上的霰弹枪换成了手枪弹匣——无需拾取，一眼就能看到</sub></p>

<table>
<tr>
<td align="center"><img src="../images/appli_generer_en.png" alt="生成种子：角色、难度和“你的种子”方块" width="420"><br><sub>生成种子：角色、难度和“你的种子”方块</sub></td>
<td align="center"><img src="../images/appli_accueil_en.png" alt="主页：游戏、DLL，然后是种子" width="420"><br><sub>主页：游戏、DLL，然后是种子</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_cles_en.png" alt="钥匙与谜题物品，列表已展开" width="420"><br><sub>钥匙与谜题物品，列表已展开</sub></td>
<td align="center"><img src="../images/appli_spoiler_en.png" alt="剧透：完整的变动列表，按物品类型着色" width="420"><br><sub>剧透：完整的变动列表，按物品类型着色</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_chaos_en.png" alt="混乱：危险选项（附风险说明），然后是娱乐选项" width="420"><br><sub>混乱：危险选项（附风险说明），然后是娱乐选项</sub></td>
<td align="center"><img src="../images/appli_indices_en.png" alt="提示：一次揭示一条" width="420"><br><sub>提示：一次揭示一条</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_qualite_en.png" alt="便利设置：显示设置、跳过开门动画、隐藏指针" width="420"><br><sub>便利设置：显示设置、跳过开门动画、隐藏指针</sub></td>
<td align="center"><img src="../images/appli_archipelago_en.png" alt="Archipelago：三个步骤（创建文件、发给主持人、加入游戏）" width="420"><br><sub>Archipelago：三个步骤（创建文件、发给主持人、加入游戏）</sub></td>
</tr>
<tr>
<td align="center"><img src="../images/appli_portes_en.png" alt="随机门：三个级别，每个选项都有说明" width="420"><br><sub>随机门：三个级别，每个选项都有说明</sub></td>
<td align="center"><img src="../images/appli_archipelago_jeu_en.png" alt="Archipelago，游戏中：远程道具箱的用法和按键" width="420"><br><sub>Archipelago，游戏中：远程道具箱的用法和按键</sub></td>
</tr>
</table>

## 当前状态

| 已支持 | 即将推出 |
|---|---|
| **克里斯，非常简单、简单和普通**（已记录整个游戏，包括研究所；非常简单由 Arver 记录，普通由 Nefer 记录）；**克里斯，专家**（仅“二周目”，Nico 记录了整个游戏）；**吉尔，非常简单和普通**（Nefer 记录了整个游戏；钥匙逻辑已适配：开锁工具、打火机、榴弹发射器；V-JOLT 空瓶选项：随机或总在 Plant 42 之前）；**吉尔，简单**（Arver 记录了整个游戏）；**吉尔，专家**（仅“二周目”，Nico 记录了整个游戏）。新游戏和“二周目” | — |
| 每个难度约 260 个位置：弹药（手枪、霰弹枪、马格南）、绿色、红色和蓝色草药、色带、匕首、闪光手雷、自卫手枪、急救喷雾和急救箱 | — |
| **随机钥匙**和**随机谜题物品**选项（**带逻辑**）：游戏始终可以通关（钥匙绝不会放在它所开的门后面）。每件物品都可以勾选或取消；3 张 MO 磁盘可以逐一选择。洋馆、庭院、宿舍和研究所，包括谜题 | 蜜蜂标本和无钩鱼饵（移动它们会让水族箱谜题卡住，因此保持原位） |
| **地上可见物品**：新物品显示在房间里和预览中，包括游戏中掉落或出现的物品（狗项圈、墓碑徽章）、调查获得的物品（壁炉徽章、鱼钩）以及短暂场景中拿到的物品；**随机初始道具箱**选项（“再来一次”也适用）；**开局即有衣帽间钥匙**选项 | — |
| **随机武器**，可选择要打乱的武器（手枪、霰弹枪、突击霰弹枪、马格南；吉尔还有榴弹发射器）和**开局保证有武器**（开局连同弹药放入物品栏；使用吉尔时替换初始手枪）；**随机初始小刀**（可能开局没有武器！）；小刀（吉尔使用她自己的小刀）、无限武士之刃和无限火箭筒的真实地面模型 | — |
| **随机敌人**（Alpha 版，Windows、Linux 和 Steam Deck）：约二十个房间中的普通敌人会被替换。可选择敌人种类、为每种敌人调整出现频率、设置暴君和丽莎·特雷沃的数量；Boss 和剧情中的敌人保持不变。敌人文件可一键从你自己的游戏中提取。也可用于 Archipelago（Alpha 版）：使用此选项的每位玩家在自己的电脑上提取文件 | |
| **随机门**（Alpha 版，Windows、Linux 和 Steam Deck）：整个游戏中每扇门都通往另一个房间，而且走回头路总能回到原来的地方。三个级别（简单、普通、困难）以及多个选项：**随机门锁**、**随机起始房间**、**服装间的门**、**开局随处打开道具箱**（直到找到第一个真正的道具箱）、**医疗室密码门已解锁**，使用克里斯时还有**营救瑞贝卡无倒计时**。逻辑保证游戏始终可以通关；已通过计算验证，尚未在游戏中完整通关 | Archipelago |
| **移除物品**：可以移除回复、弹药、色带或防御道具，由其他普通物品代替。**到处都是自卫手枪**（混乱）：所选种类全部变成只有一发子弹的自卫手枪。两者也可用于 Archipelago | — |
| **水壶**：随机水壶（总能找到）和拾取时已装满（2 次） | — |
| **混乱**标签页，分为两部分。**娱乐**：**奖励武器**（无限弹药的武士之刃和火箭筒，各自替换一件随机物品）。**危险**：**燃料舱拾取时已装满**（奔跑、被攻击或开枪会爆炸！）、温室里的重要物品、**信号弹随机放置**、**金色徽章随机放置**、**火焰喷射器随机放置**（克里斯：拿巨石通道里的物品前先带上它，身后的门会关上）、**开局可能获得自卫手枪**（配合开局保证武器，只有一发子弹的自卫手枪算作开局武器：会像其他武器一样被抽中，但绝不会出现在小刀的位置；若未被抽中，可能出现在其他任何地方，包括开局物品箱）、**仅保证结局**和**无逻辑**（纯粹混乱，游戏几乎总会卡住），**非常危险的丧尸（Forest）**（浑身挂满手雷的奖励丧尸：朝它开枪 = 立即游戏结束；否则会被移除，即使已解锁该奖励） | — |
| **提示**标签页：每件重要物品在哪里（先区域，再具体房间）以及每个房间是否藏着东西，每条提示点击前都隐藏，带搜索栏。**剧透**按物品类型着色（钥匙、谜题物品、武器、回复、弹药、色带、防御道具），武器弹药数完整写出，并显示初始物品栏 | — |
| **便利设置**标签页：**跳过开门动画**、**无边框窗口**、**90 / 120 帧**（无边框或窗口模式）、**隐藏鼠标指针**，以及游戏的显示设置（分辨率、刷新率、垂直同步）；**启动游戏** 和 **添加到 Steam** 按钮（带专属图片的非 Steam 快捷方式，在 Steam Deck 上还带专属操作设置：右触控板 = 鼠标，左触控板 = 滚动），**跳过启动时的标志和视频**（直接进入标题画面），**跳过新游戏开场**（克里斯和吉尔：没有抵达视频、没有大厅剧情、没有巴里的剧情；直接在餐厅开始游戏） | — |
| **声音和音乐**：打乱游戏的音乐、环境音和音效，或换成你自己的文件；可分享声音包 | — |
| **游戏内界面**：游戏地图上的追踪器、重要物品网格、房间平面图、消息和设置菜单 | — |
| Windows 和 **Steam Deck**（已在 Proton 下实机测试，包括 SD 卡）；Linux | — |
| **[Archipelago](#archipelago测试版)**（测试版）：克里斯（非常简单、简单、普通、“二周目”中的专家）和吉尔（非常简单、简单、普通、“二周目”中的专家）；世界可在应用中安装，`.yaml` 有自己的选项窗口，客户端随游戏启动；其他玩家的物品显示 Archipelago 标志和真实名称，收到的物品进入远程道具箱、**DeathLink** | 通过剧情获得的物品（例如巴里的榴弹发射器） |

**所需游戏版本**：当前 Steam 版 `bhd.exe`（9,640,360 字节）。应用会检查版本；如果是其他版本，随机器不会启用，游戏保持原样。

## 尚待完成的内容

随机器已经可以游玩，但还有很多计划中的内容，大致顺序如下：

1. **[Archipelago](#archipelago测试版)**（测试版）：通过剧情获得的物品。
2. **火焰喷射器**（仅克里斯）：在游戏中测试*混乱*标签页中的选项。
3. **随机敌人**（Alpha 版）：完成敌人记录，然后加入 Archipelago。
4. **随机门**（Alpha 版）：用它完整通关，然后加入 Archipelago。

## Archipelago（测试版）

[Archipelago](https://archipelago.gg) 是一个多游戏随机器：你游戏中的物品可能出现在其他玩家的游戏里（反之亦然），
大家各玩各的游戏，同时进行。

<p align="center"><img src="../images/messages_archipelago.gif" alt="游戏内消息：从其他玩家收到和发送给他们的物品，带有游戏中的物品图标" width="720"><br><sub>从其他玩家收到的物品和你发送给他们的物品会显示在左上角，并带有游戏中的物品图标——游戏时无需查看应用</sub></p>

**所需条件**：[Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8 或更高版本，以及随机器应用。

### 准备

应用的 *Archipelago* 标签页显示三个步骤，完成后会打上绿色对勾：

1. **创建你的玩家文件**：点击 **创建我的 .yaml 文件**。会打开一个窗口，包含文件的全部内容：玩家名、角色、难度以及 Archipelago 支持的选项。可用快速开始
   （入门、经典、混沌）或 **复制我的单人选项** 自动填写。这些选择与单人模式分开，并会被记住。点击 **生成我的 .yaml**。
2. **把它发给主持人**：**显示我的文件** 会打开所在文件夹。如果你就是主持人，点击 **我是主持人**：那里的按钮会把世界（`re_hd_remaster.apworld`）安装到
   Archipelago，并说明如何创建游戏。手动安装：文件在发布页面中，放入 Archipelago 的 `custom_worlds` 文件夹。
3. **加入游戏**：填写服务器（地址:端口）和密码（如果有；名字已自动填好），然后点击 **启用**。之后客户端会**随游戏**自动启动：无需保持任何窗口打开。在
   Linux / Steam Deck 上，标签页会给出一个需要复制到 Steam 的启动选项（尚未测试）。
4. **游戏**：用 `.yaml` 中的角色和难度开始**新游戏**。

### 游戏中

<p align="center"><img src="../images/logo_archipelago_tourne.gif" alt="游戏中的 Archipelago 物品：在发电机房地面上旋转的 Archipelago 标志" width="480"><br><sub>属于其他玩家的物品：旋转的 Archipelago 标志，便于发现</sub></p>

- **Archipelago 物品**（其他玩家的物品）：一个小小的 Archipelago 标志。拾取时，游戏会显示物品的真实名称和主人（例如
  *Map Bombs (Nefer)*）；物品会发送给主人，即使物品栏已满也不会占用格子。
- **收到的物品**进入**道具箱**。由于开局时没有钥匙无法到达任何道具箱，收到第一件物品后，可以用 **B** 键（键盘）或
  **L3 + R3**（同时按下两个摇杆，手柄）在任何地方打开**远程道具箱**。一旦进入有真正道具箱的房间，本局游戏中它就会
  停用（会有消息提示）。
- **远程道具箱的按键**：可在应用的 *Archipelago* 标签页、*游戏内按键* 子标签页中更改（下次启动游戏时生效）。
- 收到的**防御物品**（匕首、闪光弹、吉尔的锂电池）会像拾取时一样直接进入**战术军械库**。
- **目标**：到达结局后，服务器会知道你的游戏已经完成。
- **钥匙和谜题物品**：与单人模式相同的逻辑，游戏始终可以通关。
- 收到的**弹药和色带**会叠加到道具箱中已有同类物品的格子里（和游戏一样每格最多 255），不会分成许多小堆。
- **服务器地址变了？** 打开游戏内菜单（**F1**，或 **LB + RB + Start**）的 *Archipelago* 页：断开连接，修改地址、名字或密码，再重新连接，键盘和手柄都可以。即使没有在应用中启用 Archipelago，也可以从那里连接（新功能，尚未在游戏中测试）。
- **DeathLink**（应用 *Archipelago* 选项卡中的复选框）：你死亡时，其他玩家也会死亡；其他玩家死亡时，你的角色会在你能操作时立即死亡（不会在开门或过场中）。死亡消息以红色显示。

### 测试版的限制

- **克里斯**：非常简单、简单、普通和专家（“二周目”）；**吉尔**：非常简单、简单、普通和专家（“二周目”）。
- **无逻辑**选项不在 Archipelago 中。

## 安装

### 下载哪个文件？

所有文件都在 **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases)** 页面。请选择其中一个：

| | 完整版应用 | 精简版应用 |
|---|---|---|
| **Windows** | `ResidentEvilHDRemasterRandomizer-v…-windows.zip` | `ResidentEvilHDRemasterRandomizer-v…-windows-simple.zip` |
| **Linux** | `ResidentEvilHDRemasterRandomizer-v…-linux.tar.gz` | `ResidentEvilHDRemasterRandomizer-v…-linux-simple.tar.gz` |
| **Steam Deck** (Alpha 版) | — | `ResidentEvilHDRemasterRandomizer-v…-steamdeck.tar.gz` |

⚠️ Steam Deck 应用处于 **ALPHA 版**：其新功能尚未在真正的 Steam Deck 上测试。

两者的随机器完全相同。完整版另有季节主题、背景音乐和动画，精简版没有。两者各自使用自己的文件更新。Steam Deck 应用只有一个版本：没有主题、音乐和动画。只有手动安装 Archipelago 世界时才需要 `re_hd_remaster.apworld`。

### Windows

1. 从 **[Releases](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/releases/latest)** 下载
   `ResidentEvilHDRemasterRandomizer-v…-windows.zip`，解压到任意位置。
2. 运行 `Resident Evil HD Remaster Randomizer.exe`。游戏文件夹会被自动找到（否则点击 **浏览…**）。
3. **主页** 页面：点击 **安装 DLL**（只需一次）。**生成种子** 页面随即解锁。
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
3. **主页** 页面：点击 **安装 DLL**，然后 **复制** 启动选项，并在 Steam 中粘贴一次（*游戏属性 → 启动选项*）：
   ```
   WINEDLLOVERRIDES="xinput1_4=n,b" %command%
   ```
   如果你使用 **BhdTool**（或其他使用 `dinput8.dll` 的模组），请勾选 *同时加载 dinput8.dll*。
4. **生成种子**，然后启动游戏。

可选：在解压后的文件夹中运行 `sh install.sh`，即可将应用添加到应用程序菜单（无需 `sudo`；用 `uninstall.sh` 移除）。

要在**游戏模式**中使用应用，请点击应用底部的 **添加到 Steam**（先关闭 Steam）：它会作为非 Steam 游戏加入，带有专属图片
和专属操作设置（按键操作应用，右触控板 = 鼠标，左触控板 = 滚动）。右上角的 **退出** 按钮可以正常关闭它。

**恢复原版游戏**：在应用中点击 **卸载 DLL**（在 Steam Deck 上还需删除启动选项）。

## 使用方法

应用左侧有一个包含八个页面的**侧边栏**。侧边栏底部：**添加到 Steam**、更新（**稳定版**或**测试版**渠道）和语言
（“自动”= 系统语言，否则为英语）。☰ 按钮可将侧边栏缩成图标。每个页面顶部：游戏状态（随机器已安装、种子已安装）和
**启动游戏** 按钮。

- **主页** — 三个步骤，完成后显示 ✓：**游戏文件夹**、**随机器 DLL**（安装、更新、卸载；在 Linux / Steam Deck 上，
  显示需要复制到 Steam 的启动选项）和**已安装的种子**。
- **生成种子** — 安装 DLL 后解锁。顶部有一排标签：*角色与难度*、*武器/物品/道具箱*、*钥匙与谜题物品*、*混乱*、
  *敌人* 和 *门*。每个选项是一行，带开关和说明，说明按风险着色（灰色：信息，琥珀色：注意，红色：
  可能导致无法通关）；列表（武器、钥匙、谜题物品……）在其选项下方展开。克里斯和吉尔是两张大卡片。底部的**你的种子**方块始终可见：角色与难度、已启用的选项数、**预设**（探索、经典、混乱，或你命名保存的
  预设）、种子编号（骰子随机抽取）和 **生成种子** —— 相同编号 + 相同选项 = 相同结果。保持勾选 *将种子安装到游戏*
  即可直接安装（需关闭游戏）。
- **我的种子** — **提示**（每个重要物品在哪里：先是区域，再是具体房间，以及每个房间藏着什么；每条提示点击前都隐藏），
  以及三个剧透视图，在点击 *显示剧透* 之前都被遮住：**物品**（初始物品栏和所有改动，按物品类型着色，可搜索和排序）、
  **敌人**、**房间与门**（每扇门通往哪里、需要哪把钥匙，以及两个房间之间的**路线搜索**）。
- **便利设置** — 游戏的显示设置（分辨率、刷新率、全屏 / 窗口 / 无边框、30 / 60 / 90 / 120 帧、垂直同步）、跳过开门和
  隐藏光标。下次启动游戏时生效。
- **声音与音乐** — 与种子无关，安装之前不会有任何改变。可打乱游戏的音乐、环境音和音效（敌人、武器、门与场景），
  或换成你自己的文件（MP3、OGG、WAV、FLAC），可随机，也可用 *自己选择* 逐个指定。
  一键恢复原始声音。你添加的声音及其位置可以做成**声音包**分享，其中不含任何游戏声音。
- **Archipelago**（测试版）— 四个子页面：*步骤*（你的 `.yaml`、主持人、加入）、*游戏内按键*（远程道具箱）、*帮助* 和 *日志*（见 [Archipelago](#archipelago测试版)）。
- **协助项目** — 记录模式（见下文）。
- **致谢** — 作者、测试者、感谢。

消息（种子已生成、DLL 已安装……）显示在窗口底部的横条中，会自动消失。游戏运行时，应用不会写入游戏文件夹。

**手柄**：应用不再支持手柄操作（使用鼠标和键盘）。另有专为 Steam Deck 制作的独立应用（`…-steamdeck.tar.gz`）。

### 游戏内界面与追踪器

默认开启，强烈推荐，尤其是在 Archipelago 中（可在**便利设置**选项卡中关闭：关闭后不再显示任何内容，包括 Archipelago 消息）。
按 **F1**，或手柄上的 **LB + RB + Start**，可在游戏上方打开设置菜单。此时游戏不会暂停。**F1** 和 **T** 键可在此菜单或“便利设置”页面中更改。

同一菜单还可以**随处存档，无需色带**（*常规*），关闭或恢复更换过的音乐和音效，并选择追踪器颜色：白色表示可以拿到，黄色表示有风险，红色表示暂时拿不到（新功能，尚未在游戏中测试）。

- **追踪器**：在游戏地图上显示已去过房间中的物品（文件和地图除外）：隐藏、仅圆点（默认）、圆点＋重要性，或物品图标＋名称列表
  （在 Archipelago 中也显示其他玩家的物品）。按 **T** 键隐藏或显示。
- **游戏过程中**：略微透明的物品表，显示钥匙、谜题物品和武器（彩色：已获得；暗色：尚未获得），下方是你所在房间的小平面图，标出你和剩余物品。
  内容、位置（左、右，或自由放置后锁定；房间平面图可单独放置）、大小和透明度均可调整，也可分别关闭；按 **T** 键可同时隐藏或显示两者。
- **消息**：显示哪些、完整句子或简短形式、地点、图标、持续时间、大小、位置。
- **房间名称**：显示在右上角（默认关闭）。

灵感来自 [PopTracker](https://github.com/black-sliver/PopTracker) 和[带注释的地图模组](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/270)。
没有使用它们的代码、图片或数据：全部内容均为本项目编写。

### 兼容性

- **BhdTool**：兼容（它使用 `dinput8.dll`，随机器使用 `xinput1_4.dll`）。
- **其他安装 `xinput1_4.dll` 的模组**：不兼容。应用会检测到它，并且绝不会改动它。

## 推荐模组

### RESCALE 2.0

[RESCALE 2.0](https://www.nexusmods.com/residentevilbiohazardhdremaster/mods/102)（Arcturium）修复了游戏全部 2500 张
背景，也就是角色行走其中的预渲染场景：在游戏原始分辨率下细节更丰富、画面更干净。安装：把它的 `nativePC` 文件夹复制到
游戏文件夹并覆盖文件。

## 协助项目

所有难度的物品都已记录完毕；部分难度的**敌人**仍待记录（这些难度的随机敌人为临时版本）。任何人都可以通过游玩来帮忙：

1. 更新 DLL 并删除已安装的种子（**主页**），然后勾选 **记录模式**（**协助项目** 页面）。物品、敌人和门会同时记录。
2. 开始新游戏：在已进行的存档中，会缺少已拾取的物品和已击杀的敌人。
3. 走遍所有房间。进入后先等约 2 秒再拾取或开枪，然后正常游玩。
4. 之后再回到去过的房间：敌人会随剧情变化（例如，击败植物42后会出现猎杀者）。
5. 打开日志（**打开日志** 按钮），附在一个
   [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues) 中，并注明角色和难度。

**小提示：[BhdTool](https://github.com/eleval/BhdTool) 能节省大量时间**（直接跳到任意房间；用 **F5** 打开菜单）。

## 报告问题

创建一个 [issue](https://github.com/Michiy0/Resident-Evil-HD-Remaster-Randomizer/issues)，附上 `randomizer_journal.txt`
（**打开日志** 按钮），并写明种子、选项、平台以及发生了什么。

## 开发者

请参阅[英文版](README.en.md#for-developers)（工作原理、仓库内容、构建方法）。

## 致谢

- **作者**：**Jojo / Michiyo**（Delage Jordan）— [GitHub 主页](https://github.com/Michiy0)
- 🏅 **核心测试玩家**：**Nefer**（Quentin B）— “FAIBLE” · 测试游玩及大部分物品记录 · 吉尔非常简单和普通难度、克里斯普通难度的完整记录 · 协助记录敌人 · 提出许多功能创意和应用设计建议
- 🏅 **核心测试玩家**：**Nico**（De Oliveira Gomes Nicolas）— “Number One Chris Fan” 👊 · 克里斯和吉尔专家难度的完整记录 · 协助记录敌人 · 提出许多功能创意和应用设计建议 · 克里斯用火箭筒射击圣诞雪橇的创意
- **测试与物品记录**：**Arver**（Arnaud L.）— “J'ai pas la Ref” - StanX25 · 克里斯非常简单难度和吉尔简单难度的完整记录
- **标志**：**Bana Tarbiflette** · 万圣节主题舞者的创意 · Archipelago 调试
- **[BhdTool](https://github.com/eleval/BhdTool)**（eleval，GPLv3）：房间名称与连接、*便利设置*标签页中的跳过开门动画，对记录工作帮助很大。研究所电梯音效的修正来自 FluffyQuack 的 Door Skip 模组。
- **[Archipelago](https://archipelago.gg)**：可进行多世界游戏的跨游戏随机器。**ARCtool**（FluffyQuack）帮助我们研究了游戏档案。
- 灵感来自社区随机器（BioRand、Benn Powell 的旧版随机器）。Benn Powell 的物品数据已与我们的记录对照。 感谢他：欢迎在 Steam 上了解他的游戏 [DeadOS](https://store.steampowered.com/app/1590850/DeadOS/)。

## 许可证

GPLv3 — 见 [LICENSE](../LICENSE)。

你可以自由使用、修改和分享本项目。但任何副本或修改版都必须保留作者署名（**Jojo / Michiyo** 及贡献者）和指向本页面的链接：见 [NOTICE](../NOTICE)。
