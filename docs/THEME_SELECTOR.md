# Theme selector

The theme picker uses the same glass cabochon and client-side title bar
as AyoUP and the AyoMONITOR language selector. Six existing themes are
arranged in two rows of three. Original AyoUP SVG symbols are reused;
dark and creative backgrounds reflect AyoMONITOR's green and orange palettes.

Hover previews the selected palette inside the dialog only. Leaving
restores the tentative choice. Clicking selects a theme; Apply emits
the existing signal and updates the main window via its normal controller.
Closing or Escape does not modify the configuration. The silver orbit
also covers the cabochons and Apply button, only during hover.

No theme definitions, default theme, or persistent configuration format
have changed. Rendering uses the shared QWidget/QPainter/QSvgRenderer
component, not an additional Qt Quick scene. Run the unittest suite and
verify visual appearance and input handling on the target desktop.
