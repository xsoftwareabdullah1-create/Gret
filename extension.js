const vscode = require("vscode");
const path = require("path");

function getExecutable() {
  return vscode.workspace.getConfiguration("gret").get("executablePath", "gret").trim() || "gret";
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

function runGret(args, title, cwd) {
  const terminal = vscode.window.createTerminal({ name: title, cwd });
  terminal.show();
  terminal.sendText([quote(getExecutable()), ...args.map(quote)].join(" "));
}

function activate(context) {
  context.subscriptions.push(
    vscode.commands.registerCommand("gret.runFile", () => {
      const file = activeFile();
      if (file) runGret(["run", file], "Gret Run", path.dirname(file));
    }),
    vscode.commands.registerCommand("gret.compileFile", () => {
      const file = activeFile();
      if (file) runGret(["compile", file], "Gret Compile", path.dirname(file));
    }),
    vscode.commands.registerCommand("gret.transpileFile", () => {\n      const file = activeFile();\n      if (file) runGret(["transpile", file], "Gret JavaScript Transpile", path.dirname(file));\n    }),\n    vscode.commands.registerCommand("gret.runBytecode", () => {
      const file = activeFile();
      if (file) {
        const bytecode = file.replace(/\.grt$/, ".grbc");
        runGret(["exec", bytecode], "Gret Bytecode", path.dirname(file));
      }
    })
  );
}

function deactivate() {}
module.exports = { activate, deactivate };
