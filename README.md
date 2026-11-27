# 激战 2 插件简体中文语言包

适用于 arcdps 和 Killproof.me。[下载最新版 ZIP](https://raw.githubusercontent.com/ezgame-cc/ezgame-cc-gw2-addons-chinese-translation/refs/heads/master/dist/ezgame-arcdps-zh-CN.zip)，也可在 [dist/addons/arcdps/](dist/addons/arcdps/) 下载单独的语言文件。

1. 退出游戏。有自定义语言文件时，先备份 `addons/arcdps` 下的对应文件。
2. 解压 ZIP，把 `addons` 文件夹合并到《激战 2》安装目录。
3. 启动游戏。已安装 Killproof.me 的玩家，在插件语言设置中选择“简体中文(EzGame)”。

如果界面出现方框，在 `addons/arcdps` 放入支持中文的 TTF 字体，命名为 `arcdps_font.ttf`，然后重启游戏。

Boon Table 译稿随源码公开，待确认 `arcdps_table_lang.ini` 在实际插件版本中的加载方式后再打包。

## 从源码构建

使用 Python 3.10 或以上运行 `python -X utf8 scripts/build.py`，生成 `dist/ezgame-arcdps-zh-CN.zip`。译文在 `translations/`，上游模板在 `upstream/`，扩展许可在 `licenses/`。

上游项目：[arcdps](https://www.deltaconnected.com/arcdps/translations/)、[Killproof.me](https://github.com/knoxfighter/arcdps-killproof.me-plugin)、[Boon Table](https://github.com/knoxfighter/GW2-ArcDPS-Boon-Table)。
