# 译文维护

- 修改 `translations/`，运行 `python -X utf8 scripts/build.py`，检查缺键、格式变量、英文大小写和半角标点。
- 保留 `@1`、`%s`、`{}`、`##` 等格式变量和界面标识。译文使用 ASCII 半角标点。保留的英文逐项沿用原文大小写及单复数，包括 Buffs、buffs、Buff、buff、Arc、arc、MBs、/s、s/s、esc、wvw、wiki、imgui、CTRL、ESC。boon 译为增益。
- Chat Stats = 个人统计，Chat Skills = 个人技能，Mir = 蜃楼，glance = 偏斜，crit = 暴击，min = 最低，avg = 平均，max = 最高。Rigorous Certainty = 严格定式，Sticking Together = 团结一心。
- 职业与专精的独立标签使用二字简称。基础职业为守护、战士、工程、游侠、盗贼、元素、幻术、死灵、魂武。物品或技能专名按语境处理。移动和点击窗口的组合键提示用 Alt+Shift。
- 语言文件保留 F/P/R。指标窗口格式由 `arcdps.ini` 单独配置。
- Boon Table 只发布译稿。目标文件名是 `arcdps_table_lang.ini`，打包前须确认实际插件版本能加载。
- 国服术语参考 `ezgame-editor/Strings` 的中英文原文和 ezgame-cc，结合语境核对。
- 修改游戏目录须经用户授权。游戏内显示单独验收，不终止游戏进程。
