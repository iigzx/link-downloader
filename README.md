# Sparkdrop

链接解析下载器（[MoyerZhang-Claude/link-downloader](https://github.com/MoyerZhang-Claude/link-downloader)）的个人修改版。

名字取自图标的设计名「星芒落点」（Spark Drop）：一枚放射的星芒，最下面那道伸长成下载箭头，落在一条横线上。
图标沿用上游原创设计（陶土橙 `#d97757` + 象牙白），与 Anthropic 无任何官方关系。

## 快速开始

- **只要成品**：Actions 页面选最新一次成功构建 → 底部 Artifacts 下载
- **要改代码**：先读 [AGENTS.md](AGENTS.md)（fork 特有规则 + 踩过的坑），再看上游 [开发说明](使用文档/开发说明.md)
- **跟进上游**：`git fetch upstream && git rebase upstream/main`（详见 AGENTS.md）

上游 README、使用条款与免责声明见[原仓库](https://github.com/MoyerZhang-Claude/link-downloader)。
代码许可仍为 [GPL-3.0](LICENSE)。

## 修改点

基于上游 **2.9.0**。

### 1. 改名 Sparkdrop

| 项 | 原值 | 现值 |
|---|---|---|
| 应用显示名 | 链接解析下载器 | Sparkdrop |
| 程序文件名 | LinkDownloader.exe | Sparkdrop.exe |
| 数据目录 | `%APPDATA%\VideoDownloader` | `%APPDATA%\Sparkdrop` |
| AppUserModelID | VideoDownloader.App | Sparkdrop.App |
| 安卓下载文件夹 | 下载/链接解析下载器 | 下载/Sparkdrop |
| 安卓桌面名 | 链接解析下载器 | Sparkdrop |

**包名 `com.videodl.app` 不改**：改了就不能覆盖升级，必须卸载重装。

**数据目录会自动迁移**：首次启动时若 `%APPDATA%\Sparkdrop` 为空，把旧 `%APPDATA%\VideoDownloader`
整份复制过来（`app/config.py` 的 `_migrate_from_old_name()`）。旧目录保留不删，自己决定何时清理。

**安卓下载文件夹不迁移**：旧文件还在 `下载/链接解析下载器`，手动搬。

### 2. 禁用分类

设置 → 下载 → 保存位置 → 「禁用分类」开关（上游没有这个功能）。

打开后所有文件平铺在同一个文件夹，不建「字幕」「弹幕数据」「网盘」「BT 种子」「Telegram」子文件夹。默认关闭。

- `Storage.flat()` / `setFlat()`：存在 settings 的 `save_flat`
- `saveExtra()` / `saveToPictures()`：禁用分类时忽略子文件夹
- `Storage.panDir()` / `torrentDir()` / `tgDir()`：网盘链路也不建子文件夹
- `MainViewModel.saveFlat` + `toggleSaveFlat()`

同一页还有一个独立开关「网盘分享里的子文件夹也平铺」（`save_pan_flat`，默认关）：

- 开着时 `addShareTasks` 传 `flat: true`，Go 的 `AddShareTasksFlat` 不再调 `localDir(saveDir, f.Path)`，
  分享里所有层级的文件直接放进 saveDir（重名由队列的 `UniquePath` 改成「名字 (1).ext」）
- 电脑版不传 `flat`，保持上游的按目录结构保存
- `Storage.panFlat()` / `setPanFlat()`、`MainViewModel.panFlat` + `togglePanFlat()`

### 3. 网盘 / 磁力 / Telegram 跟随保存位置

上游的「保存位置」用 SAF（`content://`），而网盘引擎是 Go 写的、只会按绝对路径写文件，所以上游的网盘文件固定在 `下载/Sparkdrop`。

本 fork 的处理（`Storage.panBase()`）：

- 有「所有文件访问权限」（`MANAGE_EXTERNAL_STORAGE`）时，网盘 / 磁力 / Telegram 跟着「保存位置」走：
  `下载`、`影片`、`自己选文件夹`（用 `DocumentsContract.getTreeDocumentId` 还原成路径）都行
- 没授权时自动退回 `下载/Sparkdrop`，不报错；设置 → 下载 → 保存位置 里有一行引导去系统设置开权限
- 视频链路仍然用上游的 SAF 实现，不动

| 链路 | 位置 |
|---|---|
| 视频 / 图文 / 字幕 | 上游 SAF（`Storage.saveMedia` / `saveExtra` / `saveToPictures`） |
| 网盘 | `<保存位置>/网盘/<网盘名>/…`（`PanModel.saveDir`） |
| 磁力 / 种子 | `<保存位置>/BT 种子/<种子名>/`（一层文件夹保留，多文件无法平铺） |
| Telegram | `<保存位置>/Telegram/<频道名>/`（同上） |
| 禁用分类时 | 三者都直接放 `<保存位置>`（保留种子名 / 频道名那层） |

### 4. 新增文件

`.github/workflows/build-android.yml` —— 只构建安卓 APK

## 保持不变

- **包名** `com.videodl.app`
- **安装器 AppId** GUID（升级安装靠它认出是同一个软件）
- **更新检查** 仍查上游 `MoyerZhang-Claude/link-downloader` 的 Release
- **图标** 沿用上游「星芒落点」

## 跟进上游

```bash
git fetch upstream
git rebase upstream/main
```

冲突主要在 `Storage.kt`、`MainViewModel.kt`、`MainActivity.kt`、`app/config.py`、`installer.iss`。

## CI 说明

- JDK 21、Python 3.13（Chaquopy）、Go（版本跟 `pan/go.mod`）、NDK 28.2（跟 `android/app/build.gradle.kts` 的 `ndkVersion`，workflow 自动读）
- SDK 装 `platforms;android-37.2`（**不是** `android-37`，新版按小版本命名）
- 不用 `android-actions/setup-android@v3`（它执行 `sdkmanager "tools"`，该包已不存在）
- 签名别名固定 `x`
- Secrets：`KEYSTORE_BASE64` / `KEYSTORE_PASSWORD` / `KEY_PASSWORD`
- 没配 `KEYSTORE_BASE64` 时自动出 debug 包
- 产物：`Sparkdrop-<版本>-android.apk`
