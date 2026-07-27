import os
import yaml
import requests
from urllib.parse import urlparse, urlencode, parse_qs, urlunparse


BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def read_config(config_path):
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config or {}


def build_hunt_url(to_hunt_url, jump_key_word, black_url):
    """根据跳转关键词构造测试URL

    例如: https://xxx.com?url=https://normal.com + url= + https://evil.com
    -> https://xxx.com?url=https://evil.com
    """
    param_name = jump_key_word.rstrip("=")

    parsed = urlparse(to_hunt_url)
    query_params = parse_qs(parsed.query, keep_blank_values=True)

    if param_name in query_params:
        query_params[param_name] = [black_url]
        new_query = urlencode(query_params, doseq=True)
        new_url = urlunparse(parsed._replace(query=new_query))
        return new_url

    return None


def test_redirect(to_hunt_url, black_url):
    """请求构造后的URL，判断是否跳转到了black_url"""
    try:
        resp = requests.get(
            to_hunt_url,
            allow_redirects=True,
            timeout=10,
            verify=False,
        )
    except requests.RequestException as e:
        print(f"  [ERROR] request failed: {e}")
        return False

    # 服务端302/301重定向链中经过black_url
    for r in resp.history:
        if black_url in r.headers.get("Location", ""):
            return True

    # 最终落地URL包含black_url
    if black_url in resp.url:
        return True

    # 前端JS跳转，响应体中包含black_url
    if black_url in resp.text:
        return True

    return False


def try_to_hunt(black_urls, to_hunting_urls, jump_key_words):
    found = []

    for to_hunt_url in to_hunting_urls:
        print(f"\n[*] Testing: {to_hunt_url}")

        for jump_key_word in jump_key_words:
            param_name = jump_key_word.rstrip("=")
            parsed = urlparse(to_hunt_url)
            query_params = parse_qs(parsed.query, keep_blank_values=True)

            if param_name not in query_params:
                continue

            for black_url in black_urls:
                new_url = build_hunt_url(to_hunt_url, jump_key_word, black_url)
                if not new_url:
                    continue

                print(f"  [->] {new_url}")
                if test_redirect(new_url, black_url):
                    msg = f"[!!!] VULN FOUND: {to_hunt_url} -> {black_url} (via {jump_key_word})"
                    print(msg)
                    found.append(to_hunt_url)

    print(f"\n{'='*60}")
    if found:
        print(f"[+] Found {len(found)} vulnerable URL(s):")
        for url in found:
            print(f"  - {url}")
    else:
        print("[-] No vulnerability found.")
    print(f"{'='*60}")


if __name__ == '__main__':
    black_url_config_path = os.path.join(BASE_DIR, "config", "black_url.yaml")
    black_urls = read_config(black_url_config_path).get('black_urls', [])

    to_hunting_url_config_path = os.path.join(BASE_DIR, "config", "to_hunting_url.yaml")
    config = read_config(to_hunting_url_config_path)
    to_hunting_urls = config.get('to_hunting_urls', [])
    jump_key_words = config.get('jump_key_words', [])

    try_to_hunt(black_urls, to_hunting_urls, jump_key_words)
