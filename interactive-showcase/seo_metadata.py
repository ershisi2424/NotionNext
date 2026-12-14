"""Root crawl endpoints, independent of the Notion-backed /blog service."""
from xml.etree.ElementTree import Element, SubElement, tostring
from html import escape
import json
import re
from urllib.parse import urlsplit

from mirror import ROUTES

SITE_URL = 'https://www.242424.help'
NAMESPACE = 'http://www.sitemaps.org/schemas/sitemap/0.9'

SERVICE_DESCRIPTION = '二十四调试提供直播调色、肤色美颜精调、多机位色彩匹配、OBS 画面与直播灯光调试服务，支持远程调试与重庆线下服务，按设备和直播场景沟通方案。'
PAGE_METADATA = {
    '/': ('直播调色与直播间画面调试服务 | 二十四调试', SERVICE_DESCRIPTION),
    '/works/giftbede': ('摄影作品与索尼相机拍摄 | 二十四调试', '二十四调试摄影作品集，展示城市风光摄影与索尼相机拍摄案例。'),
    '/works/iconly-pro': ('抖音直播调色、美颜与灯光调试 | 二十四调试', '按主播风格和直播场景调试抖音直播画面，结合肤色、美颜、灯光与相机参数沟通画面方案。'),
    '/works/campaign-lark': ('OBS 直播调色与多摄像机色彩匹配 | 二十四调试', 'OBS 直播画面调试案例：校正亮度、统一色彩，并按直播场景配置画面效果。'),
    '/works/solsta': ('快手直播画面与人像调试 | 二十四调试', '快手竖屏直播画面调试，覆盖多人舞台和单人人像，结合场景调整直播画面。'),
    '/works/maileroo': ('直播声卡与音频调试 | 二十四调试', '直播声卡与音频调试服务案例，按直播设备及使用场景沟通调试需求。'),
    '/works/wassieverse-canvas': ('室内直播场景调试 | 二十四调试', '室内直播场景画面调试案例，结合灯光、相机和直播设备改善画面表现。'),
    '/works/laelaps': ('户外直播场景调试 | 二十四调试', '户外直播场景调试案例，结合现场环境与直播设备沟通画面方案。'),
}


def prepare_search_metadata(content, path):
    route = urlsplit(path).path.rstrip('/') or '/'
    if route not in PAGE_METADATA:
        return content
    title, description = PAGE_METADATA[route]
    document = content.decode('utf-8')
    document = re.sub(r'<title\b[^>]*>.*?</title>', '', document, flags=re.I | re.S)
    document = re.sub(r'<meta\b(?=[^>]*(?:name|property)=[\"\'](?:description|author|baidu-site-verification|og:[^\"\']*|twitter:[^\"\']*|showcase-seo-[^\"\']*)[\"\'])[^>]*>', '', document, flags=re.I)
    document = re.sub(r'<link\b(?=[^>]*rel=[\"\']canonical[\"\'])[^>]*>', '', document, flags=re.I)
    document = re.sub(r'<script\b(?=[^>]*type=[\"\']application/ld\+json[\"\'])[^>]*>.*?</script>', '', document, flags=re.I | re.S)
    document = document.replace('</head>', '<meta name="baidu-site-verification" content="codeva-DvX0OwFluq"></head>', 1) if SITE_URL == 'https://242424.art' else document
    canonical = SITE_URL + route
    tags = f'<title>{escape(title)}</title><link rel="canonical" href="{escape(canonical, quote=True)}">'
    for name, value in [('description', description), ('showcase-seo-title', title), ('showcase-seo-description', description), ('og:title', title), ('og:description', description), ('og:url', canonical), ('og:type', 'website'), ('og:site_name', '二十四调试'), ('twitter:card', 'summary'), ('twitter:title', title), ('twitter:description', description)]:
        attribute = 'property' if name.startswith('og:') else 'name'
        tags += f'<meta {attribute}="{name}" content="{escape(value, quote=True)}">'
    data = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'description': description, 'url': canonical, 'inLanguage': 'zh-CN', 'publisher': {'@type': 'Organization', 'name': '二十四调试', 'url': SITE_URL}}
    if route == '/':
        data['mainEntity'] = {'@type': 'Service', 'name': '直播调色与直播间画面调试', 'description': description, 'provider': {'@type': 'Organization', 'name': '二十四调试', 'url': SITE_URL}}
    tags += '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('<', '\\u003c') + '</script>'
    return document.replace('</head>', tags + '</head>', 1).encode('utf-8')


def crawl_response(path):
    if path == '/9c61f46098d7497cae716b2203d2a470.txt':
        return 'text/plain; charset=utf-8', b'9c61f46098d7497cae716b2203d2a470'
    if path == '/google77e9676814df35db.html':
        return 'text/html; charset=utf-8', b'google-site-verification: google77e9676814df35db.html'
    if path == '/robots.txt':
        body = f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n'
        return 'text/plain; charset=utf-8', body.encode('utf-8')
    if path == '/sitemap.xml':
        root = Element('sitemapindex', xmlns=NAMESPACE)
        for suffix in ('/sitemap-public.xml', '/blog/sitemap.xml'):
            item = SubElement(root, 'sitemap')
            SubElement(item, 'loc').text = SITE_URL + suffix
    elif path == '/sitemap-public.xml':
        root = Element('urlset', xmlns=NAMESPACE)
        for route in dict.fromkeys(ROUTES):
            item = SubElement(root, 'url')
            SubElement(item, 'loc').text = SITE_URL + route
    else:
        return None
    return 'application/xml; charset=utf-8', tostring(root, encoding='utf-8', xml_declaration=True)
