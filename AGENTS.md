# AGENTS.md — Sparkdrop

> 上游 [MoyerZhang-Claude/link-downloader](https://github.com/MoyerZhang-Claude/link-downloader) 的个人 fork。
> 开工先读本文件；上游的通用说明在 `使用文档/开发说明.md`（目录结构、测试、打包、Telegram 凭据都在那儿）。

## 红线

- **包名 `com.videodl.app` 不改**：改了就不能覆盖升级，必须卸载重装。
- **安装器 `AppId` GUID 不改**（`installer.iss:25`）：升级安装靠它认出是同一个软件。
- **`app_update.py` 的 `REPO` 与 `_ASSET` 正则不改**：那是匹配**上游** Release 的，改了检查更新就失效。
- **`app/config.py:86` 的 `'dist', '链接解析下载器'` 不改**：那是探测旧版程序文件夹用的。
- **`installer.iss` 必须保留 UTF-8 BOM**：Inno Setup 靠它判断脚本编码，去掉后中文注释会乱码。
- 源码统一 UTF-8。`.bat` 无 BOM + `chcp 65001`（上游写法，别改）。

## 改名清单

改名字时这 12 处必须同步，漏一处就会出现新旧混用：

| 文件 | 位置 | 现值 |
|---|---|---|
| `app/__init__.py` | `APP_NAME` | `'Sparkdrop'` |
| `app/config.py` | `data_root()` 返回值、`DEFAULT_DOWNLOAD_DIR` | `'Sparkdrop'` |
| `app/config.py` | `OLD_DATA`（迁移源，**保持旧名**） | `'VideoDownloader'` |
| `app/gui.py` | `APP_ID` | `'Sparkdrop.App'` |
| `app/single_instance.py` | `default_name()` 的 `base` 与 `standard` | `'Sparkdrop.App'` / `'Sparkdrop'` |
| `android/.../AndroidManifest.xml` | `android:label` | `"Sparkdrop"` |
| `android/.../Storage.kt` | `FOLDER` | `"Sparkdrop"` |
| `android/settings.gradle.kts` | `rootProject.name` | `"Sparkdrop"` |
| `installer.iss` | `AppName` / `AppExe` / `SrcDir` / `AppUserModelID` / `OutputBaseFilename` | Sparkdrop 系列 |
| `build.spec` | `EXE(name=)` 与 `COLLECT(name=)` | `'Sparkdrop'` |
| `tools/make_portable_zip.py` | `FOLDER_NAME` / `EXE_NAME` / `OLD_EXE_NAME` | 见下方坑 1 |
| `打包.bat` | `OUT` 变量、完成提示 | `dist\Sparkdrop` |

其余是注释和用户可见文案，`grep -rn '链接解析下载器\|LinkDownloader\|VideoDownloader'` 逐个确认。

## 三个踩过的坑

1. **`OLD_EXE_NAME` 不能写成 `FOLDER_NAME + '.exe'`**
   改名后那正好等于 `EXE_NAME`，旧文件检查会误判成「程序文件夹里还有旧的 Sparkdrop.exe」，打包直接失败。
   已写死 `'链接解析下载器.exe'`。

2. **`MainViewModel(app: Application)` 的 `app` 不带 `val`，不是成员属性**
   属性初始化器（`val x = app.foo()`）和 `init` 块里可见，**方法体里不可见**。
   方法里要用就写 `getApplication()`。踩过两次（`saveRootBlocked`、`toggleSaveFlat`）。

3. **`fun setXxx()` 与 `var xxx` 自动生成的 setter 签名冲突**
   `fun setSaveRoot(String)` + `var saveRoot` → `Platform declaration clash: setSaveRoot(Ljava/lang/String;)V`。
   函数名改用 `changeSaveRoot()`。

## 跟进上游

```bash
git fetch upstream
git branch backup-before-<版本>        # 先备份
git rebase upstream/main
# 解冲突，常见冲突文件：Storage.kt / MainViewModel.kt / MainActivity.kt / app/config.py / installer.iss
git push origin main --force-with-lease   # rebase 改写历史，必须 force，用 --force-with-lease 别用 --force
```

- 解决冲突的原则：**上游有的功能一律用上游的**。2.8.0 上游自己实现了「保存位置」（SAF），
  我们的旧实现（MANAGE_EXTERNAL_STORAGE 直写）已整体丢弃，只保留上游没有的「禁用分类」。
- **例外（2.8.1 之后）：网盘 / 磁力 / Telegram 跟随保存位置。** 那些文件由 Go 引擎按绝对路径写，
  SAF 的 `content://` 用不了，所以 `Storage.panBase()` 用 `MANAGE_EXTERNAL_STORAGE` 拿真实路径；
  没权限时自动退回「下载/Sparkdrop」（不是崩，不是写失败）。改 `PanEngine.downloadRoot` / `PanModel.saveDir` /
  `TgModel.root` 时都从 `Storage.panDir / torrentDir / tgDir` 取，别写死路径。
- **分享内部平铺走 Go 参数**：`addShareTasks` 的 `flat`（默认 false），只有安卓传 `Storage.panFlat(app)`。
  Go 侧签名是 `AddShareTasksFlat(..., flat bool)`，旧的 `AddShareTasks` 转调 `false` 保持电脑版行为和测试不变。
- **上游新建的文件也要改名**：2.8.1 新建了 `AppUpdate.kt`（更新窗口从 MainActivity 抽出来），
  rebase 后必须搜一遍新文件里的旧名字，否则更新窗口会显示旧名。
  特别注意 `AppUpdate.kt` 的 `clean()` 里有个匹配**本地缓存安装包**的正则，
  要跟着我们的产物名改成 `Sparkdrop-`，否则旧安装包清理失效。
- 改完跑 `python3 tools/gen_help.py`（`help_guide.py` 改了必须重新生成 `使用文档/新手帮助.md`，
  否则 `test_core_offline.py` 的 `test_doc_is_in_sync` 会失败）。

### 2.9.0 之后代码在哪

- 设置相关的代码搬进了新文件：状态和操作在 `SettingsModel.kt`（`SettingsModel` 类，`vm.prefs` /
  `vm.getApplication()` / `vm.toast()` 都从 `vm` 取），界面在 `SettingsUi.kt`（`SaveLocationRows` 等）。
  `MainViewModel` 只留 `var saveLocation by settingsModel::saveLocation` 这类委托。
- fork 的 `saveFlat` / `panFlat` / `allFileAccess` 都在 `SettingsModel.kt`，`MainViewModel` 里是委托 +
  `toggleSaveFlat` / `togglePanFlat` / `openAllFileAccess` 转发。
- `SettingsModel.kt` 里的 `var saveFlat` **不能写 `private set`**（会和 `MainViewModel` 的 `by settingsModel::saveFlat` 委托冲突）。
- `android_bridge.py` 已拆成 `bridge_*.py`（`bridge_js.py` 的 `BUG_REPORT_LOCATION` 也要改 Sparkdrop）。
- `pan/protocol.json` 的 `addShareTasks` 有 `flat` 字段；`tools/test_consistency.py` 的 `OPTIONAL`
  里写了 `('addShareTasks', 'flat')`（电脑版不传）。
- 打包改成 `tools/build_release.py` 一键三包（`打包.bat` 调它）；产物名在 `outputs()`，
  `setup_stamp()` 的 60 字上限按 `FOLDER_NAME` 长度算（Sparkdrop 比中文名长，写死 12 位会超）。
- 上游 2.9.0 一次大重构（151 提交、283 文件）时，**逐个 rebase 不现实**：用
  `git checkout -b sync-XXX upstream/main && git merge --squash main` 一次性解冲突，再提交、`branch -f main`、
  `push --force-with-lease`。冲突文件 17 个，其中 `MainActivity/MainViewModel/Storage/PanEngine/PanModel/TgModel`
  要逐处重放 fork 的改动。

## 环境坑

- **沙箱（PRoot aarch64）里 `go build` 会段错误**（exit 139）。不要在沙箱编译 Go，用 Actions。
- **GitHub Windows runner 没有 `unzip`**：用 Python `zipfile` 解压。
- **Windows 控制台是 GBK**：`print` 中文会 `UnicodeEncodeError: 'charmap'`。
  已加 `tools/_utf8_console.py`（import 即切 UTF-8），workflow 里也设了 `PYTHONIOENCODING=utf-8`。
- **`platforms;android-37` 不存在**：新版 SDK 按小版本命名，要装 `platforms;android-37.2`。
  `compileSdk = 37` 必须保持，因为 Compose 1.12.1 / core-ktx 1.19.1 / coil 3.6.3 等 19 个依赖硬性要求 ≥37。
- **不要用 `android-actions/setup-android@v3`**：它内部执行 `sdkmanager "tools"`，该包已从仓库移除，直接 exit 1。
- **Inno Setup 参数在 bash 下**：`/Q` 会被 MSYS 当路径转换，要 `MSYS2_ARG_CONV_EXCL='*'`。

## 构建

| 平台 | 方式 | 产物 |
|---|---|---|
| 安卓 | Actions → 构建安卓版，或推 `v*` tag | `Sparkdrop-<版本>-android.apk` |
| 电脑 | Actions → 构建电脑版，或推 `v*` tag | `Sparkdrop-<版本>-windows-setup.exe` / `-windows.zip` |
| 本地 | `打包.bat`（需 Python 3.13 + Go + ffmpeg/ + Inno Setup 6） | 同上 |

签名 Secrets：`KEYSTORE_BASE64` / `KEYSTORE_PASSWORD` / `KEY_PASSWORD`，别名固定 `x`。
没配 `KEYSTORE_BASE64` 时自动出 debug 包。

## fork 新增文件

- `.github/workflows/build-android.yml`
- `.github/workflows/build-windows.yml`
- `tools/_utf8_console.py`
- `AGENTS.md`、`WORKLOG.md`（本文件）
