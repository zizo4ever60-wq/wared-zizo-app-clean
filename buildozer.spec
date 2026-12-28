[app]
title = Wared Zizo App
package.name = waredzizoapp
package.domain = org.zizo
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,xlsx
version = 0.2
requirements = python3,kivy,openpyxl
orientation = portrait
fullscreen = 1
android.api = 33
android.ndk = 25b
android.archs = arm64-v8a
p4a.branch = master
p4a.commit = 2024.01.21
android.permissions = INTERNET

[buildozer]
log_level = 2
warn_on_root = 1
