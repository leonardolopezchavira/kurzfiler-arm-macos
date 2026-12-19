# KurzFiler for macOS

KurzFiler for macOS is a file manager for the **Kurzweil K2000, K2500 and K2600** instruments. It is a new version of the original KurzFiler program. It operates natively on Mac computers with Apple Silicon. It does not use Java.

KurzFiler for macOS can do these tasks:

- Open and save `.krz`, `.k25` and `.k26` files.
- Change WAV and AIFF audio into K2000 samples.
- Make programs and keymaps from these samples.

![KurzFiler shows a sample and its waveform](docs/screenshot-sample.png)

## Functions

KurzFiler for macOS has all the functions of the original KurzFiler (versions 1.1d and 1.2):

- Open, join and save Kurzweil files. Use **Save As** to save a file for the K2000 (`.krz`), the K2500 (`.k25`) or the K2600 (`.k26`). When you save a file for an older instrument, KurzFiler removes the program functions that the older instrument does not have.
- Import audio files as samples. KurzFiler accepts these formats:
  - **WAV**: 8-bit, 16-bit, 24-bit and floating point, mono and stereo. KurzFiler reads the loop and the root key from the `smpl` chunk.
  - **AIFF** and **AIFF-C**.
  - Amiga **IFF 8SVX**.
- Export samples as WAV files. The WAV file contains the loop and the root key.
- Rename and delete objects. When you delete an object, you can also delete the dependants that no other object uses. You can undo and redo all changes.
- Use **Set Root Key**, **Guess Root from Name** and **AltStart to SampleEnd**.
- Use **New Instrument** to make a chromatic keymap. KurzFiler fills the gaps between the samples.
- Use **New Drumset** and **Velocity Split Keymap**.
- Use **Compact Keymap** (KCompact). This function puts all the samples of a keymap into one sample with many root keys.
- Use **Select Dependants**, **Select Users**, **Save Selected**, **Remap IDs** and **File Information**.
- Select a **Fill mode**:
  - **Fill**: KurzFiler gives new objects the first free IDs after a start number. The default start number is 200.
  - **Append**.
  - **Merge**.

These functions are new in this version:

- A waveform view. Push the Space bar to play the selected sample.
- A keyboard in the keymap view. Click a key to play it.
- An inspector. It shows the links between programs, keymaps and samples.
- A search filter, columns that you can sort, and a light mode and a dark mode.
- Mac menus, file associations, **Open Recent**, and drag and drop.

| Keymap view | Dark mode |
|---|---|
| ![Keymap view](docs/screenshot-keymap.png) | ![Dark mode](docs/screenshot-dark.png) |

## Requirements

- A Mac computer with Apple Silicon (M1 or newer).
- macOS 12 or newer.

## Installation

Apple did not notarize this application. Thus, macOS stops the application the first time that you open it. Do the procedure that follows to open it.

1. Download `KurzFiler-mac-arm64.dmg` from the [Releases](../../releases) page.
2. Double-click the DMG file. A window opens.
3. In the window, drag **KurzFiler.app** onto the **Applications** shortcut.
4. Eject the **KurzFiler** disk.
5. Open the **Applications** folder. Double-click **KurzFiler.app**. macOS shows a message. Click **Done**.
6. Open **System Settings > Privacy & Security**.
7. Click **Open Anyway**.

As an alternative to steps 5 to 7, type this command in Terminal:

```sh
xattr -dr com.apple.quarantine /Applications/KurzFiler.app
```

## Structure of the source code

| Path | Contents |
|---|---|
| `app/krz-core.js` | The file-format library. It reads and writes K2x00 files, imports and exports audio, and does all the operations on objects. It has no dependencies. It operates in Node and in a web browser. |
| `app/index.html`, `app.js`, `app.css` | The user interface. It also operates in a web browser. To use it in a web browser, open `app/index.html`. In a web browser, the application downloads files. It does not show save dialogs. |
| `app/main.js`, `app/preload.js` | The Electron shell. It controls the window, the Mac menus, the file dialogs and the file associations. |
| `build/package.py` | This script makes `KurzFiler.app` from the official Electron macOS arm64 runtime. It also adds an ad-hoc signature to the application. |
| `build/make_icon.py` | This script draws the application icon. |
| `test/` | The tests. These tests compare the results with the original KurzFiler. There are also tests for audio, for the user interface and for Electron. |

### Build the application

The release workflow builds the application automatically. Refer to [Releases](#releases).

To build the application on your computer, you must have these items:

- A Mac computer. Only macOS can make the DMG file. On Linux, the script makes a zip file for tests.
- Python 3.
- The `zip` and `unzip` programs.
- The Electron 39.2.7 `darwin-arm64` zip file. Get it from the [Electron releases](https://github.com/electron/electron/releases/tag/v39.2.7) page.
- [`rcodesign`](https://github.com/indygreg/apple-platform-rs). It operates on macOS and on Linux.

To build the application, type this command:

```sh
ELECTRON_ZIP=path/to/electron-v39.2.7-darwin-arm64.zip RCODESIGN=path/to/rcodesign python3 build/package.py
```

On macOS, the script writes the application to `dist/KurzFiler-mac-arm64.dmg`. On Linux, it writes `dist/KurzFiler-mac-arm64.zip`.

To start the application from the source code, install Electron. Then type `electron app`.

### Tests

The tests compare the results of this application with the results of the original program. The test harness `test/Ref.java` operates the original KurzFiler classes without a user interface. The script `difftest.js` compares their output with the output of this application. Where possible, it compares the files byte by byte.

To do the tests, type these commands:

```sh
git clone https://github.com/SpotlightKid/kurzfiler test/.work/kurzfiler   # original source code and test files
cp path/to/KurzFiler.jar test/.work/KurzFiler.jar                           # original 1.1d jar file
python3 test/make_audio.py
node test/difftest.js      # 63 checks against the original program (a JDK is necessary)
node test/audiotest.js
python3 test/uitest.py     # Playwright is necessary
```

### Releases

The GitHub workflow `.github/workflows/release.yml` builds the DMG file on a macOS computer and publishes the release.

To make a release, do these steps:

1. Set the new version number in `app/package.json`.
2. Write the release text in `docs/release-notes/v<version>.md`. For example, `docs/release-notes/v2.1.0.md`.
3. Commit the changes and push them to `main`.
4. Make a tag with the same version number. Push the tag:

   ```sh
   git tag v2.1.0
   git push origin v2.1.0
   ```

The workflow builds the DMG file and publishes the release. It adds the SHA-256 checksum to the release text.

To build the DMG file without a release, go to **Actions > Build and release > Run workflow**. The DMG file is then available as a workflow artifact.

### Differences from the original program

This application is different from the original program in these ways. These differences are intentional.

- **When you open a file, KurzFiler keeps the object numbers of the instrument.** In Fill mode, the original program changed all the numbers to start at 200.
- **KurzFiler keeps the real envelope offsets in samples with many root keys.** The original program changed these offsets. This caused damage to K2600 samples.
- **KurzFiler keeps names from `.k26` files that are longer than 16 characters.** KurzFiler makes these names shorter only when you save a file for the K2000.
- **Compact Keymap keeps the object numbers. It does not mix mono samples and stereo samples.** The original program used sample ID 1000 for each compaction.
- **When you delete an object with its dependants, KurzFiler removes only the keymaps and samples that no other object uses.**
- **Fill mode changes only the numbers of programs, keymaps and samples.** Setups and studios keep their numbers.

## License and credits

Copyright © 2026 leonardolopezchavira.

This program is free software. The **GNU General Public License, version 3**, or (at your option) a later version, applies to it. Under the terms of this license, you can distribute the program again and you can change it. Refer to the [LICENSE](LICENSE) file.

This program comes from [KurzFiler](https://github.com/SpotlightKid/kurzfiler), © 2001–2008 Marc Halbrügge and Sven Thoennissen. The original KurzFiler has the GNU GPL version 2 or (at your option) a later version. Because of the "or a later version" clause, you can distribute this version under GPLv3.

Kurzweil, K2000, K2500 and K2600 are trademarks of their owners. This project has no relation with these owners.
