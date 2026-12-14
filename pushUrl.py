import random
from urllib.parse import urlsplit
from xml.etree import ElementTree
import time

import requests
import argparse



# 每日推送限额，可根据实际情况修改
QUOTA = 100


def parse_sitemap(site):
    """Expand same-origin sitemap indexes; submit pages rather than XML files."""
    origin = urlsplit(site)
    pending = [site.rstrip('/') + '/sitemap.xml']
    visited, pages = set(), []
    try:
        while pending:
            address = pending.pop(0)
            if address in visited:
                continue
            if len(visited) >= 50:
                raise ValueError('Too many sitemap files')
            visited.add(address)
            response = requests.get(address, timeout=30)
            response.raise_for_status()
            if urlsplit(response.url).netloc != origin.netloc:
                raise ValueError('Sitemap redirected to another host')
            root = ElementTree.fromstring(response.content)
            locations = [node.text.strip() for node in root.findall('.//{*}loc') if node.text]
            locations = [url for url in locations if urlsplit(url).netloc == origin.netloc and urlsplit(url).scheme == origin.scheme]
            if root.tag.split('}')[-1] == 'sitemapindex':
                pending.extend(locations)
            elif root.tag.split('}')[-1] == 'urlset':
                pages.extend(locations)
            else:
                raise ValueError('Invalid sitemap document')
        return list(dict.fromkeys(pages))
    except (requests.RequestException, ElementTree.ParseError, ValueError):
        print('站点地图读取失败，请检查域名及站点地图响应；本次不提交。')
        return None


def push_to_bing(site, urls, api_key):
    endpoint = f"https://ssl.bing.com/webmaster/api.svc/json/SubmitUrlbatch?apikey={api_key}"

    payload = {
        "siteUrl": site,
        "urlList": urls
    }

    try:
        response = requests.post(endpoint, json=payload, timeout=30)
        result = response.json()
        if response.status_code == 200:
            print("成功推送到Bing.")
        elif "ErrorCode" in result:
            print("推送到Bing出现错误，错误信息为：", result["Message"])
    except Exception as e:
        print("推送失败：", type(e).__name__)


def push_to_baidu(site, urls, token):
    api_url = f"https://data.zz.baidu.com/urls?site={site}&token={token}"

    payload = "\n".join(urls)
    headers = {"Content-Type": "text/plain"}

    try:
        response = requests.post(api_url, data=payload.encode("utf-8"), headers=headers, timeout=30)
        result = response.json()
        if "success" in result and result["success"]:
            print("成功推送到百度.")
        elif "error" in result:
            print("推送到百度出现错误，错误信息为：", result["message"])
        else:
            print("Unknown response from Baidu:", result)
    except Exception as e:
        print("推送失败：", type(e).__name__)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='parse sitemap')
    parser.add_argument('--url', type=str, default=None, help='The url of your website')
    parser.add_argument('--bing_api_key', type=str, default=None, help='your bing api key')
    parser.add_argument('--baidu_token', type=str, default=None, help='Your baidu push token')
    args = parser.parse_args()

    # 获取当前的时间戳作为随机种子
    current_timestamp = int(time.time())
    random.seed(current_timestamp)

    if args.url:
        # 解析urls
        urls = parse_sitemap(args.url)
        if urls is not None:
            # 判断当前urls数量是否超过额度，若超过则取当日最大值，默认为100，可根据实际情况修改
            if len(urls) > QUOTA:
                urls = random.sample(urls, QUOTA)
            # 推送bing
            if args.bing_api_key:
                print('正在推送至必应，请稍后……')
                push_to_bing(args.url, urls, args.bing_api_key)
            # 推送百度
            if args.baidu_token:
                print('正在推送至百度，请稍后……')
                push_to_baidu(args.url, urls, args.baidu_token)
    else:
        print('请前往 Github Action Secrets 配置 URL')
        print('详情参见: https://ghlcode.cn/fe032806-5362-4d82-b746-a0b26ce8b9d9')
