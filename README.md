# KCDBar Homebrew Tap

This public tap hosts the KCDBar cask. The cask is published automatically
from successful pushes to `main` in [`faw7an/kcdbar`](https://github.com/faw7an/kcdbar)
when its Developer ID, Apple notarization, and tap-write credentials are set.

After the first notarized release is published, install or upgrade with:

```sh
brew install --cask faw7an/kcdbar/kcdbar
brew upgrade --cask kcdbar
```

KCDBar requires macOS 14 or newer and supports Apple Silicon and Intel. Install
the `kcd` daemon separately; KCDBar is its menu bar client and does not bundle
the daemon.
