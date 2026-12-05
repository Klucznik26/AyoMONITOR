# Ayo shared themes

AyoUP is the reference palette source, pinned to baa9b466e2d1d6a5b2e89220adef6de4c76a3db7.
AyoMONITOR copies all seven palette dictionaries and derives the few
monitor-specific compatibility tokens. The glass cabochon artwork and
4+3 arrangement match AyoUP. Theme codes: dark, light, creative, relax,
arctic, system, emerald. System uses the desktop palette. Monitor
temperature/load semantics, clock, titanium sidebar and signature
remain independent of the selected application palette.

Existing pre-schema-2 dark selections migrate to emerald once; a later
explicit dark selection is retained. New configurations default to emerald.
Other existing theme IDs remain unchanged, but their palettes become
the common AyoUP palettes. Migration preserves unrelated configuration.
Theme names are synchronized from AyoUP in assets/ayo_theme_names.json.
No other Ayo repository is modified by this change.

Run the unittest suite and verify the seven themes on a real desktop.
