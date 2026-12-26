# ERROR 67 · 无人认领的电脑 · 余电

一个离线运行的模拟恐怖（analog horror）游戏：2004 年的冬夜，一台无人认领的旧电脑，一份不该被恢复的记录。

- **代码开源**：本作本体代码与 Android 封装采用 [WTFPL v2](LICENSE)。嵌入的影像/视频素材版权归原权利人，**不随代码开源**。
- 浏览器试玩：<https://1mamissi.github.io/ERROR67/>
- Android 安装包：见 [Releases](https://github.com/1mamissi/ERROR67/releases)
- 游戏源文件：[`assets/index.html`](assets/index.html)（单文件 HTML/CSS/JS，不需要构建）
- 版本：**Fusion R2 / 余电**

## 内容

游戏由 **SID BLACK** 负责故事与策划、**ChatGPT** 负责程序与交互，部分影像彩蛋由 SID 提供。  
全部剧情、人物、机构与事件均为虚构；档案与命令只存在于游戏里，浏览器本地存储只保存本作进度。

## Android 封装

这个仓库也是游戏的 Android WebView 外壳，方便离线安装。

- 包名：`com.sidblack.error67`
- 应用名：ERROR 67
- 版本：Fusion R2（versionCode 2）
- 最低 Android：6.0（API 23）
- 目标 Android：14（API 34）
- **强制横屏**：`android:screenOrientation="sensorLandscape"`
- 沉浸式全屏；返回键会先发送 Escape 关闭游戏内菜单或窗口，再退出
- 应用不需要联网，也不申请网络权限；HTML、样式、脚本、视频全部打包进 `assets/index.html`

### 构建

```bash
python3 tools/make_icons.py
./build.sh
```

产物在 `dist/ERROR67-Fusion-R2.apk`。构建脚本用 `aapt2`、`javac`、`d8`、`zipalign`、`apksigner` 手动打包，不依赖 Gradle。  
`keystore/` 不提交到仓库；脚本在没有私钥时会生成一个本地测试签名，正式发布请使用你自己的 keystore。

## 许可

**本体代码、HTML/CSS/JS 与 Android 封装：WTFPL v2**（[LICENSE](LICENSE)）——你他妈想干嘛就干嘛。

**影像/视频素材不在开源范围内**：游戏内嵌入的彩蛋视频及影像素材版权归原权利人，不适用 WTFPL v2。游戏结尾字幕也写明了「本体代码 WTFPL v2 / 视频版权归原权利人」。
