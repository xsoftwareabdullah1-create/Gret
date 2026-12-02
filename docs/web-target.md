# Gret offline browser target

The creator-approved source statement is:

```gret
void {
    button(input(click))
}
```

Run `gret path/to/file.grt`. When the program contains `button(input(click))`, Gret writes a sibling `.html` file (for example, `p.grt` creates `p.html`). Open that HTML file in a browser; it is self-contained and works offline. The button is a native HTML form button. Clicking it navigates to a local fragment and reveals `Button clicked` using CSS. The generated page has no JavaScript and loads no network resources.

You can also force HTML generation for a source file without a button by running `gret web path/to/file.grt`.

The browser target currently supports Gret text output, arithmetic output, and the initial button instruction. It is a static HTML target, not yet a general-purpose GUI toolkit or a WebAssembly backend.

The bytecode format uses opcode 3 for the creator-approved button instruction. The C++ VM recognizes the opcode and explains that GUI instructions must be rendered with the web target; it does not attempt to open a browser.
