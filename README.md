# automatic_infoseek_mission_playwright

Infoseekミッションの自動化（Playwright版）

## セットアップ

- Pythonをインストールしてパスを通しておく
- Google Chromeをインストールしておく
- このディレクトリで依存パッケージをインストールする
  - `python -m pip install -r requirements.txt`
- `settings_sample.json`を`settings.json`にコピーし、楽天のユーザーIDとパスワードを設定する

初回はログインと追加認証を手動で行います。ログイン後、ブラウザーの状態は
`infoseek-state.json`に保存されます。Selenium版の`.pkl` cookieファイルは使用できません。
Playwrightはインストール済みのGoogle Chromeを起動します。
ブラウザーの表示位置は設定ファイルの`POSITION`で`[X, Y]`（画面左上からの座標）として指定できます。

## 実行

- `python infoseekLogin.py` - ログインし、ブラウザー状態を保存
- `python infoseek.py` - 引数なしの場合（記事1～20、カテゴリ:ライフ）
- `python infoseek.py [開始する記事(1-20)] [終了する記事(1-20)] [カテゴリ(総合 芸能 社会 スポーツ 経済 国際 IT ライフ)]`
- `python infoseek.py --all` - 全カテゴリの1～20番目の記事を処理
- `python infoseek.py -h` または `--help` - ヘルプを表示

ミッション判定の前に記事の「なるほど」ボタンを押し、記事末尾までスクロールした後、
「なるほど」や「いいね」などのリアクションボタンの位置に戻ります。
ボタンが見つからない場合は、その旨を実行ログに表示します。

## サイト

- [Infoseekミッションの自動化](https://diy-r.hatenablog.jp/entry/2023/06/04/Infoseek%E3%83%9F%E3%83%83%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%AE%E8%87%AA%E5%8B%95%E5%8C%96)
