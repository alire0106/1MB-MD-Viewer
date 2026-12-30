using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Pipes;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using Microsoft.Win32;

namespace MinimalMDViewer
{
    internal static class NativeMethods
    {
        public const int DWMWA_USE_IMMERSIVE_DARK_MODE = 20;
        public const int DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1 = 19;

        [DllImport("shell32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        public static extern int SetCurrentProcessExplicitAppUserModelID(string AppID);

        [DllImport("shell32.dll")]
        public static extern void SHChangeNotify(uint wEventId, uint uFlags, IntPtr dwItem1, IntPtr dwItem2);

        [DllImport("dwmapi.dll")]
        public static extern int DwmSetWindowAttribute(IntPtr hwnd, int attr, ref int attrValue, int attrSize);

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
        public static extern bool SetDllDirectory(string lpPathName);

        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
        public static extern int GetCurrentPackageFullName(ref int packageFullNameLength, StringBuilder packageFullName);

        [DllImport("user32.dll")]
        public static extern bool SetProcessDPIAware();

        [DllImport("shcore.dll")]
        public static extern int SetProcessDpiAwareness(int value);

        public static bool IsPackagedMsix()
        {
            try
            {
                int len = 0;
                int res = GetCurrentPackageFullName(ref len, null);
                return res == 122; // ERROR_INSUFFICIENT_BUFFER => running in MSIX/AppX
            }
            catch
            {
                return false;
            }
        }

        public static bool IsSystemDarkMode()
        {
            try
            {
                using (var key = Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"))
                {
                    if (key != null)
                    {
                        var val = key.GetValue("AppsUseLightTheme");
                        if (val is int) return ((int)val) == 0;
                    }
                }
            }
            catch { }
            return false;
        }

        public static void ApplyTitleBarTheme(IntPtr hwnd, bool dark)
        {
            int useDark = dark ? 1 : 0;
            if (DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ref useDark, sizeof(int)) != 0)
            {
                DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE_BEFORE_20H1, ref useDark, sizeof(int));
            }
        }
    }

    internal static class RuntimeBootstrap
    {
        public const string AppVersion = "2.0.3";
        public static string AssetsDir { get; private set; }
        public static string IconPath { get; private set; }

        public static void Initialize()
        {
            string exeDir = AppDomain.CurrentDomain.BaseDirectory;
            string localIndex = Path.Combine(exeDir, "index.html");
            if (File.Exists(localIndex) && File.Exists(Path.Combine(exeDir, "Microsoft.Web.WebView2.Core.dll")))
            {
                AssetsDir = exeDir;
                IconPath = Path.Combine(exeDir, "icon.ico");
                return;
            }

            // Single-file portable mode: extract embedded assets/DLLs once to versioned LocalAppData cache
            string cacheDir = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "MinimalMDViewer", "runtime", AppVersion);
            Directory.CreateDirectory(cacheDir);

            string sentinel = Path.Combine(cacheDir, ".ready");
            var asm = Assembly.GetExecutingAssembly();
            var exeInfo = new FileInfo(asm.Location);
            string exeStamp = AppVersion + "|" + exeInfo.Length + "|" + exeInfo.LastWriteTimeUtc.Ticks;
            string[] embeddedFiles = new[]
            {
                "Microsoft.Web.WebView2.Core.dll",
                "Microsoft.Web.WebView2.WinForms.dll",
                "WebView2Loader.dll",
                "index.html",
                "i18n.js",
                "icon.ico"
            };

            bool needExtract = !File.Exists(sentinel) || !string.Equals(File.ReadAllText(sentinel).Trim(), exeStamp, StringComparison.Ordinal);
            if (!needExtract)
            {
                foreach (var f in embeddedFiles)
                {
                    if (!File.Exists(Path.Combine(cacheDir, f))) { needExtract = true; break; }
                }
            }

            if (needExtract)
            {
                foreach (var name in embeddedFiles)
                {
                    using (var stream = asm.GetManifestResourceStream(name))
                    {
                        if (stream == null) continue;
                        string dest = Path.Combine(cacheDir, name);
                        using (var fs = new FileStream(dest, FileMode.Create, FileAccess.Write, FileShare.Read))
                        {
                            stream.CopyTo(fs);
                        }
                    }
                }
                File.WriteAllText(sentinel, exeStamp);
            }

            AssetsDir = cacheDir;
            IconPath = Path.Combine(cacheDir, "icon.ico");
            NativeMethods.SetDllDirectory(cacheDir);

            AppDomain.CurrentDomain.AssemblyResolve += (sender, args) =>
            {
                string simpleName = new AssemblyName(args.Name).Name + ".dll";
                string candidate = Path.Combine(cacheDir, simpleName);
                return File.Exists(candidate) ? Assembly.LoadFrom(candidate) : null;
            };
        }
    }

    internal static class Program
    {
        private const string AppUserModelId = "com.minimal.mdviewer";
        private const string MutexName = "Local\\Suimoin.MinimalMDViewer.SingleInstance";
        private const string PipeName = "Suimoin.MinimalMDViewer.Pipe";

        [STAThread]
        private static int Main(string[] args)
        {
            try { NativeMethods.SetProcessDpiAwareness(2); }
            catch { try { NativeMethods.SetProcessDPIAware(); } catch { } }

            NativeMethods.SetCurrentProcessExplicitAppUserModelID(AppUserModelId);
            RuntimeBootstrap.Initialize();

            var fileArgs = ExtractFileArgs(args);

            bool createdNew;
            using (var mutex = new Mutex(true, MutexName, out createdNew))
            {
                if (!createdNew)
                {
                    SendArgsToPrimaryInstance(fileArgs);
                    return 0;
                }

                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                RunApp(fileArgs);
            }
            return 0;
        }

        // Kept in separate method so WebView2 assemblies are resolved AFTER RuntimeBootstrap.Initialize()
        private static void RunApp(List<string> initialFiles)
        {
            using (var ctx = new MultiWindowContext(initialFiles, PipeName))
            {
                Application.Run(ctx);
            }
        }

        private static List<string> ExtractFileArgs(string[] args)
        {
            var list = new List<string>();
            if (args == null) return list;
            foreach (var raw in args)
            {
                if (string.IsNullOrWhiteSpace(raw) || raw.StartsWith("-")) continue;
                try
                {
                    string full = Path.GetFullPath(raw);
                    if (File.Exists(full)) list.Add(full);
                }
                catch { }
            }
            return list;
        }

        private static void SendArgsToPrimaryInstance(List<string> files)
        {
            try
            {
                using (var client = new NamedPipeClientStream(".", PipeName, PipeDirection.Out))
                {
                    client.Connect(1500);
                    var serializer = new JavaScriptSerializer();
                    byte[] data = Encoding.UTF8.GetBytes(serializer.Serialize(files));
                    client.Write(data, 0, data.Length);
                    client.Flush();
                }
            }
            catch { }
        }
    }

    internal sealed class MultiWindowContext : ApplicationContext
    {
        public static readonly string[] MdExtensions = { ".md", ".markdown", ".mdown", ".mkd" };
        public static readonly string[] PdfExtensions = { ".pdf" };
        public static readonly string[] ImageExtensions = { ".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".svg", ".ico", ".avif" };

        private readonly List<ViewerForm> _windows = new List<ViewerForm>();
        private readonly CancellationTokenSource _cts = new CancellationTokenSource();
        private readonly string _pipeName;
        private readonly SynchronizationContext _uiSync;
        private readonly Task<CoreWebView2Environment> _sharedEnvTask;
        private readonly Icon _appIcon;

        public MultiWindowContext(List<string> initialFiles, string pipeName)
        {
            _pipeName = pipeName;
            _uiSync = SynchronizationContext.Current ?? new WindowsFormsSynchronizationContext();

            if (File.Exists(RuntimeBootstrap.IconPath))
            {
                try { _appIcon = new Icon(RuntimeBootstrap.IconPath); } catch { }
            }

            string userDataFolder = Path.Combine(
                Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                "MinimalMDViewer", "WebView2");
            Directory.CreateDirectory(userDataFolder);
            _sharedEnvTask = CoreWebView2Environment.CreateAsync(null, userDataFolder);

            // Silently register in Windows "Open With" when running as standalone .exe
            if (!NativeMethods.IsPackagedMsix())
            {
                Task.Run(() => { try { RegisterWindowsAssociation(); } catch { } });
            }

            StartPipeListener();

            if (initialFiles != null && initialFiles.Count > 0)
            {
                foreach (var file in initialFiles)
                {
                    OpenFileInSmartWindow(file);
                }
            }
            else
            {
                CreateWindow(null);
            }
        }

        public Task<CoreWebView2Environment> GetSharedEnvironmentAsync()
        {
            return _sharedEnvTask;
        }

        public ViewerForm CreateWindow(string initialFilePath)
        {
            Point? cascadeLocation = null;
            ViewerForm active = Form.ActiveForm as ViewerForm;
            if (active == null && _windows.Count > 0) active = _windows[_windows.Count - 1];
            if (active != null && !active.IsDisposed && active.WindowState == FormWindowState.Normal)
            {
                cascadeLocation = new Point(active.Location.X + 28, active.Location.Y + 28);
            }

            var win = new ViewerForm(this, initialFilePath, _appIcon, cascadeLocation);
            win.FormClosed += (s, e) =>
            {
                _windows.Remove(win);
                if (_windows.Count == 0)
                {
                    ExitThread();
                }
            };
            _windows.Add(win);
            win.Show();
            return win;
        }

        public void OpenFileInSmartWindow(string filePath)
        {
            if (string.IsNullOrWhiteSpace(filePath) || !File.Exists(filePath)) return;
            string norm = filePath.ToLowerInvariant();

            foreach (var w in _windows)
            {
                if (!w.IsDisposed && string.Equals(w.CurrentFileKey, norm, StringComparison.OrdinalIgnoreCase))
                {
                    if (w.WindowState == FormWindowState.Minimized) w.WindowState = FormWindowState.Normal;
                    w.Activate();
                    return;
                }
            }

            foreach (var w in _windows)
            {
                if (!w.IsDisposed && string.IsNullOrEmpty(w.CurrentFileKey))
                {
                    w.OpenFileFromHost(filePath);
                    if (w.WindowState == FormWindowState.Minimized) w.WindowState = FormWindowState.Normal;
                    w.Activate();
                    return;
                }
            }

            CreateWindow(filePath);
        }

        private void StartPipeListener()
        {
            Task.Run(async () =>
            {
                var serializer = new JavaScriptSerializer();
                while (!_cts.IsCancellationRequested)
                {
                    bool needDelay = false;
                    try
                    {
                        using (var server = new NamedPipeServerStream(_pipeName, PipeDirection.In, 4, PipeTransmissionMode.Byte, PipeOptions.Asynchronous))
                        {
                            await server.WaitForConnectionAsync(_cts.Token).ConfigureAwait(false);
                            using (var ms = new MemoryStream())
                            {
                                await server.CopyToAsync(ms).ConfigureAwait(false);
                                string json = Encoding.UTF8.GetString(ms.ToArray());
                                var files = serializer.Deserialize<List<string>>(json) ?? new List<string>();
                                _uiSync.Post(_ =>
                                {
                                    if (files.Count > 0)
                                    {
                                        foreach (var f in files) OpenFileInSmartWindow(f);
                                    }
                                    else
                                    {
                                        CreateWindow(null);
                                    }
                                }, null);
                            }
                        }
                    }
                    catch (OperationCanceledException) { break; }
                    catch { needDelay = true; }
                    if (needDelay) await Task.Delay(150).ConfigureAwait(false);
                }
            });
        }

        public static bool RegisterWindowsAssociation()
        {
            if (NativeMethods.IsPackagedMsix()) return true;

            string exePath = Assembly.GetExecutingAssembly().Location;
            string exeName = Path.GetFileName(exePath);
            string iconPath = File.Exists(RuntimeBootstrap.IconPath) ? RuntimeBootstrap.IconPath : (exePath + ",0");
            string openCmd = "\"" + exePath + "\" \"%1\"";
            const string progId = "MDViewer.Markdown";
            const string appName = "1MB MD Viewer";

            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\" + progId))
            {
                k.SetValue("", "Markdown Document");
            }
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\" + progId + @"\DefaultIcon"))
            {
                k.SetValue("", iconPath);
            }
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\" + progId + @"\shell\open\command"))
            {
                k.SetValue("", openCmd);
            }

            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\Applications\" + exeName))
            {
                k.SetValue("FriendlyAppName", appName);
            }
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\Applications\" + exeName + @"\DefaultIcon"))
            {
                k.SetValue("", iconPath);
            }
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\Applications\" + exeName + @"\shell\open\command"))
            {
                k.SetValue("", openCmd);
            }

            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\MDViewer\Capabilities"))
            {
                k.SetValue("ApplicationName", appName);
                k.SetValue("ApplicationDescription", "Minimalist Markdown, PDF & Image Viewer");
            }
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\RegisteredApplications"))
            {
                k.SetValue(appName, @"Software\MDViewer\Capabilities");
            }

            foreach (var ext in MdExtensions)
            {
                using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\" + ext + @"\OpenWithProgids"))
                {
                    k.SetValue(progId, new byte[0], RegistryValueKind.None);
                }
                using (var k = Registry.CurrentUser.CreateSubKey(@"Software\MDViewer\Capabilities\FileAssociations"))
                {
                    k.SetValue(ext, progId);
                }
            }

            var allExts = new List<string>();
            allExts.AddRange(MdExtensions);
            allExts.Add(".txt");
            allExts.AddRange(PdfExtensions);
            allExts.AddRange(ImageExtensions);
            using (var k = Registry.CurrentUser.CreateSubKey(@"Software\Classes\Applications\" + exeName + @"\SupportedTypes"))
            {
                foreach (var ext in allExts) k.SetValue(ext, "");
            }

            NativeMethods.SHChangeNotify(0x08000000, 0, IntPtr.Zero, IntPtr.Zero);
            return true;
        }

        protected override void Dispose(bool disposing)
        {
            if (disposing)
            {
                _cts.Cancel();
                if (_appIcon != null) _appIcon.Dispose();
            }
            base.Dispose(disposing);
        }
    }

    internal sealed class ViewerForm : Form
    {
        private const string AppHost = "app.minimalmd.local";
        private const string BaseHost = "mdbase.minimalmd.local";

        private readonly MultiWindowContext _context;
        private readonly WebView2 _webView;
        private readonly JavaScriptSerializer _json = new JavaScriptSerializer { MaxJsonLength = 64 * 1024 * 1024 };

        private string _pendingFilePath;
        private string _mappedBaseDir;
        private bool _rendererReady;

        public string CurrentFileKey { get; private set; }

        public ViewerForm(MultiWindowContext context, string initialFilePath, Icon appIcon, Point? cascadeLocation)
        {
            _context = context;
            _pendingFilePath = initialFilePath;
            if (!string.IsNullOrEmpty(initialFilePath))
            {
                CurrentFileKey = initialFilePath.ToLowerInvariant();
            }

            bool dark = NativeMethods.IsSystemDarkMode();
            Color bg = dark ? Color.FromArgb(20, 20, 19) : Color.FromArgb(250, 250, 248);

            Text = string.IsNullOrEmpty(initialFilePath)
                ? "1MB MD Viewer"
                : Path.GetFileName(initialFilePath) + " — 1MB MD Viewer";
            Size = new Size(960, 760);
            MinimumSize = new Size(480, 400);
            BackColor = bg;
            if (appIcon != null) Icon = appIcon;

            if (cascadeLocation.HasValue)
            {
                StartPosition = FormStartPosition.Manual;
                Location = cascadeLocation.Value;
            }
            else
            {
                StartPosition = FormStartPosition.CenterScreen;
            }

            _webView = new WebView2
            {
                Dock = DockStyle.Fill,
                DefaultBackgroundColor = bg
            };
            Controls.Add(_webView);

            HandleCreated += (s, e) => NativeMethods.ApplyTitleBarTheme(Handle, dark);
            Load += async (s, e) => await InitializeWebViewAsync();
        }

        public void OpenFileFromHost(string filePath)
        {
            CurrentFileKey = filePath.ToLowerInvariant();
            if (!_rendererReady || _webView.CoreWebView2 == null)
            {
                _pendingFilePath = filePath;
                return;
            }
            if (EnsureBaseDirMappedAndMaybeReload(filePath))
            {
                return;
            }
            SendFileToRenderer(filePath);
        }

        private bool EnsureBaseDirMappedAndMaybeReload(string filePath)
        {
            if (string.IsNullOrEmpty(filePath) || _webView == null || _webView.CoreWebView2 == null) return false;
            string dirPath = Path.GetDirectoryName(filePath);
            if (string.IsNullOrEmpty(dirPath)) return false;
            if (string.Equals(_mappedBaseDir, dirPath, StringComparison.OrdinalIgnoreCase)) return false;

            _webView.CoreWebView2.SetVirtualHostNameToFolderMapping(
                BaseHost,
                dirPath,
                CoreWebView2HostResourceAccessKind.Allow);
            _mappedBaseDir = dirPath;
            _pendingFilePath = filePath;
            _rendererReady = false;
            _webView.CoreWebView2.Reload();
            return true;
        }

        private async Task InitializeWebViewAsync()
        {
            try
            {
                var env = await _context.GetSharedEnvironmentAsync();
                await _webView.EnsureCoreWebView2Async(env);
            }
            catch (WebView2RuntimeNotFoundException)
            {
                var res = MessageBox.Show(
                    "Minimal MD Viewer requires Microsoft Edge WebView2 Runtime.\n\nOpen Microsoft's official download page?",
                    "WebView2 Runtime Required",
                    MessageBoxButtons.YesNo,
                    MessageBoxIcon.Information);
                if (res == DialogResult.Yes)
                {
                    try { Process.Start("https://developer.microsoft.com/microsoft-edge/webview2/"); } catch { }
                }
                Close();
                return;
            }
            catch (Exception ex)
            {
                MessageBox.Show("Failed to initialize viewer:\n\n" + ex.Message, "Minimal MD Viewer", MessageBoxButtons.OK, MessageBoxIcon.Error);
                Close();
                return;
            }

            var core = _webView.CoreWebView2;
            core.Settings.AreDefaultContextMenusEnabled = true;
            core.Settings.AreDevToolsEnabled = false;
            core.Settings.IsStatusBarEnabled = false;
            core.Settings.IsZoomControlEnabled = true;

            core.SetVirtualHostNameToFolderMapping(
                AppHost,
                RuntimeBootstrap.AssetsDir,
                CoreWebView2HostResourceAccessKind.Allow);

            // Pre-map initial file's directory BEFORE first Navigate so WebView2 activates the mapping immediately
            if (!string.IsNullOrEmpty(_pendingFilePath))
            {
                string initDir = Path.GetDirectoryName(_pendingFilePath);
                if (!string.IsNullOrEmpty(initDir) && Directory.Exists(initDir))
                {
                    core.SetVirtualHostNameToFolderMapping(
                        BaseHost,
                        initDir,
                        CoreWebView2HostResourceAccessKind.Allow);
                    _mappedBaseDir = initDir;
                }
            }

            core.DocumentTitleChanged += (s, e) =>
            {
                if (!string.IsNullOrWhiteSpace(core.DocumentTitle))
                {
                    Text = core.DocumentTitle;
                }
            };

            core.NewWindowRequested += (s, e) =>
            {
                e.Handled = true;
                OpenExternalUrl(e.Uri);
            };

            core.NavigationStarting += (s, e) =>
            {
                if (string.IsNullOrEmpty(e.Uri)) return;
                if (e.Uri.StartsWith("https://" + AppHost + "/", StringComparison.OrdinalIgnoreCase) ||
                    e.Uri.StartsWith("https://" + BaseHost + "/", StringComparison.OrdinalIgnoreCase) ||
                    e.Uri.StartsWith("blob:", StringComparison.OrdinalIgnoreCase) ||
                    e.Uri.Equals("about:blank", StringComparison.OrdinalIgnoreCase))
                {
                    return;
                }
                e.Cancel = true;
                OpenExternalUrl(e.Uri);
            };

            core.WebMessageReceived += OnWebMessageReceived;

            // Inject compatible window.mdApp bridge before index.html executes
            string bridgeScript = @"
(() => {
  if (window.mdApp) return;
  let nextId = 1;
  const pending = new Map();
  const fileListeners = [];

  window.chrome.webview.addEventListener('message', (e) => {
    const msg = typeof e.data === 'string' ? JSON.parse(e.data) : e.data;
    if (!msg) return;
    if (msg.type === 'rpc-response' && pending.has(msg.id)) {
      const { resolve } = pending.get(msg.id);
      pending.delete(msg.id);
      resolve(msg.result);
    } else if (msg.type === 'open-markdown') {
      for (const cb of fileListeners) cb(msg.payload);
    }
  });

  function invoke(method, args) {
    return new Promise((resolve) => {
      const id = nextId++;
      pending.set(id, { resolve });
      window.chrome.webview.postMessage(JSON.stringify({ type: 'rpc', id, method, args: args || {} }));
    });
  }

  window.mdApp = {
    openFile: () => invoke('dialog:open-markdown'),
    setDefaultMd: () => invoke('app:set-default-md'),
    exportPdf: (filename) => invoke('app:export-pdf', { filename }),
    exportImage: (filename) => invoke('app:export-image', { filename }),
    printDoc: () => invoke('app:print'),
    setTheme: (isDark) => window.chrome.webview.postMessage(JSON.stringify({ type: 'theme', dark: !!isDark })),
    onFileOpened: (cb) => { fileListeners.push(cb); },
    ready: () => window.chrome.webview.postMessage(JSON.stringify({ type: 'ready' }))
  };
})();
";
            await core.AddScriptToExecuteOnDocumentCreatedAsync(bridgeScript);
            core.Navigate("https://" + AppHost + "/index.html");
        }

        private async void OnWebMessageReceived(object sender, CoreWebView2WebMessageReceivedEventArgs e)
        {
            try
            {
                string raw = e.TryGetWebMessageAsString();
                var msg = _json.Deserialize<Dictionary<string, object>>(raw);
                if (msg == null || !msg.ContainsKey("type")) return;

                string type = Convert.ToString(msg["type"]);
                if (type == "ready")
                {
                    _rendererReady = true;
                    if (!string.IsNullOrEmpty(_pendingFilePath))
                    {
                        string target = _pendingFilePath;
                        if (EnsureBaseDirMappedAndMaybeReload(target))
                        {
                            return;
                        }
                        _pendingFilePath = null;
                        SendFileToRenderer(target);
                    }
                    return;
                }

                if (type == "theme")
                {
                    bool isDark = msg.ContainsKey("dark") && Convert.ToBoolean(msg["dark"]);
                    ApplyWindowTheme(isDark);
                    return;
                }

                if (type == "drop-files")
                {
                    var droppedPaths = new List<string>();
                    if (e.AdditionalObjects != null)
                    {
                        foreach (var obj in e.AdditionalObjects)
                        {
                            var wvFile = obj as CoreWebView2File;
                            if (wvFile != null && !string.IsNullOrEmpty(wvFile.Path) && File.Exists(wvFile.Path))
                            {
                                droppedPaths.Add(wvFile.Path);
                            }
                        }
                    }
                    if (droppedPaths.Count > 0)
                    {
                        OpenFileFromHost(droppedPaths[0]);
                        for (int i = 1; i < droppedPaths.Count; i++)
                        {
                            _context.OpenFileInSmartWindow(droppedPaths[i]);
                        }
                    }
                    return;
                }

                if (type == "rpc")
                {
                    int id = Convert.ToInt32(msg["id"]);
                    string method = Convert.ToString(msg["method"]);
                    var args = msg.ContainsKey("args") ? msg["args"] as Dictionary<string, object> : null;
                    object result = await HandleRpcAsync(method, args);
                    PostToWeb(new Dictionary<string, object>
                    {
                        { "type", "rpc-response" },
                        { "id", id },
                        { "result", result }
                    });
                }
            }
            catch { }
        }

        private async Task<object> HandleRpcAsync(string method, Dictionary<string, object> args)
        {
            switch (method)
            {
                case "dialog:open-markdown":
                    return HandleOpenDialog();
                case "app:set-default-md":
                    return HandleSetDefaultMd();
                case "app:export-pdf":
                    return await HandleExportPdfAsync(args != null && args.ContainsKey("filename") ? Convert.ToString(args["filename"]) : "document");
                case "app:export-image":
                    return await HandleExportImageAsync(args != null && args.ContainsKey("filename") ? Convert.ToString(args["filename"]) : "document");
                case "app:print":
                    _webView.CoreWebView2.ShowPrintUI(CoreWebView2PrintDialogKind.System);
                    return new Dictionary<string, object> { { "ok", true } };
                default:
                    return null;
            }
        }

        private object HandleOpenDialog()
        {
            using (var dlg = new OpenFileDialog())
            {
                dlg.Multiselect = true;
                dlg.Filter =
                    "Markdown / PDF / Images|*.md;*.markdown;*.mdown;*.mkd;*.txt;*.pdf;*.png;*.jpg;*.jpeg;*.gif;*.webp;*.bmp;*.svg;*.ico;*.avif|" +
                    "Markdown|*.md;*.markdown;*.mdown;*.mkd;*.txt|" +
                    "PDF|*.pdf|" +
                    "Images|*.png;*.jpg;*.jpeg;*.gif;*.webp;*.bmp;*.svg;*.ico;*.avif|" +
                    "All Files|*.*";

                if (dlg.ShowDialog(this) != DialogResult.OK || dlg.FileNames.Length == 0)
                    return null;

                string first = dlg.FileNames[0];
                for (int i = 1; i < dlg.FileNames.Length; i++)
                {
                    _context.OpenFileInSmartWindow(dlg.FileNames[i]);
                }

                CurrentFileKey = first.ToLowerInvariant();
                if (EnsureBaseDirMappedAndMaybeReload(first))
                {
                    return null;
                }
                return BuildFilePayload(first);
            }
        }

        private object HandleSetDefaultMd()
        {
            try
            {
                MultiWindowContext.RegisterWindowsAssociation();
                Process.Start("ms-settings:defaultapps?registeredAppUser=" + Uri.EscapeDataString("1MB MD Viewer"));
                return new Dictionary<string, object> { { "ok", true } };
            }
            catch (Exception ex)
            {
                return new Dictionary<string, object> { { "ok", false }, { "reason", ex.Message } };
            }
        }

        private async Task<object> HandleExportPdfAsync(string filename)
        {
            using (var dlg = new SaveFileDialog())
            {
                dlg.FileName = StripExt(filename) + ".pdf";
                dlg.Filter = "PDF (*.pdf)|*.pdf";
                if (dlg.ShowDialog(this) != DialogResult.OK || string.IsNullOrEmpty(dlg.FileName))
                    return new Dictionary<string, object> { { "ok", false }, { "canceled", true } };

                var prevScheme = _webView.CoreWebView2.Profile.PreferredColorScheme;
                try
                {
                    _webView.CoreWebView2.Profile.PreferredColorScheme = CoreWebView2PreferredColorScheme.Light;
                    var settings = _webView.CoreWebView2.Environment.CreatePrintSettings();
                    settings.ShouldPrintBackgrounds = true;
                    settings.ShouldPrintHeaderAndFooter = false;
                    settings.MarginTop = 0.7;
                    settings.MarginBottom = 0.7;
                    settings.MarginLeft = 0.7;
                    settings.MarginRight = 0.7;
                    bool ok = await _webView.CoreWebView2.PrintToPdfAsync(dlg.FileName, settings);
                    return new Dictionary<string, object> { { "ok", ok }, { "filePath", dlg.FileName } };
                }
                catch (Exception ex)
                {
                    return new Dictionary<string, object> { { "ok", false }, { "reason", ex.Message } };
                }
                finally
                {
                    try { _webView.CoreWebView2.Profile.PreferredColorScheme = prevScheme; } catch { }
                }
            }
        }

        private async Task<object> HandleExportImageAsync(string filename)
        {
            using (var dlg = new SaveFileDialog())
            {
                dlg.FileName = StripExt(filename) + ".png";
                dlg.Filter = "PNG Image (*.png)|*.png|JPEG Image (*.jpg;*.jpeg)|*.jpg;*.jpeg";
                if (dlg.ShowDialog(this) != DialogResult.OK || string.IsNullOrEmpty(dlg.FileName))
                    return new Dictionary<string, object> { { "ok", false }, { "canceled", true } };

                string savePath = dlg.FileName;
                bool isJpg = savePath.EndsWith(".jpg", StringComparison.OrdinalIgnoreCase) ||
                             savePath.EndsWith(".jpeg", StringComparison.OrdinalIgnoreCase);

                var core = _webView.CoreWebView2;
                object result;
                try
                {
                    await core.ExecuteScriptAsync("document.body.classList.add('exporting-image')");
                    await Task.Delay(80);
                    string boundsJson = await core.ExecuteScriptAsync(
                        "JSON.stringify({ width: Math.max(document.documentElement.clientWidth, document.documentElement.scrollWidth), height: Math.max(document.documentElement.clientHeight, document.documentElement.scrollHeight) })");

                    string unescaped = _json.Deserialize<string>(boundsJson);
                    var bounds = _json.Deserialize<Dictionary<string, object>>(unescaped);
                    double width = Convert.ToDouble(bounds["width"]);
                    double height = Convert.ToDouble(bounds["height"]);

                    var clip = new Dictionary<string, object>
                    {
                        { "x", 0 },
                        { "y", 0 },
                        { "width", width },
                        { "height", height },
                        { "scale", 2 }
                    };
                    var cdpParams = new Dictionary<string, object>
                    {
                        { "format", isJpg ? "jpeg" : "png" },
                        { "captureBeyondViewport", true },
                        { "fromSurface", true },
                        { "clip", clip }
                    };
                    if (isJpg) cdpParams["quality"] = 92;

                    string resJson = await core.CallDevToolsProtocolMethodAsync("Page.captureScreenshot", _json.Serialize(cdpParams));
                    var resObj = _json.Deserialize<Dictionary<string, object>>(resJson);
                    string b64 = Convert.ToString(resObj["data"]);
                    File.WriteAllBytes(savePath, Convert.FromBase64String(b64));

                    result = new Dictionary<string, object> { { "ok", true }, { "filePath", savePath } };
                }
                catch (Exception ex)
                {
                    result = new Dictionary<string, object> { { "ok", false }, { "reason", ex.Message } };
                }
                try { await core.ExecuteScriptAsync("document.body.classList.remove('exporting-image')"); } catch { }
                return result;
            }
        }

        private void ApplyWindowTheme(bool isDark)
        {
            Color bg = isDark ? Color.FromArgb(20, 20, 19) : Color.FromArgb(250, 250, 248);
            BackColor = bg;
            if (_webView != null) _webView.DefaultBackgroundColor = bg;
            if (IsHandleCreated) NativeMethods.ApplyTitleBarTheme(Handle, isDark);
            try
            {
                if (_webView != null && _webView.CoreWebView2 != null && _webView.CoreWebView2.Profile != null)
                {
                    _webView.CoreWebView2.Profile.PreferredColorScheme = isDark
                        ? CoreWebView2PreferredColorScheme.Dark
                        : CoreWebView2PreferredColorScheme.Light;
                }
            }
            catch { }
        }

        private void SendFileToRenderer(string filePath)
        {
            try
            {
                var payload = BuildFilePayload(filePath);
                PostToWeb(new Dictionary<string, object>
                {
                    { "type", "open-markdown" },
                    { "payload", payload }
                });
            }
            catch (Exception ex)
            {
                MessageBox.Show(filePath + "\n\n" + ex.Message, "Cannot open file", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private Dictionary<string, object> BuildFilePayload(string filePath)
        {
            string ext = Path.GetExtension(filePath).ToLowerInvariant();
            string name = Path.GetFileName(filePath);
            long size = new FileInfo(filePath).Length;

            if (Array.IndexOf(MultiWindowContext.PdfExtensions, ext) >= 0)
            {
                return new Dictionary<string, object>
                {
                    { "kind", "pdf" },
                    { "name", name },
                    { "size", size },
                    { "fileUrl", RegisterLocalFileUrl(filePath) }
                };
            }

            if (Array.IndexOf(MultiWindowContext.ImageExtensions, ext) >= 0)
            {
                return new Dictionary<string, object>
                {
                    { "kind", "image" },
                    { "name", name },
                    { "size", size },
                    { "fileUrl", RegisterLocalFileUrl(filePath) }
                };
            }

            return new Dictionary<string, object>
            {
                { "kind", "markdown" },
                { "name", name },
                { "size", size },
                { "baseUrl", RegisterLocalDirUrl(Path.GetDirectoryName(filePath)) },
                { "content", File.ReadAllText(filePath, Encoding.UTF8) }
            };
        }

        private string RegisterLocalDirUrl(string dirPath)
        {
            if (string.IsNullOrEmpty(dirPath) || _webView == null || _webView.CoreWebView2 == null) return "";
            if (!string.Equals(_mappedBaseDir, dirPath, StringComparison.OrdinalIgnoreCase))
            {
                _webView.CoreWebView2.SetVirtualHostNameToFolderMapping(
                    BaseHost,
                    dirPath,
                    CoreWebView2HostResourceAccessKind.Allow);
                _mappedBaseDir = dirPath;
            }
            return "https://" + BaseHost + "/";
        }

        private string RegisterLocalFileUrl(string filePath)
        {
            string baseUrl = RegisterLocalDirUrl(Path.GetDirectoryName(filePath));
            return baseUrl + Uri.EscapeDataString(Path.GetFileName(filePath));
        }

        private void PostToWeb(object obj)
        {
            if (_webView == null || _webView.CoreWebView2 == null) return;
            _webView.CoreWebView2.PostWebMessageAsJson(_json.Serialize(obj));
        }

        private static string StripExt(string name)
        {
            if (string.IsNullOrWhiteSpace(name)) return "document";
            string s = Path.GetFileNameWithoutExtension(name);
            return string.IsNullOrWhiteSpace(s) ? "document" : s;
        }

        private static void OpenExternalUrl(string url)
        {
            if (string.IsNullOrWhiteSpace(url)) return;
            if (url.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
                url.StartsWith("https://", StringComparison.OrdinalIgnoreCase) ||
                url.StartsWith("mailto:", StringComparison.OrdinalIgnoreCase))
            {
                try { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); } catch { }
            }
        }

        private static string GetMimeType(string ext)
        {
            switch ((ext ?? "").ToLowerInvariant())
            {
                case ".pdf": return "application/pdf";
                case ".png": return "image/png";
                case ".jpg":
                case ".jpeg": return "image/jpeg";
                case ".gif": return "image/gif";
                case ".webp": return "image/webp";
                case ".bmp": return "image/bmp";
                case ".svg": return "image/svg+xml";
                case ".ico": return "image/x-icon";
                case ".avif": return "image/avif";
                default: return "application/octet-stream";
            }
        }
    }
}
