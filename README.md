# NDI Key Mouse Overlay

键盘/鼠标按键可视化 Overlay 服务，用于 TriCaster、OBS、Companion 等直播/导播场景。  
在运行游戏或操作软件的 Windows 电脑上采集物理键鼠输入，通过 Web 页面实时显示按键高亮。

## 功能

- 监听 WASD、Shift、Space 及鼠标左右键
- 原生 WASD 十字布局 + 鼠标轮廓
- WebSocket 实时推送按键状态
- 页面内可调缩放比例、背景透明度
- 支持打包为独立 exe 与一键安装包
- 默认端口 **8765**（避免与 Companion 默认 8000 冲突）

## 快速开始

### 方式一：Python 运行

```powershell
cd NDI-Key-Mouse-GitHub
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python ndi_key_mouse.py
```

浏览器打开：`http://127.0.0.1:8765/`

### 方式二：打包 exe

```powershell
build.bat
package-release.bat
```

生成文件：

- `dist\NDI-Key-Mouse.exe` — 便携版
- `release\NDI-Key-Mouse-Setup.zip` — 一键安装包

## TriCaster 接入

| 场景 | URL |
|------|-----|
| 同机 | `http://127.0.0.1:8765/` |
| 异机 | `http://运行程序的电脑IP:8765/` |

在 TriCaster 中添加 **Web Browser / HTML5 Input**，填入上述地址即可。

## 页面设置

- 左上角 **⚙ 设置**：调整缩放、背景透明度
- **隐藏设置栏**：开播前隐藏 UI 控件
- 恢复设置：`http://127.0.0.1:8765/?settings=1`

## 注意事项

- 按键无反应时，请以**管理员身份**运行
- 服务运行期间请保持命令行窗口开启
- Companion 使用 8000 端口，请勿与本服务混用同一地址

## 系统要求

- Windows 10 / 11（64 位）
- Python 3.10+（源码运行）或直接使用 exe

## 项目结构

```
├── ndi_key_mouse.py      # 主程序
├── requirements.txt      # Python 依赖
├── start.bat             # 本地启动
├── build.bat             # 打包 exe
├── package-release.bat   # 生成安装 zip
└── installer/            # 一键安装脚本
    ├── 一键安装.bat
    ├── 卸载.bat
    └── 使用说明.txt
```

## License

MIT
