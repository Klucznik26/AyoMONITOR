# Localization audit — AyoMONITOR 1.9.0

Date: 2026-12-05. Baseline: `6dbbeee87347a32f0c924e0588113961018b9f0a`.

## Findings and remediation

- 49 distinct selectable locale codes, 49 matching JSON files, 96 keys per file (4,704 entries).
- All original files were structurally complete, but 47 of 48 non-English locales contained English copies of essential monitor labels and messages. Seven locales also retained an English application title and description.
- Reworked monitor-specific labels and descriptions for all 49 locales; localized shared UI labels and all language names using the existing AyoUP catalog at commit `c045f8035965cfe36628e8f23744eb2a168b67f6`. Existing CPU/GPU/RAM/VRAM/SWAP abbreviations, OK, technical loanwords and tool names are intentional.
- Retained legacy lang_ee and lang_gr aliases with the same values as lang_et and lang_el to avoid breaking consumers. Serbian labels and shared theme names use Cyrillic consistently; Hindi uses its native display name.
- All seven theme labels remain available in the shared catalog. Titles contain the current 1.9.0 version and continue to follow APP_VERSION at runtime.
- Added regression checks for exact locale inventory, unique nonempty keys, language names, legacy aliases, known English-copy regressions and complete shared themes. The GUI smoke test now switches through all 49 locales.

## Verification and release gate

The generated catalogs were checked for 96 nonempty string keys before writing. The new automated tests and real Qt rendering have not yet been executed in the development environment. The remediation is AI-assisted, not native-speaker certification. Complete contextual linguistic review (especially low-resource languages), visual checks of fonts/clipping, and a fresh full test run remain required under RELEASE_CHECKLIST.md. No version bump, release tag changes, or replacement of the published AppImage is included.

Commands:

```bash
python3 -m unittest tests.test_localization_audit -v
QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python3 -m unittest discover -s tests -v
```
