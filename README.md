# KCDBar Homebrew Tap

Install or upgrade KCDBar with:

```sh
brew install --cask faw7an/kcdbar/kcdbar
brew upgrade --cask kcdbar
```

Each successful push to `main` in
[`faw7an/kcdbar`](https://github.com/faw7an/kcdbar) publishes a versioned DMG
for Apple Silicon and Intel and updates the checksum-pinned cask.

## Gatekeeper behavior

KCDBar is not notarized. After each install or upgrade, the cask recursively
removes the `com.apple.quarantine` attribute from `KCDBar.app` only. This
removes the downloaded-app quarantine check for that app; it does not change
Gatekeeper settings for other apps. Only install KCDBar if you trust this
source.

To build from source instead of installing the cask:

```sh
git clone https://github.com/faw7an/kcdbar.git
cd kcdbar
swift test -c release
./scripts/build-app.sh /tmp/KCDBar.app
codesign --verify --deep --strict /tmp/KCDBar.app
```

KCDBar requires macOS 14 or newer and supports Apple Silicon and Intel. Install
the `kcd` daemon separately; KCDBar is its menu bar client and does not bundle
the daemon.
