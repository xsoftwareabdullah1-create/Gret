const vscode = require("vscode");
const path = require("path");

function getPython() {
  return vscode.workspace.getConfiguration("gret").get("pythonPath", "python3").trim() || "python3";
}

function getVm() {
  return vscode.workspace.getConfiguration("gret").get("vmPath", "gret-vm").trim() || "gret-vm";
}

function activeFile() {
  const editor = vscode.window.activeTextEditor;
  if (!editor) {
    vscode.window.showErrorMessage("Open a .grt file first.");
    return null;
  }
  const file = editor.document.uri.fsPath;
  if (!file.endsWith(".grt")) {
    vscode.window.showErrorMessage("The active file must use the .grt extension.");
    return null;
  }
  return file;
}

function quote(value) {
  return "'" + String(value).replace(/'/g, "'\\''") + "'";
}

function runCommand(command, args, title, cwd) {
  const terminal = vscode.window.createTerminal({ name: title, cwd });
  terminal.show();
  terminal.sendText([quote(command), ...args.map(quote)].join(" "));
}

function activate(context) {
  const compiler = path.join(context.extensionPath, "compiler", "gret.py");
  context.subscriptions.push(
    vscode.commands.registerCommand("gret.runFile", () => {
      const file = activeFile();
      if (file) runCommand(getPython(), [compiler, "run", file], "Gret Interpreter", path.dirname(file));
    }),
    vscode.commands.registerCommand("gret.compileFile", () => {
      const file = activeFile();
      if (file) runCommand(getPython(), [compiler, "compile", file], "Gret Compiler", path.dirname(file));
    }),
    vscode.commands.registerCommand("gret.runBytecode", () => {
      const file = activeFile();
      if (file) runCommand(getPython(), [compiler, "exec", file.replace(/\\.grt$/, ".grbc")], "Gret Bytecode Interpreter", path.dirname(file));
    }),
    vscode.commands.registerCommand("gret.runNativeVm", () => {
      const file = activeFile();
      if (file) runCommand(getVm(), [file.replace(/\\.grt$/, ".grbc")], "Gret C++ VM", path.dirname(file));
    })
  );
}

function deactivate() {}
module.exports = { activate, deactivate };
