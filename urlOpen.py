try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from webdriver_manager.chrome import ChromeDriverManager
    USE_SERVICE = True
except ImportError:
    # Seleniumがインストールされていない場合のエラーハンドリング
    print("Seleniumライブラリがインストールされていません。")
    print("以下のコマンドでインストールしてください：pip install selenium")
    raise

def url_open(conf):
    chrome_options = Options()  
    chrome_options.add_argument('--ignore-certificate-errors')
    chrome_options.add_argument('--allow-insecure-localhost')  # ローカルSSLも許可
    chrome_options.add_argument("--log-level=3")
    
    if USE_SERVICE:
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),  # ドライバーの場所を自動調整
            options=chrome_options
        )
    else:
        driver = webdriver.Chrome(options=chrome_options)

    if "POSITION" in conf:
        driver.set_window_position(conf["POSITION"][0], conf["POSITION"][1])
    if "WINDOW_SIZE" in conf:
        driver.set_window_size(conf["WINDOW_SIZE"][0], conf["WINDOW_SIZE"][1])

    driver.execute_cdp_cmd("Network.enable", {})
    driver.execute_cdp_cmd(
        "Network.setBlockedURLs",
        {
            "urls": [
                "zimg.jp", "amazon.co.jp", "googlesyndication.com",
                "rakuten-static.com", "admatrix.jp", "gmossp-sp.jp",
                "adnxs-simple.com", "ladsp.com", "rakuten.co.jp",
                "*.png", "*.jpg", "*.gif",
            ]
        },
    )

    driver.get(conf["WEB_URL"])

    return driver
