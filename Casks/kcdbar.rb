cask "kcdbar" do
  version "0.1.0.15"

  on_arm do
    sha256 "63760d3dfced9227f5672ef755c78c08df061c604df27e4dedf0672501b0e952"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.15/KCDBar-macos-arm64.dmg"
  end
  on_intel do
    sha256 "a72cd4679ebfbd1efa4bd25dc936872e0c38d4dc43e1181e4399899d6c351eae"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.15/KCDBar-macos-x86_64.dmg"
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
