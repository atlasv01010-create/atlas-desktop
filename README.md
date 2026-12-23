# Atlas Desktop · 0.8.1 beta 1

An independent desktop client for WhatsApp Web. Atlas is unaffiliated with WhatsApp or Meta. You need an existing WhatsApp account. This is a preview for testers.

## What to try

Use the left sidebar for zoom, reload, Sleep Mode and Settings. Ctrl+Shift+Space toggles Sleep Mode. Settings controls the night sky, animated moon, scrolling effects, privacy blur, idle timeout and Low Resource Mode.

Sleep Mode and blur hide content visually. Anyone with access to the running app can reveal it. The app can continue receiving messages while hidden.

## Linux

For Debian-family desktops with Qt 6 WebEngine packages available, download the .deb from the release and install it with the software manager or run the following in the download folder.

    sudo apt install ./atlas-beta_0.8.1-beta1_all.deb
    atlas-beta

If the system Qt version is incompatible, try the source build with current PyQt6 wheels. To uninstall the package, use `sudo apt remove atlas-beta`. This leaves the local profile in place.

## Run from source

Use Python 3.12 on a platform with PyQt6 WebEngine wheels. Extract the source and open a terminal inside the folder containing main.py. Linux may need libxcb-cursor0 and Qt graphics libraries.

Linux and macOS

    python3 -m venv .venv
    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python main.py

Windows PowerShell

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe main.py

## Status and testing

The Linux source build has an offline smoke test. The Debian package uses system libraries. Windows and macOS are build targets awaiting native testing. No mobile build is included. The beta reconstructs the desktop shell around the 0.8.0 theme, without the experimental 0.8.1 memory flags. This beta has its own profile and requires separate device linking.

Run `python smoke.py` from an activated environment to check the local UI without linking an account. For native test builds, install PyInstaller 6.12 or later in the environment and run `python build.py` on the target OS. The manual GitHub Actions workflow produces test artifacts only. Before distributing bundled builds, check signing, dependency licenses, corresponding source and third-party notices. The Debian package can be rebuilt with `bash package-linux.sh`.

Before promoting the beta, test linking, logout, relaunch, sleep, saving settings, sending, scrolling, media and keyboard shortcuts on each target. Web UI updates can break styling. Links to other sites open in your default browser. Downloads ask where to save. Microphone and camera access is only offered to WhatsApp and asks first. Calls and notifications have not been verified. Report problems with OS, version and steps. Never include chats, QR codes, profiles or session files.

## Privacy

Atlas loads WhatsApp Web and applies local styling scripts to page elements. Those scripts have access to page content. This project adds no analytics server. WhatsApp Web communicates with its own services. Qt stores session data locally in the AtlasDesktop/AtlasBeta application data directory. Use WhatsApp's Linked Devices controls to unlink the beta, especially on a shared machine.

## Licensing

Atlas source is distributed under GPL-3.0-only. See LICENSE. Bundled Inter fonts are covered by the SIL Open Font License in OFL.txt. The included Atlas icon is AI-generated. WhatsApp branding and services belong to their respective owners.
