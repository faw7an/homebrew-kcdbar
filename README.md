# KCDBar Homebrew Tap

This tap can host multiple macOS casks. Cask release automation is reusable
from any of your app repositories; it publishes architecture-specific release
assets, calculates their SHA-256 values, updates the matching cask, and refreshes
this catalogue.

Install or upgrade KCDBar with:

```sh
brew install --cask faw7an/kcdbar/kcdbar
brew upgrade --cask kcdbar
```

## Available casks

<!-- CASK_TABLE_START -->
| Cask | Description | Platform | Install |
|---|---|---|---|
| [`kcdbar`](https://github.com/faw7an/kcdbar) | Native macOS menu bar client for the kcd daemon | macOS (Apple Silicon, Intel) | `brew install --cask faw7an/kcdbar/kcdbar` |
<!-- CASK_TABLE_END -->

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

## Reuse the release updater

Add a cask at `Casks/<name>.rb` with a version and a Homebrew URL/SHA stanza for
each artifact architecture. In the app repository's release workflow, call the
shared workflow and pass the artifacts produced by that run:

```yaml
jobs:
  publish-homebrew:
    needs: [build]
    uses: faw7an/homebrew-kcdbar/.github/workflows/update-cask.yml@main
    with:
      tap_repository: faw7an/homebrew-kcdbar
      cask: my-app
      version: 1.2.3
      source_repository: faw7an/my-app
      artifact_pattern: MyApp-macos-*
      asset_map: '{"on_arm":"MyApp-arm64.dmg","on_intel":"MyApp-x86_64.dmg"}'
    secrets:
      tap_token: ${{ secrets.HOMEBREW_TAP_GITHUB_TOKEN }}
```

The token needs Contents read/write access to the target tap. `asset_map` keys
must match the cask's Homebrew architecture stanzas, such as `on_arm` and
`on_intel`. For another tap, pass its `owner/repository` in
`tap_repository`; each cask's release workflow can use this same updater.
