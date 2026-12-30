import json
import csv
import os

OUT_DIR = r"h:\Antigravtiy\视频文案提取\md-viewer\releases\v1.1.0\store-assets-15lang"
os.makedirs(OUT_DIR, exist_ok=True)

LISTINGS = [
    {
        "code": "zh-CN",
        "partnerCenterName": "中文(简体)",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "极简风格本地 Markdown、PDF 与图片查看器，纯离线无广告。",
        "description": "Minimal MD Viewer 是一款专注阅读体验的极简本地文档查看器，支持 Markdown（.md）、PDF 与常见图片格式（PNG/JPG/WebP/GIF/SVG 等）。\n\n软件 100% 纯本地离线运行，无广告、无账号、不收集任何个人数据。打开即读，支持 15 种语言自动适配系统、浅色纸感与深色护眼主题切换、自动目录大纲、多窗口同时打开与任务栏分组预览，并可一键将 Markdown 导出为整洁 A4 PDF、2 倍高清长图（PNG/JPG）或直接打印。",
        "features": [
            "极简纸感排版，舒适行宽，专注无干扰阅读",
            "支持 Markdown（.md）、PDF 与常见图片格式查看",
            "一键导出 A4 PDF、2 倍高清长图（PNG/JPG）与打印",
            "多文档多窗口打开，Windows 任务栏分组预览",
            "内置 15 种语言自动匹配系统，支持浅色/深色主题",
            "100% 纯本地离线运行，零广告、零数据收集"
        ],
        "keywords": [
            "Markdown查看器",
            "MD阅读器",
            "PDF查看器",
            "图片查看器",
            "Markdown转PDF",
            "本地文档阅读",
            "极简阅读器"
        ],
        "slides": [
            {"eyebrow": "极简 · 离线 · 零干扰", "title": "专注阅读的 Markdown 查看器", "sub": "纸感留白排版，支持标题、表格、代码块一键复制与自动目录大纲"},
            {"eyebrow": "深色护眼 · 一键输出", "title": "轻松导出 PDF、高清长图与打印", "sub": "自动跟随系统明暗主题，支持 A4 PDF 与 2 倍高清 PNG/JPG 导出"},
            {"eyebrow": "全能轻量 · 多窗口", "title": "同时支持 PDF 与图片查看", "sub": "多文件独立窗口并排预览，内置 15 国语言，纯本地零数据收集"}
        ]
    },
    {
        "code": "en-US",
        "partnerCenterName": "英语(美国)",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Minimalist offline viewer for Markdown (.md), PDF, and images.",
        "description": "Minimal MD Viewer is a clean, distraction-free local viewer for Markdown (.md), PDF, and common image formats (PNG, JPG, WebP, GIF, SVG, AVIF).\n\nBuilt to stay quiet and fast, it runs 100% offline with zero ads, zero accounts, and zero data collection. Enjoy paper-like typography, automatic Light/Dark theme switching, outline navigation, multi-window taskbar previews, 15 built-in languages with system auto-detection, and one-click export to A4 PDF, high-DPI PNG/JPG images, or direct printing.",
        "features": [
            "Clean, paper-like typography for distraction-free reading",
            "Opens Markdown (.md), PDF, and common image formats",
            "One-click export to A4 PDF, 2x PNG/JPG image, and Print",
            "Multi-window support with Windows taskbar grouped previews",
            "15 languages with system auto-detection & Light/Dark themes",
            "100% offline local app with zero ads and zero tracking"
        ],
        "keywords": [
            "markdown viewer",
            "md reader",
            "pdf viewer",
            "image viewer",
            "markdown to pdf",
            "offline reader",
            "minimalist viewer"
        ],
        "slides": [
            {"eyebrow": "MINIMAL · OFFLINE · FAST", "title": "Distraction-Free Markdown Reading", "sub": "Crisp typography, GFM tables, one-click code copy, and outline navigation"},
            {"eyebrow": "DARK MODE · EXPORT", "title": "Export to PDF, High-DPI Image & Print", "sub": "Follows system light/dark theme with clean A4 PDF and 2x PNG/JPG export"},
            {"eyebrow": "ALL-IN-ONE · MULTI-WINDOW", "title": "Markdown, PDF & Images in One App", "sub": "Open multiple files in separate windows, 15 languages, 100% offline"}
        ]
    },
    {
        "code": "ja-JP",
        "partnerCenterName": "日语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Markdown (.md)・PDF・画像に対応した極簡オフラインビューアー。",
        "description": "Minimal MD Viewer は、読書に集中できるミニマルなローカルドキュメントビューアーです。Markdown（.md）、PDF、主要な画像形式（PNG/JPG/WebP/GIF/SVG）を素早く美しく表示します。\n\n完全オフライン動作で広告・アカウント・データ収集は一切なし。15言語の自動切替、ライト／ダークテーマ、目次アウトライン、複数ウィンドウでの同時表示、A4 PDF・高解像度PNG/JPG書き出し、印刷機能を備えています。",
        "features": [
            "余白を活かした美しいミニマルタイポグラフィ",
            "Markdown（.md）・PDF・主要画像形式に対応",
            "A4 PDF・高解像度画像（PNG/JPG）書き出しと印刷",
            "複数ファイル同時表示とタスクバープレビュー対応",
            "15言語の自動検出とライト／ダークテーマ切替",
            "完全オフライン動作・広告なし・データ収集ゼロ"
        ],
        "keywords": [
            "Markdownビューアー",
            "MDリーダー",
            "PDFビューアー",
            "画像ビューアー",
            "Markdown PDF変換",
            "オフライン閲覧",
            "マークダウン"
        ],
        "slides": [
            {"eyebrow": "極簡 · オフライン · 高速", "title": "読書に集中できる Markdown ビューアー", "sub": "見やすい文字組み、テーブル、コードコピー、目次アウトラインに対応"},
            {"eyebrow": "ダークモード · 書き出し", "title": "PDF・高解像度画像書き出し＆印刷", "sub": "システムの明暗テーマに連動、A4 PDF や 2倍高精細 PNG/JPG で保存"},
            {"eyebrow": "多形式 · マルチウィンドウ", "title": "PDF や画像もこれひとつで閲覧", "sub": "複数ウィンドウで同時閲覧、15言語対応、完全ローカル動作"}
        ]
    },
    {
        "code": "ko-KR",
        "partnerCenterName": "韩语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Markdown(.md), PDF, 이미지를 지원하는 미니멀 오프라인 뷰어.",
        "description": "Minimal MD Viewer는 깔끔한 읽기 경험에 집중한 미니멀 로컬 문서 뷰어입니다. Markdown(.md), PDF 및 주요 이미지 형식(PNG, JPG, WebP, GIF, SVG)을 빠르고 선명하게 열어볼 수 있습니다.\n\n100% 오프라인으로 동작하며 광고, 로그인, 개인정보 수집이 전혀 없습니다. 15개 언어 자동 감지, 라이트/다크 테마, 목차 탐색, 다중 창 동시 열기, A4 PDF 및 고해상도 PNG/JPG 내보내기, 인쇄 기능을 제공합니다.",
        "features": [
            "읽기에 집중할 수 있는 미니멀한 타이포그래피",
            "Markdown(.md), PDF 및 다양한 이미지 형식 지원",
            "원클릭 A4 PDF, 고해상도 이미지 내보내기 및 인쇄",
            "다중 창 지원 및 Windows 작업 표시줄 미리보기",
            "15개 언어 자동 감지 및 라이트/다크 테마 전환",
            "100% 오프라인 실행, 광고 및 데이터 수집 없음"
        ],
        "keywords": [
            "마크다운 뷰어",
            "MD 뷰어",
            "PDF 뷰어",
            "이미지 뷰어",
            "마크다운 PDF 변환",
            "오프라인 문서 뷰어",
            "미니멀 뷰어"
        ],
        "slides": [
            {"eyebrow": "미니멀 · 오프라인 · 빠름", "title": "읽기에 집중하는 Markdown 뷰어", "sub": "깔끔한 문서 레이아웃, 표, 코드 원클릭 복사, 목차 탐색 지원"},
            {"eyebrow": "다크 모드 · 내보내기", "title": "PDF, 고해상도 이미지 내보내기 및 인쇄", "sub": "시스템 테마 자동 연동, A4 PDF 및 2배 선명한 PNG/JPG 저장"},
            {"eyebrow": "멀티 포맷 · 다중 창", "title": "PDF와 이미지까지 한 번에 보기", "sub": "여러 문서 동시 창 열기, 15개 언어 지원, 완전 로컬 오프라인"}
        ]
    },
    {
        "code": "es-ES",
        "partnerCenterName": "西班牙语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Visor minimalista sin conexión para Markdown (.md), PDF e imágenes.",
        "description": "Minimal MD Viewer es un visor local minimalista y sin distracciones para archivos Markdown (.md), PDF e imágenes (PNG, JPG, WebP, GIF, SVG).\n\nFunciona 100 % sin conexión, sin anuncios ni recopilación de datos. Incluye tipografía limpia, tema claro y oscuro automático, índice interactivo, ventanas múltiples con vista previa en la barra de tareas, 15 idiomas y exportación con un clic a PDF A4, imagen PNG/JPG en alta resolución e impresión.",
        "features": [
            "Tipografía minimalista diseñada para leer sin distracciones",
            "Compatible con Markdown (.md), PDF e imágenes comunes",
            "Exporta a PDF A4, imagen PNG/JPG en alta resolución e imprime",
            "Múltiples ventanas simultáneas en la barra de tareas",
            "15 idiomas con detección automática y tema claro/oscuro",
            "100 % sin conexión, sin anuncios ni rastreo"
        ],
        "keywords": [
            "visor markdown",
            "lector md",
            "visor pdf",
            "visor imagenes",
            "markdown a pdf",
            "lector sin conexion",
            "visor minimalista"
        ],
        "slides": [
            {"eyebrow": "MINIMALISTA · OFFLINE", "title": "Lectura Markdown sin distracciones", "sub": "Tipografía limpia, tablas GFM, copia rápida de código e índice"},
            {"eyebrow": "MODO OSCURO · EXPORTAR", "title": "Exporta a PDF, imagen HD e imprime", "sub": "Tema claro/oscuro automático con salida A4 PDF y PNG/JPG 2x"},
            {"eyebrow": "MULTIFORMATO · VENTANAS", "title": "Markdown, PDF e imágenes en uno", "sub": "Múltiples ventanas, 15 idiomas incluidos y 100 % sin conexión"}
        ]
    },
    {
        "code": "fr-FR",
        "partnerCenterName": "法语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Visionneuse minimaliste hors ligne pour Markdown (.md), PDF et images.",
        "description": "Minimal MD Viewer est une visionneuse locale épurée et sans distraction pour vos fichiers Markdown (.md), PDF et images courantes (PNG, JPG, WebP, GIF, SVG).\n\n100 % hors ligne, sans publicité ni collecte de données. Profitez d'une typographie soignée, du thème clair/sombre automatique, d'un plan interactif, du mode multi-fenêtres, de 15 langues intégrées et de l'export en un clic vers PDF A4, image PNG/JPG haute définition ou impression.",
        "features": [
            "Typographie épurée pour une lecture confortable",
            "Ouvre Markdown (.md), PDF et formats d'image courants",
            "Export PDF A4, image PNG/JPG haute résolution et impression",
            "Ouverture multi-fenêtres dans la barre des tâches Windows",
            "15 langues auto-détectées et thème clair/sombre",
            "100 % hors ligne, sans pub et sans suivi"
        ],
        "keywords": [
            "visionneuse markdown",
            "lecteur md",
            "lecteur pdf",
            "visionneuse images",
            "markdown en pdf",
            "lecteur hors ligne",
            "editeur markdown"
        ],
        "slides": [
            {"eyebrow": "MINIMAL · HORS LIGNE", "title": "Lecture Markdown sans distraction", "sub": "Mise en page soignée, tableaux, copie de code et plan interactif"},
            {"eyebrow": "MODE SOMBRE · EXPORT", "title": "Export PDF, image HD et impression", "sub": "Thème clair/sombre automatique, export A4 PDF et PNG/JPG 2x"},
            {"eyebrow": "MULTI-FORMATS · FENÊTRES", "title": "Markdown, PDF et images réunis", "sub": "Multi-fenêtres, 15 langues intégrées et 100 % hors ligne"}
        ]
    },
    {
        "code": "de-DE",
        "partnerCenterName": "德语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Minimalistischer Offline-Betrachter für Markdown (.md), PDF und Bilder.",
        "description": "Minimal MD Viewer ist ein aufgeräumter, ablenkungsfreier lokaler Betrachter für Markdown-Dateien (.md), PDFs und gängige Bildformate (PNG, JPG, WebP, GIF, SVG).\n\nKomplett offline, werbefrei und ohne Datenerfassung. Mit klarer Typografie, automatischem Hell-/Dunkelmodus, Inhaltsverzeichnis, Mehrfenster-Unterstützung, 15 Sprachen sowie Export als A4-PDF, hochauflösendes PNG/JPG und direktem Druck.",
        "features": [
            "Klare Typografie für entspanntes, ablenkungsfreies Lesen",
            "Öffnet Markdown (.md), PDF und gängige Bildformate",
            "Export als A4-PDF, hochauflösendes PNG/JPG und Druck",
            "Mehrere Fenster mit Windows-Taskleistenvorschau",
            "15 Sprachen mit automatischer Erkennung & Hell/Dunkel",
            "100 % offline, werbefrei und ohne Tracking"
        ],
        "keywords": [
            "Markdown Betrachter",
            "MD Reader",
            "PDF Betrachter",
            "Bildbetrachter",
            "Markdown zu PDF",
            "Offline Reader",
            "Markdown Viewer"
        ],
        "slides": [
            {"eyebrow": "MINIMAL · OFFLINE", "title": "Ablenkungsfreies Markdown-Lesen", "sub": "Klare Typografie, Tabellen, Code-Kopie und Inhaltsverzeichnis"},
            {"eyebrow": "DARK MODE · EXPORT", "title": "Als PDF, HD-Bild exportieren & drucken", "sub": "System-Design automatisch, A4-PDF und 2x PNG/JPG-Export"},
            {"eyebrow": "MULTIFORMAT · FENSTER", "title": "Markdown, PDF & Bilder in einer App", "sub": "Mehrfenster-Ansicht, 15 Sprachen und 100 % lokal offline"}
        ]
    },
    {
        "code": "pt-BR",
        "partnerCenterName": "葡萄牙语(巴西)",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Visualizador minimalista offline para Markdown (.md), PDF e imagens.",
        "description": "Minimal MD Viewer é um visualizador local minimalista e sem distrações para arquivos Markdown (.md), PDF e imagens comuns (PNG, JPG, WebP, GIF, SVG).\n\nFunciona 100% offline, sem anúncios e sem coleta de dados. Oferece tipografia limpa, tema claro e escuro automático, sumário interativo, múltiplas janelas na barra de tarefas, 15 idiomas e exportação com um clique para PDF A4, imagem PNG/JPG em alta resolução e impressão.",
        "features": [
            "Tipografia limpa e minimalista para leitura sem distrações",
            "Suporte a Markdown (.md), PDF e imagens comuns",
            "Exporte para PDF A4, imagem PNG/JPG HD e imprima",
            "Múltiplas janelas simultâneas na barra de tarefas",
            "15 idiomas com detecção automática e tema claro/escuro",
            "100% offline, sem anúncios e sem rastreamento"
        ],
        "keywords": [
            "visualizador markdown",
            "leitor md",
            "leitor pdf",
            "visualizador imagens",
            "markdown para pdf",
            "leitor offline",
            "markdown"
        ],
        "slides": [
            {"eyebrow": "MINIMALISTA · OFFLINE", "title": "Leitura Markdown sem distrações", "sub": "Tipografia limpa, tabelas GFM, cópia de código e sumário"},
            {"eyebrow": "MODO ESCURO · EXPORTAR", "title": "Exporte para PDF, imagem HD e imprima", "sub": "Tema claro/escuro automático, PDF A4 e PNG/JPG em 2x"},
            {"eyebrow": "MULTIFORMATO · JANELAS", "title": "Markdown, PDF e imagens em um app", "sub": "Múltiplas janelas, 15 idiomas e 100% offline local"}
        ]
    },
    {
        "code": "ru-RU",
        "partnerCenterName": "俄语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Минималистичный офлайн-просмотрщик Markdown (.md), PDF и изображений.",
        "description": "Minimal MD Viewer — лаконичный локальный просмотрщик файлов Markdown (.md), PDF и популярных форматов изображений (PNG, JPG, WebP, GIF, SVG).\n\nРаботает на 100% офлайн, без рекламы и сбора данных. Удобная типографика, светлая и тёмная темы, оглавление, открытие нескольких окон с предпросмотром на панели задач, 15 языков и экспорт в PDF A4, чёткие PNG/JPG-изображения и печать.",
        "features": [
            "Чистая типографика для комфортного чтения без лишнего",
            "Открывает Markdown (.md), PDF и популярные изображения",
            "Экспорт в PDF A4, PNG/JPG высокого разрешения и печать",
            "Многооконный режим с предпросмотром на панели задач",
            "15 языков с автоопределением и светлая/тёмная тема",
            "100% офлайн, без рекламы и отслеживания"
        ],
        "keywords": [
            "просмотрщик markdown",
            "открыть md",
            "просмотр pdf",
            "просмотр фото",
            "markdown в pdf",
            "офлайн читалка",
            "md viewer"
        ],
        "slides": [
            {"eyebrow": "МИНИМАЛИЗМ · ОФЛАЙН", "title": "Чтение Markdown без отвлечений", "sub": "Чистая вёрстка, таблицы, копирование кода и оглавление"},
            {"eyebrow": "ТЁМНАЯ ТЕМА · ЭКСПОРТ", "title": "Экспорт в PDF, HD-картинку и печать", "sub": "Светлая/тёмная тема, экспорт в A4 PDF и PNG/JPG 2x"},
            {"eyebrow": "ВСЕ ФОРМАТЫ · ОКНА", "title": "Markdown, PDF и изображения вместе", "sub": "Несколько окон, 15 языков и полностью локальная работа"}
        ]
    },
    {
        "code": "ar-SA",
        "partnerCenterName": "阿拉伯语",
        "dir": "rtl",
        "appName": "Minimal MD Viewer",
        "shortDescription": "عارض بسيط دون إنترنت لملفات Markdown و PDF والصور.",
        "description": "Minimal MD Viewer هو عارض محلي بسيط وهادئ لقراءة ملفات Markdown (.md) و PDF والصور الشائعة (PNG و JPG و WebP و GIF و SVG).\n\nيعمل بنسبة 100% دون إنترنت ودون إعلانات أو جمع بيانات. يدعم 15 لغة تلقائياً مع دعم كامل للغة العربية (RTL)، الوضع الفاتح والداكن، الفهرس، فتح عدة نوافذ معاً، والتصدير بنقرة واحدة إلى PDF أو صور عالية الدقة والطباعة.",
        "features": [
            "تصميم بسيط ومريح للقراءة دون أي تشتيت",
            "يدعم ملفات Markdown (.md) و PDF ومعظم صيغ الصور",
            "تصدير سريع إلى PDF وصور PNG/JPG عالية الدقة والطباعة",
            "فتح عدة ملفات في نوافذ مستقلة مع معاينة شريط المهام",
            "15 لغة تلقائياً مع دعم RTL والوضع الفاتح والداكن",
            "يعمل دون إنترنت بالكامل وبلا إعلانات أو تتبع"
        ],
        "keywords": [
            "عارض ماركداون",
            "قارئ md",
            "عارض pdf",
            "عارض الصور",
            "تحويل ماركداون pdf",
            "قارئ بدون انترنت",
            "markdown viewer"
        ],
        "slides": [
            {"eyebrow": "بسيط · دون إنترنت", "title": "قراءة ملفات Markdown بهدوء ووضوح", "sub": "تنسيق أنيق، جداول، نسخ الأكواد بنقرة واحدة وفهرس للعناوين"},
            {"eyebrow": "الوضع الداكن · تصدير", "title": "تصدير إلى PDF وصور عالية الدقة وطباعة", "sub": "تبديل تلقائي للوضع الفاتح والداكن مع حفظ PDF و PNG/JPG"},
            {"eyebrow": "متعدد الصيغ · نوافذ", "title": "Markdown و PDF والصور في تطبيق واحد", "sub": "نوافذ متعددة، 15 لغة مدعومة، ويعمل محلياً بالكامل"}
        ]
    },
    {
        "code": "hi-IN",
        "partnerCenterName": "印地语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Markdown (.md), PDF और छवियों के लिए सरल ऑफ़लाइन व्यूअर।",
        "description": "Minimal MD Viewer स्थानीय Markdown (.md), PDF और सामान्य छवि फ़ाइलों (PNG, JPG, WebP, GIF, SVG) को पढ़ने के लिए एक स्वच्छ, मिनिमल व्यूअर है।\n\nयह 100% ऑफ़लाइन काम करता है—बिना विज्ञापन और बिना किसी डेटा संग्रह के। इसमें 15 भाषाओं का ऑटो-सपोर्ट, लाइट/डार्क थीम, विषय-सूची, मल्टी-विंडो सपोर्ट और एक क्लिक में PDF, हाई-डीपीआई PNG/JPG निर्यात तथा प्रिंटिंग की सुविधा है।",
        "features": [
            "स्वच्छ और सरल टाइपोग्राफी के साथ आरामदायक पठन",
            "Markdown (.md), PDF और प्रमुख छवि फ़ॉर्मेट का समर्थन",
            "एक क्लिक में A4 PDF, PNG/JPG निर्यात और प्रिंट",
            "टास्कबार प्रीव्यू के साथ मल्टी-विंडो सपोर्ट",
            "15 भाषाएँ ऑटो-डिटेक्ट और लाइट/डार्क थीम",
            "100% ऑफ़लाइन, बिना विज्ञापन और शून्य डेटा संग्रह"
        ],
        "keywords": [
            "मार्कडाउन व्यूअर",
            "markdown viewer",
            "pdf viewer",
            "image viewer",
            "md reader",
            "markdown to pdf",
            "offline reader"
        ],
        "slides": [
            {"eyebrow": "सरल · ऑफ़लाइन · तेज़", "title": "ध्यान केंद्रित Markdown पठन अनुभव", "sub": "साफ़ लेआउट, टेबल, एक-क्लिक कोड कॉपी और विषय-सूची"},
            {"eyebrow": "डार्क मोड · निर्यात", "title": "PDF, HD छवि निर्यात और प्रिंट", "sub": "सिस्टम थीम के अनुसार लाइट/डार्क मोड, A4 PDF और PNG/JPG"},
            {"eyebrow": "मल्टी-फ़ॉर्मेट · विंडो", "title": "Markdown, PDF और छवियाँ एक साथ", "sub": "एक से अधिक विंडो, 15 भाषाएँ और पूर्णतः ऑफ़लाइन"}
        ]
    },
    {
        "code": "bn-BD",
        "partnerCenterName": "孟加拉语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Markdown (.md), PDF ও ছবির জন্য সহজ অফলাইন ভিউয়ার।",
        "description": "Minimal MD Viewer হলো Markdown (.md), PDF এবং সাধারণ ছবির ফাইল (PNG, JPG, WebP, GIF, SVG) পড়ার জন্য একটি পরিষ্কার, মিনিমাল লোকাল ভিউয়ার।\n\nএটি ১০০% অফলাইনে চলে, কোনো বিজ্ঞাপন বা ডেটা সংগ্রহ নেই। এতে ১৫টি ভাষার অটো-সাপোর্ট, লাইট/ডার্ক থিম, সূচিপত্র, মাল্টি-উইন্ডো সুবিধা এবং এক ক্লিকে PDF, PNG/JPG এক্সপোর্ট ও প্রিন্ট সুবিধা রয়েছে।",
        "features": [
            "মনোযোগী পড়ার জন্য পরিচ্ছন্ন মিনিমাল টাইপোগ্রাফি",
            "Markdown (.md), PDF ও জনপ্রিয় ছবির ফরম্যাট সমর্থন",
            "এক ক্লিকে A4 PDF, HD ছবি এক্সপোর্ট ও প্রিন্ট",
            "উইন্ডোজ টাস্কবার প্রিভিউসহ মাল্টি-উইন্ডো সুবিধা",
            "১৫টি ভাষা অটো-ডিটেক্ট ও লাইট/ডার্ক থিম",
            "১০০% অফলাইন, বিজ্ঞাপনমুক্ত ও শূন্য ডেটা সংগ্রহ"
        ],
        "keywords": [
            "মার্কডাউন ভিউয়ার",
            "markdown viewer",
            "pdf viewer",
            "image viewer",
            "md reader",
            "markdown to pdf",
            "offline reader"
        ],
        "slides": [
            {"eyebrow": "মিনিমাল · অফলাইন", "title": "মনোযোগী Markdown পড়ার অভিজ্ঞতা", "sub": "পরিষ্কার লেআউট, টেবিল, কোড কপি ও সূচিপত্র নেভিগেশন"},
            {"eyebrow": "ডার্ক মোড · এক্সপোর্ট", "title": "PDF, HD ছবি এক্সপোর্ট ও প্রিন্ট", "sub": "অটো লাইট/ডার্ক থিম, A4 PDF এবং 2x PNG/JPG সেভ"},
            {"eyebrow": "মাল্টি-ফরম্যাট · উইন্ডো", "title": "Markdown, PDF ও ছবি এক অ্যাপে", "sub": "একাধিক উইন্ডো, ১৫টি ভাষা এবং সম্পূর্ণ অফলাইন"}
        ]
    },
    {
        "code": "ur-PK",
        "partnerCenterName": "乌尔都语",
        "dir": "rtl",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Markdown (.md)، PDF اور تصاویر کے لیے سادہ آف لائن ویوور۔",
        "description": "Minimal MD Viewer مقامی Markdown (.md)، PDF اور عام تصویری فائلوں (PNG, JPG, WebP, GIF, SVG) کو دیکھنے کے لیے ایک سادہ اور صاف ستھرا ویوور ہے۔\n\nیہ 100% آف لائن کام کرتا ہے، بغیر اشتہارات اور بغیر ڈیٹا اکٹھا کیے۔ اس میں 15 زبانوں کی خودکار سپورٹ، لائٹ/ڈارک تھیم، فہرست، ملٹی ونڈو اور ایک کلک میں PDF، ہائی ریزولوشن PNG/JPG ایکسپورٹ اور پرنٹ کی سہولت موجود ہے۔",
        "features": [
            "بغیر خلل کے مطالعے کے لیے صاف اور سادہ ٹائپوگرافی",
            "Markdown (.md)، PDF اور عام تصویری فارمیٹس کی سپورٹ",
            "ایک کلک میں A4 PDF، HD تصویر ایکسپورٹ اور پرنٹ",
            "ونڈوز ٹاسک بار پریویو کے ساتھ ملٹی ونڈو سپورٹ",
            "15 زبانیں، RTL سپورٹ اور لائٹ/ڈارک تھیم",
            "100% آف لائن، بغیر اشتہارات اور صفر ڈیٹا کلیکشن"
        ],
        "keywords": [
            "مارک ڈاؤن ویوور",
            "markdown viewer",
            "pdf viewer",
            "image viewer",
            "md reader",
            "markdown to pdf",
            "offline reader"
        ],
        "slides": [
            {"eyebrow": "سادہ · آف لائن", "title": "پرسکون Markdown مطالعے کا تجربہ", "sub": "صاف لے آؤٹ، ٹیبلز، کوڈ کاپی اور عنوانات کی فہرست"},
            {"eyebrow": "ڈارک موڈ · ایکسپورٹ", "title": "PDF، HD تصویر ایکسپورٹ اور پرنٹ", "sub": "خودکار لائٹ/ڈارک تھیم، A4 PDF اور 2x PNG/JPG"},
            {"eyebrow": "ملٹی فارمیٹ · ونڈوز", "title": "Markdown، PDF اور تصاویر ایک ایپ میں", "sub": "متعدد ونڈوز، 15 زبانیں اور مکمل طور پر آف لائن"}
        ]
    },
    {
        "code": "id-ID",
        "partnerCenterName": "印度尼西亚语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Penampil offline minimalis untuk Markdown (.md), PDF, dan gambar.",
        "description": "Minimal MD Viewer adalah penampil dokumen lokal yang bersih dan bebas gangguan untuk file Markdown (.md), PDF, dan format gambar umum (PNG, JPG, WebP, GIF, SVG).\n\nBerjalan 100% offline tanpa iklan, tanpa akun, dan tanpa pengumpulan data. Dilengkapi tipografi rapi, tema terang/gelap otomatis, daftar isi, multi-jendela di bilah tugas Windows, 15 bahasa, serta ekspor sekali klik ke PDF A4, gambar PNG/JPG resolusi tinggi, dan cetak.",
        "features": [
            "Tipografi minimalis yang nyaman untuk membaca tanpa gangguan",
            "Membuka Markdown (.md), PDF, dan format gambar populer",
            "Ekspor sekali klik ke PDF A4, gambar PNG/JPG HD, dan cetak",
            "Dukungan multi-jendela dengan pratinjau taskbar Windows",
            "15 bahasa otomatis & tema terang/gelap",
            "100% offline, tanpa iklan dan tanpa pelacakan"
        ],
        "keywords": [
            "penampil markdown",
            "pembaca md",
            "pembaca pdf",
            "penampil gambar",
            "markdown ke pdf",
            "pembaca offline",
            "markdown viewer"
        ],
        "slides": [
            {"eyebrow": "MINIMALIS · OFFLINE", "title": "Baca Markdown Tanpa Gangguan", "sub": "Tipografi rapi, tabel GFM, salin kode cepat, dan daftar isi"},
            {"eyebrow": "MODE GELAP · EKSPOR", "title": "Ekspor PDF, Gambar HD & Cetak", "sub": "Tema terang/gelap otomatis dengan output PDF A4 dan PNG/JPG 2x"},
            {"eyebrow": "MULTIFORMAT · JENDELA", "title": "Markdown, PDF & Gambar dalam Satu App", "sub": "Buka banyak file bersamaan, 15 bahasa, 100% lokal offline"}
        ]
    },
    {
        "code": "vi-VN",
        "partnerCenterName": "越南语",
        "dir": "ltr",
        "appName": "Minimal MD Viewer",
        "shortDescription": "Trình xem ngoại tuyến tối giản cho Markdown (.md), PDF và hình ảnh.",
        "description": "Minimal MD Viewer là trình xem tài liệu cục bộ tối giản, không gây xao nhãng cho tệp Markdown (.md), PDF và các định dạng hình ảnh phổ biến (PNG, JPG, WebP, GIF, SVG).\n\nHoạt động 100% ngoại tuyến, không quảng cáo và không thu thập dữ liệu cá nhân. Hỗ trợ 15 ngôn ngữ tự động theo hệ thống, giao diện sáng/tối, mục lục điều hướng, mở nhiều cửa sổ cùng lúc và xuất nhanh ra PDF A4, ảnh PNG/JPG sắc nét hoặc in trực tiếp.",
        "features": [
            "Bố cục tối giản, dễ đọc và không gây xao nhãng",
            "Hỗ trợ Markdown (.md), PDF và các định dạng ảnh phổ biến",
            "Xuất nhanh ra PDF A4, ảnh PNG/JPG nét cao và in ấn",
            "Mở nhiều cửa sổ song song trên thanh tác vụ Windows",
            "15 ngôn ngữ tự động nhận diện & giao diện sáng/tối",
            "100% ngoại tuyến, không quảng cáo, không theo dõi"
        ],
        "keywords": [
            "trinh xem markdown",
            "doc file md",
            "trinh xem pdf",
            "trinh xem anh",
            "markdown sang pdf",
            "doc tai lieu offline",
            "markdown viewer"
        ],
        "slides": [
            {"eyebrow": "TỐI GIẢN · NGOẠI TUYẾN", "title": "Đọc Markdown tập trung, không xao nhãng", "sub": "Kiểu chữ thanh lịch, bảng GFM, sao chép mã và mục lục tự động"},
            {"eyebrow": "GIAO DIỆN TỐI · XUẤT FILE", "title": "Xuất PDF, ảnh HD & in chỉ một chạm", "sub": "Tự động theo giao diện sáng/tối, xuất PDF A4 và ảnh PNG/JPG 2x"},
            {"eyebrow": "ĐA ĐỊNH DẠNG · ĐA CỬA SỔ", "title": "Markdown, PDF & hình ảnh trong một ứng dụng", "sub": "Mở nhiều tệp song song, 15 ngôn ngữ, hoàn toàn ngoại tuyến"}
        ]
    }
]

json_path = os.path.join(OUT_DIR, "store-listings.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(LISTINGS, f, ensure_ascii=False, indent=2)

# Write a clean UTF-8-BOM CSV (easy to open in Excel and map to Partner Center Import Listings)
csv_path = os.path.join(OUT_DIR, "store-listings-15lang.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Locale", "PartnerCenterLanguage", "AppName", "ShortDescription", "Description",
        "Feature1", "Feature2", "Feature3", "Feature4", "Feature5", "Feature6",
        "Keyword1", "Keyword2", "Keyword3", "Keyword4", "Keyword5", "Keyword6", "Keyword7"
    ])
    for item in LISTINGS:
        writer.writerow([
            item["code"], item["partnerCenterName"], item["appName"],
            item["shortDescription"], item["description"],
            *item["features"], *item["keywords"]
        ])

# Also write a clean Markdown reference sheet for easy copy-paste
md_path = os.path.join(OUT_DIR, "15-languages-keywords-and-copy.md")
lines = ["# Minimal MD Viewer — 15 语言微软商店文案与关键词\n"]
for idx, item in enumerate(LISTINGS, 1):
    lines.append(f"## {idx}. {item['partnerCenterName']} (`{item['code']}`)\n")
    lines.append(f"- **简短说明**：{item['shortDescription']}")
    lines.append(f"- **7 个搜索关键词**：`{'`, `'.join(item['keywords'])}`")
    lines.append(f"- **6 大特性**：")
    for feat in item["features"]:
        lines.append(f"  - {feat}")
    lines.append(f"\n**完整说明**：\n> {item['description'].replace(chr(10), chr(10) + '> ')}\n")

with open(md_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print(f"Generated {len(LISTINGS)} languages:")
print(" -", json_path)
print(" -", csv_path)
print(" -", md_path)
