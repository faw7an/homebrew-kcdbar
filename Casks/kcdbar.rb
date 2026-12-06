cask "kcdbar" do
  version "0.1.0.14"

  on_arm do
    sha256 "8ad1a9935dded5d860d86e7433ce7ac905ce32a9ebf09624195efb61c0ea08fa"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.14/KCDBar-macos-arm64.dmg"
  end
  on_intel do
    sha256 "fc738231d70db4496d40ac7f13a3d50825859df808d90b610606fb710b4270b3"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.14/KCDBar-macos-x86_64.dmg"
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
