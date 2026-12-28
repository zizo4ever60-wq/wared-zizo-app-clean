[app]
title = Wared Zizo
package.name = waredzizo
package.domain = org.zizo
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,xlsx,ttf
requirements = python3,kivy==2.3.0,openpyxl,et_xmlfile,arabic_reshaper,python-bidi
p4a.branch = v2024.01.21
icon.filename = icon.png
icon.adaptive_foreground_filename = icon.png
version = 0.7
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.archs = arm64-v8a
android.api = 33
android.minapi = 21
android.ndk = 25b
android.sdk_path =
android.ndk_path =
android.accept_sdk_license = True

[buildozer]
log_level = 2
