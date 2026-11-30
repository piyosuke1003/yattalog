# やったこと

「やったこと リスト」に時間帯付きの記録を残す個人用アプリ。WindowsとiPadではWebアプリ、Androidでは端末のカレンダーに書き込むAPKを利用できる。

- Webアプリ https://piyosuke1003.github.io/yattalog/
- 表示プレビュー https://piyosuke1003.github.io/yattalog/preview.html
- Android APK https://github.com/piyosuke1003/yattalog/releases/latest/download/Yattalog.apk

## 実装と検証

Web画面はルートの index.html、quick-window.js、calendar-v1.js。Android版は android/ のJavaコードと android/assets/ のフォームを使う。通常画面と入力パネルの切り替えは待機タイルを経由する。Windowsのネイティブ版は構想段階。

Web版の保存先判定、再試行、オフラインなどは node tools/check-pages.cjs で検証する。AndroidのビルドにはPowerShell 7.3以上、JDK 17、Android SDK platform 36 と build-tools 36.0.0 を使う。tools/Build-Android.ps1 は -SigningStore と -PasswordFile でローカルの署名用ファイルを指定する。署名鍵とそのパスワードは公開対象から除く。

## 配信方針

単一のmainと共通バージョンのGitHub Releaseを使う。現状の署名済みAndroid APKの公開は .github/workflows/android-release.yml が担当する。Windows用インストーラーの配布を開始する際に、同一タグにWindowsとAndroid双方の成果物を添付するよう公開工程を拡張する。完成した全資材を揃えてからLatestにし、Android用アセット名は Yattalog.apk に固定する。APKを変更する際はAndroidManifest.xmlのversionCodeを増やし、従来と同じ鍵で署名する。Windowsだけを更新する場合もLatestから現行のAPKを入手できるようにする。

AndroidではObtainiumに https://github.com/piyosuke1003/yattalog を登録し、APKを選択できる。無人更新の可否はインストール元、OSと対象API、バックグラウンド設定による。
