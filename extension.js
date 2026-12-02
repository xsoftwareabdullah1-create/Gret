const vscode = require("vscode");
const path = require("path");
const fs = require("fs");

function getToolchainPath() {
  const config = vscode.workspace.getConfiguration("gret");
  const configured = config.get("toolchainPath", "").trim();
  if (configured) return configured;
  const folder = vscode.workspace.workspaceFolders?.[0];
  if (!folder) return null;
  return path.join(folder.uri.fsPath, "gret.py");
}

function runInTerminal(args, title) {
  const python = vscode.workspace.getConfiguration("gret").get("pythonPath", "python3");
  const script = getToolchainPath();
  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    vscode.window.showErrorMessage("Open a .grt file first.");
    return;
  }
  const file = editor.document.uri.fsPath;
  if (!file.endsWith(".grt")) {
    vscode.window.showErrorMessage("The active file must use the .grt extension.");
    return;
  }
  if (!script || !fs.existsSync(script)) {
    vscode.window.showErrorMessage("Cannot find gret.py. Open the Gret toolchain folder or set gret.toolchainPath.");
    return;
  }
  const terminal = vscode.window.createTerminal({ name: title, cwd: path.dirname(file) });
  terminal.show();
  const quoted = value => "'" + String(value).replace(/'/g, "'\\''") + "'";
  terminal.sendText([quoted(python), quoted(script), ...args.map(quoted)].join(" "));
}

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand("gret.runFile", () => runInTerminal(["run", vscode.window.activeTextEditor?.document.uri.fsPath || ""], "Gret Run")),
    vscode.commands.registerCommand("gret.compileFile", () => {
      const compiler = vscode.workspace.getConfiguration("gret").get("compilerPath", "g++");
      runInTerminal(["compile", vscode.window.activeTextEditor?.document.uri.fsPath || "", "--cxx", compiler, "-o", "gret_program"], "Gret Compile");
    })
  );
}

function deactivate() {}
module.exports = { activate, deactivate };
