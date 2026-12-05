# Language selector

The AyoUP glass cabochon control, vector flag artwork and client-side title
bar are reused in AyoMONITOR. Existing language order, translations and
session/configuration logic are retained. The currently active language
has a permanent accent rim. Hover displays the native and translated name;
leaving restores the current language label. A click accepts immediately,
and closing or Escape leaves settings unchanged. The silver orbit is scoped
to sidebar buttons and language cabochons.

The original AyoUP rendering is QWidget/QPainter/QSvgRenderer, not QML.
It requires no GPU or network resources. All flag artwork and its license
are bundled in assets/icons and included by the existing packaging spec.

Run the unittest suite and inspect all six themes, keyboard navigation and
Wayland window movement on real hardware.