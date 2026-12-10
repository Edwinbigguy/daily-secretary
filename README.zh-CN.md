<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner.svg" alt="Daily Secretary —— 让 agent 在 Excel 里记账" width="100%">
</picture>

# Daily Secretary

**一个只记账、不画饼的 agent 技能。**

让 AI 排个日程，四秒钟就有一份漂亮的计划。然后一天过去，计划变成 fiction（虚构），第二天又从零开始——因为没有任何地方记下「实际发生了什么」。

Daily Secretary 写进一个 Excel：一天一格、一周一格、长线事项一行。三个符号记录真实结果。第二天的安排，从这份记录里长出来，不从良好的意愿里长出来。

```
2026-12-14  周一   MTG-9:30 供应商沟通;[x] 寄发票;[~] 修 Q3 报表
2026-12-15  周二   [x] 修 Q3 报表;催供应商回复
```
## 一句话区别

| | 计划器 | 账本 |
| --- | --- | --- |
| 产出 | 一份安排 | 安排 **加上** 结果 |
| 第二天从哪开始 | 空白页 | 昨天剩下的 |
| 拖着的活 | 悄悄消失 | 留下 `[~]`，看得见 |
| 真相归谁 | 工具 | 文件 |

计划器只能写。这个是可读可写。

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
  <source media="(prefers-color-scheme: dark)" srcset="assets/move-vs-defer-dark.svg">
  <img src="assets/move-vs-defer.svg" alt="挪走删掉原条目；顺延保留原条目并标 [~]" width="100%">
</picture>

## 为什么是 Excel

不是怀旧，是它同时满足四个约束：

- **人人都有。** Excel、Sheets、Numbers、WPS、飞书表格。不用注册、不用 API key、不用授权连接器。
- **格子就是原子单位。** 一格一次提交、一次读回校验。用数据库更干净，但早上八点在手机上没法用。
- **人随时能接管。** 不用 agent 了，打开文件接着写。账本不被工具绑架。
- **可以 diff。** 每次改动都是可版本化的文本，不是锁在某家产品里的状态。

## 三步开始

1. **复制工作簿**：[`assets/daily-secretary-ledger.xlsx`](assets/daily-secretary-ledger.xlsx)，已预建 20 周，空白，带 `Setup` 和 `How to use` 两个说明页。
2. **装技能**（见下），把文件路径告诉它。
3. **正常说话。**

```
安排下今天。
Q3 报表做完了。供应商还没回，那件挪到明天。
给「供应商对接」立个项，下一步是先把测试计划发过去。
盘下今天到底干成什么样了。
```

## 安装

通过 [skills.sh](https://skills.sh)：

```bash
npx skills add Edwinbigguy/daily-secretary
```

手动：把仓库 clone 到你所用客户端读取技能的那个目录，`SKILL.md` 保持在文件夹根部。**文件夹名必须是 `daily-secretary`**——技能 `name` 字段要和目录名一致。

客户端跑不了 Python 也能用：技能会退回到用客户端自带的表格工具，按同样的「读—核—写」规矩操作。装了 Python 和 `openpyxl` 只是让写入更安全。

## 它拒绝做的事

规矩本身就是产品。以下是有意为之的拒绝：

- **不会把一天填满来显得忙。** 六小时是上限，不是指标。活少就直说今天松。
- **不会为了塞得下而自己挪走一件。** 超了就说超多少，问挤掉哪件。
- **不会编时间、编时长、编截止日。** 会议没说多久就按 1 小时算，并说明这是估的。
- **不会给你没说要的项目建行。** 「帮我跟一下」是写日程，不是立项目。
- **不会悄悄重写一格。** 每次写入都重读、只切一条、整格写回，然后重新打开文件比对——别的条目动了一个字，就拒绝保存。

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

## License

MIT。用、fork、卖、改名，都行。
