# WORKLOG

## 当前状态

- 版本 **2.9.0**，基线 `upstream/main` = `fa17df1`（2.9.0 发布提交）
- 功能：① 改名 Sparkdrop ② 禁用分类（上游没有）③ 网盘/磁力/Telegram 跟随保存位置（MANAGE_EXTERNAL_STORAGE，上游没有）④ 分享内平铺 `save_pan_flat` ⑤ 两个 Actions 出包 workflow
- 2.9.0 是上游大重构：`MainActivity` 拆成 `SettingsUi/HomeUi/HistoryUi/TasksUi` 等，设置的代码搬进 `SettingsModel.kt`，`android_bridge.py` 拆成 `bridge_*.py`；fork 的设置在 `SettingsModel.kt` + `SettingsUi.kt` 里
- 已验证（`6357777`）：授权「所有文件访问」后网盘文件落到自定义目录，两个开关都开时分享内层也平铺（实测 `MT2/mcp/2.mp3`，无 `Y-鱼肉/`、无 `网盘/`）
- 已验证（2.9.0，用户实测成功）：安卓版装机后三个开关（所有文件访问 / 禁用分类 / 网盘分享里的子文件夹也平铺）都在
- CI（2.9.0 合并后，`abedc7e`）：检查 全绿（Windows / 安卓编译+单元测试 / Go ×2 / Linux）；Actions 构建安卓版出 `Sparkdrop-2.9.0-android.apk`
- 发布：tag `v2.9.0` + GitHub Release（只发安卓 APK；正文写 fork 的修改点）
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
| 2.9.0 | AndroidManifest.xml / MainActivity.kt / MainViewModel.kt / PanEngine.kt / PanModel.kt / Storage.kt / TgModel.kt / android_bridge.py / app/__init__.py / help_guide.py / installer.iss / pan main.go / core.go / core_test.go / make_portable_zip.py / 新手帮助.md / 打包.bat | 上游大重构（151 提交、283 文件）：设置搬到 `SettingsModel.kt` + `SettingsUi.kt`，`android_bridge.py` 拆成 `bridge_*.py`，测试换成 `tools/offline/*`。用 `git merge --squash` 一次性解冲突，不逐个 rebase |
