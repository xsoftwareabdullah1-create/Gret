# Gret native Android target

The creator-approved source statement is:

```gret
void {
    button(input(click))
}
```

On Android, run the source with `gret path/to/file.grt`. Gret launches the installed `com.gret.runtime/.MainActivity` companion application through Android Activity Manager. The companion renders native Android widgets; clicking the button displays **Button clicked**.

No HTML file is generated. No browser, JavaScript runtime, network connection, or web target is involved.

The Python bootstrap frontend currently launches this native target. The standalone C++ VM validates bytecode but does not yet create Android UI windows itself.
