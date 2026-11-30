"""
Builds the Android app icon and launch image from the icon master (SourceArt/Icon/LW_Icon.png, made by make_icon.py),
replacing Unreal's own logo, which the APK otherwise uses for both:

  Build/Android/res/drawable*/icon.png                    the 48 dp icon, for launchers older than Android 8
  Build/Android/res/drawable-anydpi-v26/icon.xml          the adaptive icon (Android 8 and later), made of:
  Build/Android/res/drawable*/icon_foreground.png           the LW tile on a 108 dp layer, inside the 72 dp the
                                                            launcher's mask shows (even a circle), and
  Build/Android/res/drawable/icon_background.xml            the tile's own dark purple
  Build/Android/res/drawable*/splashscreen_*.png          the LW tile in the middle of the black launch screen

  C:\\ComfyUI\\.venv\\Scripts\\python.exe -I Tools/make_android_icons.py
"""
import os

from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
MASTER = os.path.join(ROOT, "SourceArt", "Icon", "LW_Icon.png")
RES = os.path.join(ROOT, "Build", "Android", "res")
DENSITIES = {"ldpi": 0.75, "mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
BACKGROUND = "#FF120126"  # the tile's inside, measured from the master
ICON_DP = 48
LAYER_DP = 108
TILE_DP = 62  # the tile and its glow; its rounded corners just stay inside a circular mask's 72 dp
SPLASH_DP = 200


def save(image, folder, name):
    path = os.path.join(RES, folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    image.save(path, optimize=True)


def scaled(icon, pixels):
    return icon.resize((pixels, pixels), Image.LANCZOS)


def main():
    icon = Image.open(MASTER).convert("RGBA")

    save(scaled(icon, ICON_DP), "drawable", "icon.png")
    for density, scale in DENSITIES.items():
        save(scaled(icon, round(ICON_DP * scale)), f"drawable-{density}", "icon.png")
        if density == "ldpi":
            continue
        layer = round(LAYER_DP * scale)
        foreground = Image.new("RGBA", (layer, layer), (0, 0, 0, 0))
        tile = scaled(icon, round(TILE_DP * scale))
        foreground.alpha_composite(tile, ((layer - tile.width) // 2, (layer - tile.height) // 2))
        save(foreground, f"drawable-{density}", "icon_foreground.png")
        splash = scaled(icon, round(SPLASH_DP * scale))
        save(splash, "drawable" if density == "mdpi" else f"drawable-{density}", "splashscreen_landscape.png")
        save(splash, "drawable" if density == "mdpi" else f"drawable-{density}", "splashscreen_portrait.png")

    os.makedirs(os.path.join(RES, "drawable-anydpi-v26"), exist_ok=True)
    with open(os.path.join(RES, "drawable-anydpi-v26", "icon.xml"), "w", encoding="utf-8") as file:
        file.write('<?xml version="1.0" encoding="utf-8"?>\n'
                   '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
                   '\t<background android:drawable="@drawable/icon_background"/>\n'
                   '\t<foreground android:drawable="@drawable/icon_foreground"/>\n'
                   '</adaptive-icon>\n')
    with open(os.path.join(RES, "drawable", "icon_background.xml"), "w", encoding="utf-8") as file:
        file.write('<?xml version="1.0" encoding="utf-8"?>\n'
                   '<shape xmlns:android="http://schemas.android.com/apk/res/android">\n'
                   f'\t<solid android:color="{BACKGROUND}"/>\n'
                   '</shape>\n')
    print("wrote Android icons and launch images to", RES)


main()
