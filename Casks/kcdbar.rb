cask "kcdbar" do
  version "0.1.0.12"

  on_arm do
    sha256 "99a59db0543460cfebe7c5621ac06a7521a11a9b539a095fb63683272ad45e48"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.12/KCDBar-macos-arm64.dmg"
  end
  on_intel do
    sha256 "9997b00fa954ec23e8b0bcfe397dcf51944ff9e99668dbe98725e237314d77a1"
    url "https://github.com/faw7an/homebrew-kcdbar/releases/download/brew-0.1.0.12/KCDBar-macos-x86_64.dmg"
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
