### Tool name

Testing a Win32 package in Windows Sandbox before you upload it

### Link

https://brycessanders-a11y.github.io/articles/win32-sandbox-package-testing.html

### Author or maintainer

Bryce Sanders

### Category

packaging

### Type

guide

### What problem does it solve?

A Win32 package is not tested just because the installer exits 0. The guide shows how to prove it in Windows Sandbox with four assertions: detection is false on a clean machine, the install command exits with a code Intune accepts (0, 1707, 3010, 1641), detection is true afterwards, and the uninstall succeeds and detection goes false again. It includes the .wsb, a PowerShell runner that records each assertion, and the things the sandbox cannot prove.

### Anything else?

This is the same guide that was added and then reversed in #14 because it was hosted on a commercial product's site. Following the note in that thread, it now lives on my personal blog and the product is reduced to a one-line end disclosure. I am the author and I build NorahPacker, a commercial Intune packaging tool; everything in the guide works by hand without it. No other entry covers sandbox-testing Win32 packages before upload.

### Before submitting

- [x] The link works and points at the canonical project page.
- [x] This is a free or community/open-source project (a free-to-read guide on a personal blog).
- [x] It is not already in the list.
