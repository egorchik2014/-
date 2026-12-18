[app]
title = NewYear Launcher
package.name = nylauncher
package.domain = org.newyear
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 1.0
requirements = python3,kivy,pyjnius
orientation = portrait
fullscreen = 0

android.permissions = SET_WALLPAPER
android.home_app = True

android.api = 33
android.minapi = 21
android.accept_sdk_license = True
android.archs = arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
