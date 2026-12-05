# Sidebar material lab

A standalone developer experiment derived from AyoUP's
`experiment/sidebar-materials:ayoup_texture_lab.py`. It runs the normal
AyoMONITOR interface, including Qt Quick CPU/history panels, and overrides
only the narrow sidebar's live stylesheet.

```bash
python3 ayomonitor_texture_lab.py
```

- F6: next material
- Shift+F6: previous material
- F7: original theme

Variants: original theme, brushed aluminium, brushed titanium, brushed copper,
carbon fibre, matte ceramic, black stone. The first material is aluminium.
Texture images are generated on demand, cached in a temporary directory, and
removed on exit. No texture selection is persisted, and the normal launcher,
icons, sidebar geometry and production theme definitions are unchanged.
The existing application settings dialogs retain their normal behavior.

This experiment uses the original AyoUP static texture technique, not its later
production carbon shader. Select a material before implementing a production
renderer. Real visual comparison and performance testing are still required.
