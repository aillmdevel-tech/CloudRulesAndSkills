#!/usr/bin/env python3
"""Android-оболочка Capacitor для веб-игры. Без --execute только печатает план.

scaffold_android.py --project ИГРА --app-id a.b.c --name "My Game" [--web-dir dist] [--orientation sensorLandscape|sensorPortrait|fullSensor] [--version-name 0.1.0] [--version-code 1] [--execute]

Ставит @capacitor/* 8, делает cap add android, target/compile 36, MainActivity (полный экран, Назад сворачивает, экран не гаснет),
подпись из переменных окружения, ключи в .gitignore, бэкап выключен. Папка android уже есть — не трогает, выходит с подсказкой.
"""
import argparse, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from lib.common import *

MAIN = '''package %s;

import android.os.Bundle;
import android.view.WindowManager;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

/** Полный экран с вырезами; Назад сворачивает игру; экран не гаснет. */
public class MainActivity extends BridgeActivity {
  @Override
  public void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
    getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
      @Override public void handleOnBackPressed() { moveTaskToBack(true); }
    });
  }

  @Override
  public void onWindowFocusChanged(boolean focus) {
    super.onWindowFocusChanged(focus);
    if (!focus) return;
    WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
    c.hide(WindowInsetsCompat.Type.systemBars());
    c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
  }
}
'''
SIGN = '''    signingConfigs {
        release {
            // ключ только из окружения; без него release остаётся неподписанным
            if (System.getenv("UPLOAD_KEYSTORE")) {
                storeFile file(System.getenv("UPLOAD_KEYSTORE"))
                storePassword System.getenv("UPLOAD_KEYSTORE_PASSWORD")
                keyAlias System.getenv("UPLOAD_KEY_ALIAS")
                keyPassword System.getenv("UPLOAD_KEY_PASSWORD")
            }
        }
    }
'''


def patch(root, a):
    g = root / 'android/app/build.gradle'; t = g.read_text()
    t = re.sub(r'versionCode \d+', f'versionCode {a.version_code}', t); t = re.sub(r'versionName "[^"]*"', f'versionName "{a.version_name}"', t)
    if 'signingConfigs' not in t:
        t = t.replace('    buildTypes {', SIGN + '    buildTypes {', 1); t = re.sub(r'(buildTypes \{\s*release \{)', r'\1\n            if (System.getenv("UPLOAD_KEYSTORE")) signingConfig signingConfigs.release', t, count=1)
    g.write_text(t); v = root / 'android/variables.gradle'; t = v.read_text()
    for k in ('compileSdkVersion', 'targetSdkVersion'): t = re.sub(rf'{k} = \d+', f'{k} = 36', t)
    v.write_text(t); m = root / 'android/app/src/main/AndroidManifest.xml'; t = m.read_text().replace('android:allowBackup="true"', 'android:allowBackup="false"')
    if 'screenOrientation' not in t: t = t.replace('android:name=".MainActivity"', f'android:name=".MainActivity"\n            android:screenOrientation="{a.orientation}"', 1)
    m.write_text(t); j = next((root / 'android/app/src/main/java').rglob('MainActivity.java')); j.write_text(MAIN % a.app_id)
    ig = root / '.gitignore'; t = ig.read_text() if ig.exists() else ''; add = [x for x in ('*.jks', '*.keystore', 'keystore.properties') if x not in t]
    if add: ig.write_text(t.rstrip('\n') + '\n' + '\n'.join(add) + '\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--project', required=True); ap.add_argument('--app-id', required=True); ap.add_argument('--name', required=True); ap.add_argument('--web-dir', default='dist'); ap.add_argument('--orientation', default='fullSensor'); ap.add_argument('--version-name', default='0.1.0'); ap.add_argument('--version-code', type=int, default=1); ap.add_argument('--execute', action='store_true')
    a = ap.parse_args(); root = Path(a.project).resolve()
    if (root / 'ProjectSettings').exists(): sys.exit('Unity-проект: собирай AAB в Unity, оболочка не нужна')
    if not re.fullmatch(r'[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+', a.app_id) or a.app_id.startswith('com.example'): sys.exit('app-id: вида com.studio.game; он постоянный, согласуй с Alex')
    if (root / 'android').exists(): print('= папка android уже есть, не трогаю. Проверь: validate_android.py --project'); return
    if not (root / a.web_dir / 'index.html').exists(): sys.exit(f'нет {a.web_dir}/index.html: сначала сборка')
    steps = [['npm', 'i', '--no-audit', '--no-fund', '@capacitor/core@^8', '@capacitor/android@^8'], ['npm', 'i', '-D', '--no-audit', '--no-fund', '@capacitor/cli@^8'], ['npx', 'cap', 'init', a.name, a.app_id, '--web-dir', a.web_dir], ['npx', 'cap', 'add', 'android']]
    if not a.execute: print('План (добавь --execute):\n' + '\n'.join(' ' + ' '.join(s) for s in steps) + '\n правки: target 36, MainActivity, подпись из окружения, ориентация, .gitignore'); return
    for s in steps:
        if s[2] == 'init' and (root / 'capacitor.config.json').exists(): continue
        r = run(s, cwd=root, timeout=900)
        if r.returncode: sys.exit(' '.join(s) + '\n' + (r.stderr or r.stdout)[-700:])
    patch(root, a); print('готово:', root / 'android')


if __name__ == '__main__': main()
