const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("mdApp", {
  openFile: () => ipcRenderer.invoke("dialog:open-markdown"),
  setDefaultMd: () => ipcRenderer.invoke("app:set-default-md"),
  exportPdf: (filename) => ipcRenderer.invoke("app:export-pdf", { filename }),
  exportImage: (filename) => ipcRenderer.invoke("app:export-image", { filename }),
  printDoc: () => ipcRenderer.invoke("app:print"),
  onFileOpened: (callback) => {
    ipcRenderer.on("open-markdown", (_event, payload) => callback(payload));
  },
  ready: () => ipcRenderer.send("renderer:ready")
});
