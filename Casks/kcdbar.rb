cask "kcdbar" do
  version "0.1.0.17"

  on_arm do
    sha256 "0099a33f703cd61d3d06ee1cb7ce9bab433f27b12ef5a075c4673bc984d871af"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.17/KCDBar-macos-arm64.dmg"
  end
  on_intel do
    sha256 "54998421fa176e3e8d4ec833f359ce373a75959a39fed0abaf1d0a225e444f61"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.17/KCDBar-macos-x86_64.dmg"
  end

  name "KCDBar"
  desc "Native macOS menu bar client for the kcd daemon"
  homepage "https://github.com/faw7an/kcdbar"
  depends_on macos: :sonoma
  app "KCDBar.app"

  postflight_steps do
    run "/usr/bin/xattr",
        args: ["-dr", "com.apple.quarantine", "{{appdir}}/KCDBar.app"],
        sudo: false
  end

  caveats <<~EOS
    KCDBar is not notarized. This cask recursively removes the
    com.apple.quarantine attribute from KCDBar.app after installation and
    upgrades. This affects KCDBar.app only and allows macOS to open this
    downloaded app without the quarantine warning. Install only if you trust
    this source.

    To build KCDBar from source instead:
      git clone https://github.com/faw7an/kcdbar.git
      cd kcdbar
      swift test -c release
      ./scripts/build-app.sh /tmp/KCDBar.app
      codesign --verify --deep --strict /tmp/KCDBar.app
  EOS
end
