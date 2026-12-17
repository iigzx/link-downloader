# WORKLOG

## 当前状态

- 版本 **2.8.1**，基线 `upstream/main` = `55027f1`（2.8.1 发布提交）
- 相对上游：**13 个代码/文案文件 + 2 个 workflow + 4 个文档**，代码改动约 180 行
- 功能：① 改名 Sparkdrop ② 禁用分类（上游没有）③ 网盘/磁力/Telegram 跟随保存位置（MANAGE_EXTERNAL_STORAGE，上游没有）④ 两个 Actions 出包 workflow
- 本机 Python 回归：`tools/test_core_offline.py` 261 passed（34 skipped）
- 已验证：安卓 APK 装机正常（改名、保存位置选 `MT2/mcp`、禁用分类平铺）；Windows 安装包装机正常
- 已验证（`6357777`）：授权「所有文件访问」后网盘文件落到自定义目录，两个开关都开时分享内层也平铺（实测 `MT2/mcp/2.mp3`，无 `Y-鱼肉/`、无 `网盘/`）
- 上游发新版时按 `AGENTS.md` 的 rebase 流程跟进

## 关键决策

- 包名保持 `com.videodl.app`（改了不能覆盖升级）
- 视频链路用**上游的 SAF 实现**（2.8.0 起上游自带）；网盘链路用 **MANAGE_EXTERNAL_STORAGE 绝对路径**（Go 引擎只认路径，SAF 走不通）
- 「所有文件访问」是**可选**的：没授权就退回「下载/Sparkdrop」，不报错；设置页有一行引导
- 禁用分类对网盘也生效：不开时 `网盘/<网盘名>`、`BT 种子/<种子名>`、`Telegram/<频道名>`；开着时全部平铺在保存位置
- 「网盘分享里的子文件夹也平铺」（`save_pan_flat`，独立开关、默认关）：开着时 `addShareTasks` 传 `flat: true`，Go `AddShareTasksFlat` 不调 `localDir`
- BT 种子 / Telegram 的一层文件夹（种子名、频道名）保留，无法平铺（多文件会重名）
- 更新检查仍查上游 Release（`app_update.py` 的 `REPO` 与 `_ASSET` 正则不动）
- 图标沿用上游「星芒落点」（Sparkdrop 这名字就是从它来的）

## rebase 记录

| 上游版本 | 冲突文件 | 备注 |
|---|---|---|
| 2.8.0 | Storage.kt / MainActivity.kt / MainViewModel.kt / DownloadRepo.kt / DownloadService.kt / AndroidManifest.xml / app/__init__.py / build.gradle.kts | 上游自己实现了保存位置，我们的实现整体丢弃 |
| 2.8.1 | README.md / app/__init__.py / AndroidManifest.xml / MainActivity.kt / help_guide.py / 新手帮助.md | 上游新增 `AppUpdate.kt`（更新窗口抽出来），改名要补上 |
