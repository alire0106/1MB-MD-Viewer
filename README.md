# 1MB MD Viewer

<p align="center">
  <strong>Ultra-light (&lt;1 MB), minimalist, 100% offline viewer for Markdown (.md), PDF, and images on Windows.</strong><br/>
  不到 1 MB、约 0.2 秒秒开的极简 Windows 本地文档查看器，支持 Markdown（.md）、PDF 与常见图片格式。
</p>

<p align="center">
  <a href="https://apps.microsoft.com/detail/9PBNVPJCGQ3M">Microsoft Store</a> ·
  <a href="https://github.com/alire0106/1MB-MD-Viewer/releases">GitHub Releases</a>
</p>

![1MB MD Viewer Light Preview](./assets/preview-light-zh.png)
![1MB MD Viewer Dark & Export Preview](./assets/preview-dark-en.png)

## Features / 核心特性

- **Under 1 MB & Instant Launch / 极致轻量与秒开**
  - Native C# (.NET Framework 4.8) + Windows built-in Edge WebView2
  - Microsoft Store `.msix`: **~0.28 MB** · Single-file portable `.exe`: **~0.91 MB** · Cold start: **~0.2s**
- **Markdown + PDF + Images / 三合一本地查看**
  - Markdown (`.md`, `.markdown`, `.mdown`, `.mkd`, `.txt`) with CommonMark + GFM tables, task lists, outline navigation, one-click code copy, local relative images, and auto-linked URLs
  - Native Chromium PDF viewer (`.pdf`)
  - Image viewer (`PNG`, `JPG`, `WebP`, `GIF`, `BMP`, `SVG`, `ICO`, `AVIF`) with zoom, drag-pan, and 90° rotation
- **Export & Print / 导出与打印**
  - One-click export Markdown to clean **A4 PDF**, **2x High-DPI full-page PNG / JPG**, or native Windows Print (`Ctrl+P`)
- **Multi-Window Taskbar Previews / 多窗口任务栏分组预览**
  - Open multiple documents simultaneously in separate windows grouped cleanly under one taskbar icon
- **15 Languages / 15 国语言自动适配**
  - Auto-matches Windows system language, switchable in Settings (with full RTL support for Arabic & Urdu):
    简体中文, English, हिन्दी, Español, Français, العربية, বাংলা, Português, Русский, اردو, Bahasa Indonesia, Deutsch, 日本語, 한국어, Tiếng Việt
- **100% Offline & Private / 纯本地离线**
  - Zero ads, zero accounts, zero network tracking, zero personal data collection

## Download / 下载方式

- **Microsoft Store**: https://apps.microsoft.com/detail/9PBNVPJCGQ3M
- **Portable `.exe` (No install needed)**: Download `1MB-MD-Viewer.exe` from [Releases](https://github.com/alire0106/1MB-MD-Viewer/releases)

## Build from Source / 从源码构建

Requires Windows 10/11 (built-in .NET Framework 4.8 `csc.exe` and Edge WebView2 Runtime):

```powershell
powershell -ExecutionPolicy Bypass -File .\native\build-v2.ps1 -Version "2.0.2"
```

This produces both:
- `releases/v2.0.2/1MB-MD-Viewer.exe` (single-file portable, ~0.91 MB)
- `releases/v2.0.2/1MB-MD-Viewer-2.0.2.msix` (Microsoft Store MSIX, ~0.28 MB)

## Keyboard Shortcuts / 快捷键

| Shortcut | Action |
| :--- | :--- |
| `Ctrl + O` | Open file(s) (supports multi-select) |
| `Ctrl + V` | Paste Markdown text directly |
| `Ctrl + P` | Print current document |
| `T` | Toggle outline / TOC panel |
| `+` / `-` / `0` / `R` | Zoom in / out / reset / rotate 90° (Image mode) |
