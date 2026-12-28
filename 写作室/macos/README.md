# 写作室 · macOS 源码版

解压完整文件夹，双击 **Launch.command**。服务启动后会在默认浏览器打开写作室。保留终端窗口，结束时先等任务结束或暂停，再按 Ctrl+C。不要单独拷出启动器。

**Mac 适配仍需实机验证。** 当前交付采用本地 Python 服务和浏览器界面，附带可选的 AppKit 悬浮窗源码。没有提供签名公证的独立 .app 安装包。建议先备份已有书库。

## 快速开始

- 写作室需要现成的 Python 3.11 或更高版本，包含 SQLite。浏览器可直接编辑、逐段修改、批注与玩三款小游戏。只用网页时不需要 Swift 工具链。
- 在已打开的终端进入解压后的项目根目录，可以运行下方命令。若解压工具没有保留启动器可执行权限，用第一条命令启动即可。无须更改系统安全设置。
- 启动器在现有 PATH 外也会查找常用的 Homebrew、个人 CLI 目录和 Codex.app 资源目录。它不会下载工具、替用户登录或自动调用模型。

~~~sh
/bin/sh macos/Launch.command
/bin/sh macos/Launch.command --check
/bin/sh macos/Launch.command --check-native
~~~

第二条检查 Python、SQLite、关键资源、CLI 路径和 Swift 编译器。第三条在临时目录编译 AppKit 小程序并解码动画素材，随后退出，不会启动写作任务。两条检查均不写入正式书库。检测到 CLI 文件并不能证明登录有效、模型可用或有余额。

## 由部署助手选定语言

部署时由当前助手提供用户使用的界面语言和对应宿主。语言可选 zh、en、ja，亦可由 XINGJIAN_LANGUAGE 提供。以下命令只运行与当前助手相符的一条。

~~~sh
/bin/sh macos/Launch.command --deploy codex --language zh
/bin/sh macos/Launch.command --deploy claude --language en
/bin/sh macos/Launch.command --deploy antigravity --language ja
~~~

如果对话明确使用其他界面语言，替换最后一个参数即可。Ollama 需要额外传入 --model 和已安装的准确模型名。也可在写作室「本机部署」里检测并选择当前宿主。Codex、Claude、反重力分别需要可调用的 codex、claude、agy 命令和可用的授权。没有明确指定宿主时，启动器会检查部署会话标记、已保存设置和本机可用的 CLI。界面语言的手动选择由写作室保留，详情见 [使用说明](../使用说明.md)。

## 桌宠与游戏

在本机默认地址 [打开写作室](http://127.0.0.1:18746/)。右键网页人物，选「玩一会儿」。配对手机长按人物使用网页游戏。游戏与写作任务分开执行，不提交作品。

如果电脑已有 Xcode 或 Command Line Tools，且 Swift 编译器和 macOS SDK 可用，点击「移到桌面」会按需编译并启动透明悬浮窗。第一次需要等片刻。没有可用的工具链时继续使用网页桌宠。默认端口以外的调试服务不会启动悬浮窗。

- 鼠标拖动换位置，轻点打招呼。右键、Control 点按或菜单栏的星号可选动作、缩放、锁定位置、暂停和找回桌宠。
- 角色随部署变化。它接收当前任务的读写状态、语言、完成状态、显示开关等少量信息。主服务结束时悬浮窗退出。
- 选「玩一会儿 · 网页」会收起独立桌宠，打开同一服务的网页游戏选择页。玩完可点「移到桌面」再打开。原生小游戏、星章册、灵感签、Windows 的桌面掀角效果和后台反重力钩子仍为 Windows 版功能。
- 菜单使用系统原生样式。macOS 的动作衔接、菜单、缩放、多屏拖动和性能仍待真机验证。

## 存储与边界

新书库默认位于 ~/Library/Application Support/WritingRoom。已存在的项目 data/books.db 会继续使用，显式设置 XINGJIAN_DATA 时以该路径为准。使用新书库时可在「本地书库」手动查找稿件。手机连接和模型调用仍需 Mac 服务运行。Mac 局域网发现、Safari、实际宿主调用及外部 Skill 联动均未在本机验证。

开发验收可执行 python3 -B tests/mac_support.py，安装了测试用 Playwright 和 Edge 的机器可加 --web。自动化验收用临时书库并替换原生渲染进程，只验证启动选择、进程管道、读写状态和网页交接。

## Quick start

Unzip the entire folder. Launch **Launch.command** with Python 3.11+ and SQLite available. Keep Terminal open. To choose a deployment explicitly, run one command above with the matching host and --language en. The optional desktop companion needs a working Swift compiler and the macOS SDK. Mac hardware testing is pending.

## クイックスタート

フォルダー全体を展開し、Python 3.11 以降と SQLite が利用できる環境で **Launch.command** を開きます。使用中はターミナルを開いたままにしてください。日本語表示には起動時に --language ja を指定します。フローティング表示には Swift コンパイラと macOS SDK が必要です。Mac 実機での検証は未完了です。
