# automatic_infoseek_mission
Infoseekミッションの自動化

## 使用方法
- Pythonをインストールしてパスを通しておく
- Seleniumをインストールする
    - `pip install selenium`
- `settings_sample.json`を`settings.json`に変更し、楽天のユーザーIDとパスワードを記入する
- `pip install urllib3`
- `pip install webdriver-manager`

## 実行
- `python infoseekLogin.py` - ログイン処理を実行
- `python infoseek.py` - 引数なしの場合（開始する記事:1、記事の数:10、カテゴリ:ライフ）
- `python infoseek.py [開始する記事(1-20)] [終了する記事(1-20)] [カテゴリ(総合 芸能 社会 スポーツ 経済 国際 IT ライフ)]`
- `python infoseek.py -h` または `--help` - ヘルプを表示

## サイト
- [Infoseekミッションの自動化](https://diy-r.hatenablog.jp/entry/2023/06/04/Infoseek%E3%83%9F%E3%83%83%E3%82%B7%E3%83%A7%E3%83%B3%E3%81%AE%E8%87%AA%E5%8B%95%E5%8C%96)
