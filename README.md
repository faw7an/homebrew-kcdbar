# KCDBar Homebrew Tap

This public tap hosts the KCDBar cask. After the cask is published, install or
upgrade with:

```sh
brew install --cask faw7an/kcdbar/kcdbar
brew upgrade --cask kcdbar
```

Automatic cask updates run after successful pushes to `main` in
[`faw7an/kcdbar`](https://github.com/faw7an/kcdbar). The app is ad-hoc signed and not notarized, so macOS may block the first
launch. If you trust the download, try opening KCDBar, then use System Settings
→ Privacy & Security → Open Anyway and confirm Open. Homebrew does not bypass
that check.

KCDBar requires macOS 14 or newer and supports Apple Silicon and Intel. Install
the `kcd` daemon separately; KCDBar is its menu bar client and does not bundle
the daemon.
