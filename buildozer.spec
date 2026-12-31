[app]
# Название под иконкой на телефоне
title = Калькулятор

# Имя пакета и домен (латиницей — обязательное требование Android)
package.name = kalkulyator
package.domain = ru.calcapp

# Папка, где лежит главный файл main.py
source.dir = .
source.include_exts = py,png,jpg,kv,atlas

version = 1.0

# Собрать Python 3 и Kivy из официальных рецептов python-for-android
requirements = python3,kivy

# Только вертикальная ориентация (как у карманного калькулятора)
orientation = portrait
fullscreen = 0

# Иконка приложения и экран при запуске
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/icon.png
android.presplash_color = #212429

# Рекомендованные версии python-for-android (NDK 28c подхватывается автоматически)
android.api = 33
android.minapi = 24
android.skip_update = True
android.accept_sdk_license = True

# Один универсальный APK сразу для обеих архитектур ARM
android.archs = arm64-v8a, armeabi-v7a

[buildozer]
log_level = 2
warn_on_root = 0