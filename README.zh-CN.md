<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-8C99A8?style=flat-square" alt="English" height="26"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-1F3864?style=flat-square" alt="中文" height="26"></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-zh-dark.svg">
  <img src="assets/banner-zh.svg" alt="Daily Secretary —— 让 agent 在 Excel 里记账" width="100%">
</picture>

# Daily Secretary

**一个 AI 秘书：把你的日程和项目，记在同一张 Excel 里，并且记得住实际发生了什么。**

## 还在手工做这些事？

- 明天干什么，还是一格一格敲进表格里？
- 项目跟到哪一步了，还是每周五自己手动改那一行？
- 上周到底干成了什么，还要往上翻一周的聊天记录才想得起来？

那你其实已经有两样最关键的东西了：**那张表**，和**每天记下去的习惯**。你缺的只是一个替你动笔的人。

这件事交给它。你说话，它写进你本来就在用的那张 Excel。不装新 app，不开账号，不用盯仪表盘。

## 为什么别的计划都不作数

AI 排一份日程，四秒钟。然后一天过去。到晚上，计划就成了 fiction（虚构），第二天又从空白页开始——因为没有任何地方记下「实际发生了什么」。

| | 计划器 | 账本 |
| --- | --- | --- |
| 产出 | 一份安排 | 安排 **加上** 结果 |
| 第二天从哪开始 | 空白页 | 昨天剩下的 |
| 拖着的活 | 悄悄消失 | 留下 `[~]`，看得见 |
| 真相归谁 | 工具 | 文件 |

计划器只能写。这个是可读可写。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo-zh-dark.svg">
  <img src="assets/demo-zh.svg" alt="左边是一段对话，右边是它改动的那两格" width="100%">
</picture>

## 你随口说，它就落笔

| 你说 | 它做什么 |
| --- | --- |
| *「安排下今天。」* | 从 `Setup` 页读工时上限（6 小时，会议算在内），把昨天没做完的捞回来，排好顺序，再写进那一格。 |
| *「Q3 报表做完了。供应商一直没回，那件挪到明天。」* | 标 `[x]`，把供应商那条挪到明天、不带符号，周一那一格照样是实话。 |
| *「给供应商对接立个项，下一步是把测试计划发过去。」* | 在跟踪页开一行：状态、下一步、截止、卡点、背景。 |
| *「上周到底干成什么样？」* | 把那一列读回来：排了五件、完成三件、两件顺延两次——产能到底去哪了。 |

没有命令要背，没有语法要学。它先读表，再动手，动完再读回来核对。

## 一周之后，回头读

```
2026-12-14  周一   会-9:30 供应商沟通;[x] 寄发票;[~] 修 Q3 报表
2026-12-15  周二   [x] 修 Q3 报表;催供应商回复
2026-12-16  周三   [~] 梳理迁移方案;[-] 董事会材料
2026-12-17  周四   [x] 梳理迁移方案;与林 1:1
2026-12-18  周五   周结;[~] 起草 Q1 目标
```

**竖着读这一列，而不是横着读。** 迁移方案花了两天，不是一天。董事会材料是主动作废的，不是忘了。周五收工时只有一件事没做完——而不是五件事都在假装进度正常。

这一读，才是全部价值。计划告诉不了你这些，待办应用不知道这些。只有账本知道。

## 三个符号，一个「没有」

| 格子里 | 意思 |
| --- | --- |
| （没有符号） | 排了，还没开始——任何新条目的默认状态 |
| `[~]` | 开了没做完——只挂在真开过工的那天 |
| `[x]` | 完成 |
| `[-]` | 作废，只有用户能决定 |

符号记的是**那一天的实际结果**。正因为这一条，账本才可信：`[~]` 没法靠「往后挪」伪造，因为挪走会把原条目删掉。

## 挪走 ≠ 顺延

这是待办类应用最常模糊的一处，也是账本值钱的地方：

| 用户说 | 动作 | 原处 | 新处 |
| --- | --- | --- | --- |
| 「改到明天」「挪到周五」 | **挪走** | 删掉 | 写一条，不带符号 |
| 「没干完，明天接着弄」 | **顺延** | 留着，标 `[~]` | 写一条，不带符号 |

挪走意味着这件事没发生；顺延意味着花了半天。两者混为一谈，记录会同时往两个方向说谎。

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/move-vs-defer-zh-dark.svg">
  <img src="assets/move-vs-defer-zh.svg" alt="挪走删掉原条目；顺延保留原条目并标 [~]" width="100%">
</picture>

## 为什么是 Excel

不是怀旧，是它同时满足四个约束：

- **人人都有。** Excel、Google Sheets、Numbers、WPS。不用注册、不用 API key、不用授权连接器。
- **格子就是原子单位。** 一格一次提交、一次读回校验。用数据库更干净，但早上八点在手机上没法用。
- **人随时能接管。** 不用 agent 了，打开文件接着写。账本不被工具绑架。
- **可以 diff。** 每次改动都是可版本化的文本，不是锁在某家产品里的状态。

## 它拒绝做的事

规矩本身就是产品。以下是有意为之的拒绝：

- **不会把一天填满来显得忙。** 六小时是上限，不是指标。活少就直说今天松。
- **不会为了塞得下而自己挪走一件。** 超了就说超多少，问挤掉哪件。
- **不会编时间、编时长、编截止日。** 会议没说多久就按 1 小时算，并说明这是估的。
- **不会给你没说要的项目建行。** 「帮我跟一下」是写日程，不是立项目。
- **不会悄悄重写一格。** 每次写入都重读、只切一条、整格写回，然后重新打开文件比对——别的条目动了一个字，就拒绝保存。

## 安装，三步

**1. 拿走工作簿。** [`assets/daily-secretary-ledger.xlsx`](assets/daily-secretary-ledger.xlsx)，已预建 20 周，空白，带 `Setup` 和 `How to use` 两个说明页。存哪都行，agent 只需要路径。

**2. 装技能。** 通过 [skills.sh](https://skills.sh)：

```bash
npx skills add Edwinbigguy/daily-secretary
```

或者手动：把仓库 clone 到你所用客户端读取技能的那个目录，`SKILL.md` 保持在文件夹根部。**文件夹名必须是 `daily-secretary`**——技能 `name` 字段要和目录名一致。

**3. 正常说话。**

```
安排下今天。
Q3 报表做完了。供应商还没回，那件挪到明天。
给「供应商对接」立个项，下一步是先把测试计划发过去。
盘下今天到底干成什么样了。
```

客户端跑不了 Python 也能用：技能会退回到用客户端自带的表格工具，按同样的「读—核—写」规矩操作。装了 Python 和 `openpyxl` 只是让写入更安全。

## 包里有什么

```
daily-secretary/
├── SKILL.md                     技能本体（英文）
├── references/
│   ├── workbook.md              表结构、格子语法、地址定位
│   ├── planning.md              工时算术、排序、特殊情况
│   ├── tracker.md               11 列各管什么、什么时候动
│   ├── writing.md               读—切—写—核 的完整协议
│   └── zh-CN.md                 中文速查
├── scripts/
│   ├── ledger.py                安全读写 CLI，把协议变成代码
│   └── make_ledger.py           生成新的工作簿
├── assets/
│   └── daily-secretary-ledger.xlsx
└── examples/
    └── a-day.md                 一次完整交互，从请求到落笔
```

```bash
python scripts/ledger.py --book ledger.xlsx show --date today
python scripts/ledger.py --book ledger.xlsx append --date today --text "修 Q3 报表"
python scripts/ledger.py --book ledger.xlsx move --from today --match "Q3" --to tomorrow
python scripts/ledger.py --book ledger.xlsx defer --from today --match "Q3" --to tomorrow
python scripts/ledger.py --book ledger.xlsx check
```

## 改成你的

所有「有主张」的参数都在 `Setup` 页：每日工时上限、下班时间、哪几天算工作日、分隔符、三个符号、允许的状态值、默认优先级。改值，别改键名，不用动代码。

## English

Full English documentation: [README.md](README.md).

## License

MIT。用、fork、卖、改名，都行。
