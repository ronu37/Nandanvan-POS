[app]
title = Nandanvan Ticket
package.name = nandanvanticket
package.domain = org.nandanvan
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3,kivy==2.3.0,pyjnius
orientation = portrait
fullscreen = 1
android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,BLUETOOTH,BLUETOOTH_ADMIN
android.api = 34
android.minapi = 21
android.build_tools_version = 34.0.0
android.skip_update = True
android.accept_sdk_license = True
android.archs = armeabi-v7a, arm64-v8a

[buildozer]
log_level = 2
warn_on_root = 1
