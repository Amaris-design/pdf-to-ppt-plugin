# PDF → PPT 转换器

<p align="center">
  <img src="https://img.shields.io/badge/python-3.8+-blue?logo=python" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/PySide6-6.5+-green" alt="PySide6">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License">
</p>

将 PDF 文件转换为 PowerPoint 演示文稿——每页 PDF 渲染为一张全屏图片幻灯片。

本项目同时提供两种使用方式：

| 方式 | 适用场景 |
|------|----------|
| **🖥️ 桌面应用** (`app.py`) | 图形界面，支持拖拽、点击选择、进度显示。**推荐日常使用** |
| **🤖 Claude Code 插件** | 在 Claude Code 中通过 `/pdf-to-ppt` 命令或自然语言调用 |

---

## 桌面应用

### 功能

- **拖拽 PDF** — 将 PDF 拖入窗口即可
- **点击选择** — 文件选择器浏览
- **一键转换** — 点击"开始转换"，自动调用转换引擎
- **进度显示** — 实时进度条
- **完成弹窗** — 转换完成后弹窗提示
- **自动输出** — PPT 默认保存到桌面 `{文件名}.pptx`
- **Mac 优先** — 原生 macOS 窗口风格

### 安装

```bash
# 1. 进入项目目录
cd pdf-to-ppt-plugin

# 2. 安装依赖
pip3 install -r requirements.txt
```

### 运行

```bash
python3 app.py
```

### 截图预览

```
┌─────────────────────────────────────────┐
│  PDF → PPT 转换器                        │
│  将 PDF 文件转换为 PowerPoint 演示文稿     │
│                                         │
│          ┌─────────────────┐            │
│          │    📂           │            │
│          │ 拖拽 PDF 到此处 │            │
│          │  [ 选择文件 ]   │            │
│          └─────────────────┘            │
│                                         │
│  📄  report.pdf                         │
│  📁  输出：~/Desktop/report.pptx         │
│                                         │
│  [           开始转换          ]         │
│                                         │
│  ████████████████░░░░░░░░  60%          │
│  正在转换…                              │
└─────────────────────────────────────────┘
```

---

## Claude Code 插件

### 安装

```bash
# 方法 A：CLI 临时加载
cd pdf-to-ppt-plugin
claude --plugin-dir .

# 方法 B：永久启用（推荐）
# 编辑 .claude/settings.local.json：
# {
#   "plugins": {
#     "enabledPlugins": ["pdf-to-ppt-plugin"],
#     "paths": {
#       "pdf-to-ppt-plugin": "/absolute/path/to/pdf-to-ppt-plugin"
#     }
#   }
# }
```

### 使用

```text
/pdf-to-ppt /path/to/document.pdf
/pdf-to-ppt input.pdf output.pptx
```

---

## 技术细节

| 项目 | 说明 |
|------|------|
| 幻灯片尺寸 | 16:9 宽屏（13.333″ × 7.5″） |
| 图片质量 | 2× 分辨率 PNG |
| 文本可编辑性 | 不可编辑（保留原始布局） |
| 扫描件兼容 | ✅ 支持（基于像素渲染） |
| 加密 PDF | ❌ 需先解密 |
| 输出格式 | `.pptx` (PowerPoint Open XML) |

### 项目结构

```
pdf-to-ppt-plugin/
├── app.py                    # 桌面应用主程序 ← NEW
├── requirements.txt          # Python 依赖
├── README.md                 # 本文件
├── LICENSE                   # MIT
│
├── scripts/
│   └── convert.py            # 核心转换脚本
│
├── skills/
│   └── pdf-to-ppt/
│       └── SKILL.md          # Claude Code 技能定义
│
└── .claude-plugin/
    └── plugin.json           # 插件清单
```

---

## FAQ

### 依赖安装失败？

```bash
pip3 install --upgrade pip
pip3 install -r requirements.txt
```

如果 `pymupdf` 安装失败，确保系统有 `swig`（macOS: `brew install swig`）。

### 如何更改输出目录？

在 `app.py` 中搜索 `Path.home() / "Desktop"`，替换为你想要的路径。

### 如何调整图片分辨率或幻灯片尺寸？

修改 `scripts/convert.py` 中的 `Matrix(2.0, 2.0)`（分辨率）和 `Inches()` 值（幻灯片尺寸）。

---

## License

[MIT](LICENSE)
