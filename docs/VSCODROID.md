# Using Gret in VSCodroid (Android)

## 1. Install the Gret extension

1. Download the `gret-language-0.4.0.vsix` artifact from the latest successful Gret CI run.
2. Open VSCodroid.
3. Open Extensions and choose the install-from-VSIX option, if present in your installed VSCodroid build.
4. Select the downloaded VSIX and reload the editor.

The extension registers the `.grt` language, syntax highlighting, and these commands:

- Gret: Run Current File
- Gret: Run in Native Android Window
- Gret: Compile Current File
- Gret: Run Gret Bytecode
- Gret: Run Bytecode with C++ VM

## 2. Prepare the Android terminal

In the VSCodroid integrated terminal (or the Termux environment used by VSCodroid), install the toolchain:

```sh
pkg update
pkg install git python cmake clang
git clone https://github.com/xsoftwareabdullah1-create/Gret.git
cd Gret
bash scripts/install-termux.sh
python -m unittest discover -s tests -v
cmake -S . -B build
cmake --build build
```

After installing the command, run a Gret source file directly from any working directory:

```sh
gret examples/hello.grt
python compiler/gret.py compile examples/hello.grt
./build/gret-vm examples/hello.grbc
```

## 3. Configure the extension

Open the Command Palette and choose **Preferences: File Icon Theme → Gret File Icons** once. Then every `.grt` file will show the Gret icon. The `.grt` extension is automatically detected as Gret source.

Open Settings and search for `Gret`:

- `gret.vmPath`: set to the absolute path of the compiled VM. For a clone at the Termux home directory, the path is commonly `/data/data/com.termux/files/home/Gret/build/gret-vm`; use the actual path shown by `pwd` on your device.

The C++ VM command runs the already compiled `.grbc` file. Use **Gret: Compile Current File** first, then **Gret: Run Bytecode with C++ VM**.

## Notes

- The extension launches `gret filename.grt` in the editor's integrated terminal. The installed Gret command must be visible on that terminal's PATH.
- This integration does not bundle a Python interpreter or ARM64 VM binary inside the VSIX.
- VSCodroid's exact VSIX installation UI and terminal environment vary by build. Verify them on the installed APK; successful desktop VS Code packaging alone does not prove device compatibility.
- Gret's current language features remain limited to the creator-approved output and arithmetic syntax.


## 4. Run Gret in a native Android window

1. Download the `gret-native-android-runtime` artifact from a successful Gret CI run.
2. Install `app-debug.apk` on the same Android device as VSCodroid/Termux.
3. Open a `.grt` file containing the creator-defined button statement and choose **Gret: Run in Native Android Window** (or **Gret: Run Current File**).

The Gret compiler starts the companion Activity through Android's `am` command. Android renders a real native Button widget. Clicking it displays **Button clicked**. No HTML file, browser, network, or JavaScript is used.

## 5. Gret comments and terminal REPL

The comment marker is `~~~`; everything after it on the same line is ignored. In the integrated terminal, run `gret` with no filename to enter the interactive REPL. Enter a complete `void { ... }` block. Type `exit` or `quit` to leave. To preview a button, save the program as a `.grt` file and run `gret filename.grt`; then run it in the Android environment to open the native Gret window.
