const { app, BrowserWindow, Menu, dialog, ipcMain, nativeTheme, shell } = require("electron");
const { execFile } = require("child_process");
const { pathToFileURL } = require("url");
const fs = require("fs");
const path = require("path");

const windows = new Set();
const windowFileMap = new Map();
const pendingFileMap = new Map();

const MD_EXTENSIONS = [".md", ".markdown", ".mdown", ".mkd"];
const PDF_EXTENSIONS = [".pdf"];
const IMAGE_EXTENSIONS = [".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".ico", ".avif"];
const ALL_SUPPORTED_EXTENSIONS = [...MD_EXTENSIONS, ".txt", ...PDF_EXTENSIONS, ...IMAGE_EXTENSIONS];

const PROG_ID = "MDViewer.Markdown";
const APP_DISPLAY_NAME = "MD Viewer";
const APP_USER_MODEL_ID = "com.minimal.mdviewer";

if (process.platform === "win32") {
  app.setAppUserModelId(APP_USER_MODEL_ID);
}

function detectFileKind(filePath) {
  const ext = path.extname(filePath).toLowerCase();
  if (PDF_EXTENSIONS.includes(ext)) return "pdf";
  if (IMAGE_EXTENSIONS.includes(ext)) return "image";
  return "markdown";
}

function buildFilePayload(filePath) {
  const kind = detectFileKind(filePath);
  const name = path.basename(filePath);
  const stat = fs.statSync(filePath);
  if (kind === "markdown") {
    return {
      kind,
      name,
      size: stat.size,
      content: fs.readFileSync(filePath, "utf-8")
    };
  }
  return {
    kind,
    name,
    size: stat.size,
    fileUrl: pathToFileURL(filePath).href
  };
}

function extractFileArgs(argv) {
  const startIndex = app.isPackaged ? 1 : 2;
  const files = [];
  for (let i = startIndex; i < argv.length; i++) {
    const arg = argv[i];
    if (!arg || arg.startsWith("-")) continue;
    try {
      const resolved = path.resolve(arg);
      if (fs.existsSync(resolved) && fs.statSync(resolved).isFile()) {
        files.push(resolved);
      }
    } catch {}
  }
  return files;
}

function getEffectiveExePath() {
  return process.env.PORTABLE_EXECUTABLE_FILE || process.execPath;
}

function ensurePersistentIcon() {
  const srcIcon = path.join(__dirname, "icon.ico");
  const destDir = app.getPath("userData");
  const destIcon = path.join(destDir, "icon.ico");
  try {
    if (fs.existsSync(srcIcon)) {
      fs.mkdirSync(destDir, { recursive: true });
      fs.copyFileSync(srcIcon, destIcon);
      return destIcon;
    }
  } catch {}
  return getEffectiveExePath() + ",0";
}

function runReg(args) {
  return new Promise((resolve, reject) => {
    execFile("reg.exe", args, { windowsHide: true }, (err, stdout, stderr) => {
      if (err) reject(new Error(stderr || err.message));
      else resolve(stdout);
    });
  });
}

function notifyWindowsShell() {
  return new Promise((resolve) => {
    const ps =
      'Add-Type -TypeDefinition "using System; using System.Runtime.InteropServices; public class Sh { [DllImport(\\"shell32.dll\\")] public static extern void SHChangeNotify(uint wEventId, uint uFlags, IntPtr dwItem1, IntPtr dwItem2); }"; [Sh]::SHChangeNotify(0x08000000, 0, [IntPtr]::Zero, [IntPtr]::Zero)';
    execFile(
      "powershell.exe",
      ["-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-Command", ps],
      { windowsHide: true },
      () => resolve()
    );
  });
}

async function registerWindowsAssociation() {
  if (process.platform !== "win32" || !app.isPackaged) {
    return { ok: false, reason: "Only supported in packaged Windows app" };
  }
  // Microsoft Store AppX packages declare file associations in AppxManifest natively
  if (process.windowsStore) {
    return { ok: true, storeManaged: true };
  }

  const exePath = getEffectiveExePath();
  const exeName = path.basename(exePath);
  const iconPath = ensurePersistentIcon();
  const openCmd = `"${exePath}" "%1"`;

  const cmds = [
    ["add", `HKCU\\Software\\Classes\\${PROG_ID}`, "/ve", "/t", "REG_SZ", "/d", "Markdown Document", "/f"],
    ["add", `HKCU\\Software\\Classes\\${PROG_ID}\\DefaultIcon`, "/ve", "/t", "REG_SZ", "/d", iconPath, "/f"],
    ["add", `HKCU\\Software\\Classes\\${PROG_ID}\\shell\\open\\command`, "/ve", "/t", "REG_SZ", "/d", openCmd, "/f"],

    ["add", `HKCU\\Software\\Classes\\Applications\\${exeName}`, "/v", "FriendlyAppName", "/t", "REG_SZ", "/d", APP_DISPLAY_NAME, "/f"],
    ["add", `HKCU\\Software\\Classes\\Applications\\${exeName}\\DefaultIcon`, "/ve", "/t", "REG_SZ", "/d", iconPath, "/f"],
    ["add", `HKCU\\Software\\Classes\\Applications\\${exeName}\\shell\\open\\command`, "/ve", "/t", "REG_SZ", "/d", openCmd, "/f"],

    ["add", "HKCU\\Software\\MDViewer\\Capabilities", "/v", "ApplicationName", "/t", "REG_SZ", "/d", APP_DISPLAY_NAME, "/f"],
    ["add", "HKCU\\Software\\MDViewer\\Capabilities", "/v", "ApplicationDescription", "/t", "REG_SZ", "/d", "Minimalist Markdown, PDF & Image Viewer", "/f"],
    ["add", "HKCU\\Software\\RegisteredApplications", "/v", APP_DISPLAY_NAME, "/t", "REG_SZ", "/d", "Software\\MDViewer\\Capabilities", "/f"]
  ];

  for (const ext of MD_EXTENSIONS) {
    cmds.push(
      ["add", `HKCU\\Software\\Classes\\${ext}\\OpenWithProgids`, "/v", PROG_ID, "/t", "REG_NONE", "/f"],
      ["add", "HKCU\\Software\\MDViewer\\Capabilities\\FileAssociations", "/v", ext, "/t", "REG_SZ", "/d", PROG_ID, "/f"]
    );
  }

  for (const ext of ALL_SUPPORTED_EXTENSIONS) {
    cmds.push(["add", `HKCU\\Software\\Classes\\Applications\\${exeName}\\SupportedTypes`, "/v", ext, "/t", "REG_SZ", "/f"]);
  }

  for (const args of cmds) {
    await runReg(args);
  }
  await notifyWindowsShell();
  return { ok: true, exePath };
}

function stripExt(name) {
  return (name || "document").replace(/\.[^.]+$/, "") || "document";
}

function sendFileToWindow(win, filePath) {
  if (!win || win.isDestroyed() || !filePath) return;
  try {
    const payload = buildFilePayload(filePath);
    windowFileMap.set(win, filePath.toLowerCase());
    win.webContents.send("open-markdown", payload);
  } catch (err) {
    dialog.showErrorBox("Cannot open file", `${filePath}\n\n${err.message}`);
  }
}

function createWindow(initialFilePath = null) {
  Menu.setApplicationMenu(null);

  const focused = BrowserWindow.getFocusedWindow();
  const boundsOpts = {};
  if (focused && !focused.isDestroyed()) {
    const [x, y] = focused.getPosition();
    boundsOpts.x = x + 28;
    boundsOpts.y = y + 28;
  }

  const win = new BrowserWindow({
    width: 960,
    height: 760,
    minWidth: 480,
    minHeight: 400,
    ...boundsOpts,
    title: initialFilePath ? `${path.basename(initialFilePath)} — ${APP_DISPLAY_NAME}` : APP_DISPLAY_NAME,
    icon: path.join(__dirname, "icon.ico"),
    backgroundColor: nativeTheme.shouldUseDarkColors ? "#141413" : "#fafaf8",
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      plugins: true
    }
  });

  windows.add(win);
  if (initialFilePath) {
    pendingFileMap.set(win, initialFilePath);
    windowFileMap.set(win, initialFilePath.toLowerCase());
  }

  win.loadFile(path.join(__dirname, "index.html"));

  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:\/\//i.test(url) || /^mailto:/i.test(url)) {
      shell.openExternal(url);
    }
    return { action: "deny" };
  });

  win.webContents.on("will-navigate", (event, url) => {
    if (!url.startsWith("file://")) {
      event.preventDefault();
      if (/^https?:\/\//i.test(url) || /^mailto:/i.test(url)) {
        shell.openExternal(url);
      }
    }
  });

  win.on("closed", () => {
    windows.delete(win);
    windowFileMap.delete(win);
    pendingFileMap.delete(win);
  });

  return win;
}

function openFileInSmartWindow(filePath) {
  const key = filePath.toLowerCase();

  for (const [win, openKey] of windowFileMap.entries()) {
    if (openKey === key && !win.isDestroyed()) {
      if (win.isMinimized()) win.restore();
      win.focus();
      return win;
    }
  }

  for (const win of windows) {
    if (!win.isDestroyed() && !windowFileMap.has(win) && !pendingFileMap.has(win)) {
      sendFileToWindow(win, filePath);
      if (win.isMinimized()) win.restore();
      win.focus();
      return win;
    }
  }

  return createWindow(filePath);
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on("second-instance", (_event, argv) => {
    const files = extractFileArgs(argv);
    if (files.length > 0) {
      for (const filePath of files) {
        openFileInSmartWindow(filePath);
      }
    } else {
      createWindow();
    }
  });

  app.whenReady().then(() => {
    registerWindowsAssociation().catch(() => {});

    ipcMain.handle("dialog:open-markdown", async (event) => {
      const win = BrowserWindow.fromWebContents(event.sender);
      const result = await dialog.showOpenDialog(win, {
        properties: ["openFile", "multiSelections"],
        filters: [
          {
            name: "Markdown / PDF / Images",
            extensions: ["md", "markdown", "mdown", "mkd", "txt", "pdf", "png", "jpg", "jpeg", "gif", "webp", "bmp", "svg", "ico", "avif"]
          },
          { name: "Markdown", extensions: ["md", "markdown", "mdown", "mkd", "txt"] },
          { name: "PDF", extensions: ["pdf"] },
          { name: "Images", extensions: ["png", "jpg", "jpeg", "gif", "webp", "bmp", "svg", "ico", "avif"] },
          { name: "All Files", extensions: ["*"] }
        ]
      });
      if (result.canceled || !result.filePaths.length) return null;

      const [first, ...rest] = result.filePaths;
      for (const extraPath of rest) {
        openFileInSmartWindow(extraPath);
      }
      if (win && !win.isDestroyed()) {
        windowFileMap.set(win, first.toLowerCase());
      }
      return buildFilePayload(first);
    });

    ipcMain.handle("app:set-default-md", async () => {
      try {
        const res = await registerWindowsAssociation();
        if (!res.ok) return res;
        await shell.openExternal(`ms-settings:defaultapps?registeredAppUser=${encodeURIComponent(APP_DISPLAY_NAME)}`);
        return { ok: true };
      } catch (err) {
        return { ok: false, reason: err.message };
      }
    });

    ipcMain.handle("app:export-pdf", async (event, { filename } = {}) => {
      const win = BrowserWindow.fromWebContents(event.sender);
      if (!win || win.isDestroyed()) return { ok: false };
      const { canceled, filePath } = await dialog.showSaveDialog(win, {
        defaultPath: `${stripExt(filename)}.pdf`,
        filters: [{ name: "PDF", extensions: ["pdf"] }]
      });
      if (canceled || !filePath) return { ok: false, canceled: true };
      try {
        const pdfData = await win.webContents.printToPDF({
          printBackground: true,
          pageSize: "A4",
          margins: { marginType: "default" }
        });
        fs.writeFileSync(filePath, pdfData);
        return { ok: true, filePath };
      } catch (err) {
        return { ok: false, reason: err.message };
      }
    });

    ipcMain.handle("app:export-image", async (event, { filename } = {}) => {
      const win = BrowserWindow.fromWebContents(event.sender);
      if (!win || win.isDestroyed()) return { ok: false };
      const { canceled, filePath } = await dialog.showSaveDialog(win, {
        defaultPath: `${stripExt(filename)}.png`,
        filters: [
          { name: "PNG Image", extensions: ["png"] },
          { name: "JPEG Image", extensions: ["jpg", "jpeg"] }
        ]
      });
      if (canceled || !filePath) return { ok: false, canceled: true };

      const wc = win.webContents;
      const isJpg = /\.jpe?g$/i.test(filePath);
      let attachedHere = false;

      try {
        const bounds = await wc.executeJavaScript(`
          (async () => {
            document.body.classList.add("exporting-image");
            await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
            const el = document.documentElement;
            return {
              width: Math.max(el.clientWidth, el.scrollWidth),
              height: Math.max(el.clientHeight, el.scrollHeight)
            };
          })()
        `);

        if (!wc.debugger.isAttached()) {
          wc.debugger.attach("1.3");
          attachedHere = true;
        }

        const params = {
          format: isJpg ? "jpeg" : "png",
          captureBeyondViewport: true,
          fromSurface: true,
          clip: {
            x: 0,
            y: 0,
            width: bounds.width,
            height: bounds.height,
            scale: 2
          }
        };
        if (isJpg) params.quality = 92;

        const { data } = await wc.debugger.sendCommand("Page.captureScreenshot", params);
        fs.writeFileSync(filePath, Buffer.from(data, "base64"));
        return { ok: true, filePath };
      } catch (err) {
        return { ok: false, reason: err.message };
      } finally {
        if (attachedHere && wc.debugger.isAttached()) {
          try { wc.debugger.detach(); } catch {}
        }
        await wc.executeJavaScript('document.body.classList.remove("exporting-image")').catch(() => {});
      }
    });

    ipcMain.handle("app:print", async (event) => {
      const win = BrowserWindow.fromWebContents(event.sender);
      if (!win || win.isDestroyed()) return { ok: false };
      return new Promise((resolve) => {
        win.webContents.print({ silent: false, printBackground: true }, (success, failureReason) => {
          resolve({ ok: success, reason: failureReason });
        });
      });
    });

    ipcMain.on("renderer:ready", (event) => {
      const win = BrowserWindow.fromWebContents(event.sender);
      if (!win || win.isDestroyed()) return;
      const target = pendingFileMap.get(win);
      if (target) {
        pendingFileMap.delete(win);
        sendFileToWindow(win, target);
      }
    });

    const initialFiles = extractFileArgs(process.argv);
    if (initialFiles.length > 0) {
      for (const filePath of initialFiles) {
        createWindow(filePath);
      }
    } else {
      createWindow();
    }
  });

  app.on("window-all-closed", () => {
    app.quit();
  });
}
