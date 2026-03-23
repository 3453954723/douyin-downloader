#!/usr/bin/env python3
# 抖音下载工具 - 下载视频和图片 (修复版)

import re
import sys
import json
import requests
import os
import time
import random

# 保存路径 - 手机相册目录
SAVE_PATH = '/storage/emulated/0/DCIM/Camera/'

# 完整的浏览器headers伪装
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Linux; Android 12; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}

def get_url(text):
    """从分享文本中提取链接"""
    m = re.search(r'https?://v\.douyin\.com/[A-Za-z0-9]+', text)
    if m:
        return m.group(0)
    m = re.search(r'https?://[^\s\u4e00-\u9fff]+', text)
    return m.group(0).rstrip('.,;:!?') if m else text.strip()

def decode_unicode(text):
    """解码Unicode转义字符 \u002F -> /"""
    return text.encode('utf-8').decode('unicode_escape')

def decode_data(d):
    """处理json里的unicode编码"""
    if type(d) == str:
        try:
            # 先尝试标准解码
            return d.encode().decode('unicode_escape').encode('latin1').decode('utf-8')
        except:
            try:
                return decode_unicode(d)
            except:
                return d
    elif type(d) == dict:
        return {k: decode_data(v) for k, v in d.items()}
    elif type(d) == list:
        return [decode_data(i) for i in d]
    return d

def extract_video_url_from_html(html):
    """直接从HTML中提取视频URL"""
    import codecs
    
    # 方法1: 找 play_addr 里的 url_list
    m = re.search(r'play_addr[^}]*url_list[^]]*\[\"([^\"]+)\"', html)
    if m:
        raw_url = m.group(1)
        try:
            url = codecs.decode(raw_url, 'unicode_escape')
        except:
            url = raw_url.replace(r'\u002F', '/').replace(r'\u003A', ':').replace(r'\u0026', '&')
        
        if url.startswith('http'):
            print(f"找到视频URL: {url[:80]}...")
            return url
    
    # 方法2: 找 src 字段
    m = re.search(r'\"src\"\s*:\s*\"([^\"]+)\"', html)
    if m:
        raw_url = m.group(1)
        try:
            url = codecs.decode(raw_url, 'unicode_escape')
        except:
            url = raw_url.replace(r'\u002F', '/').replace(r'\u003A', ':').replace(r'\u0026', '&')
        
        if 'http' in url and ('mp4' in url or 'play' in url):
            print(f"找到视频URL(src): {url[:80]}...")
            return url
    
    return None

def get_video_id_from_url(url):
    """从URL中提取视频ID"""
    m = re.search(r'/video/(\d+)', url)
    if m:
        return m.group(1)
    m = re.search(r'/note/(\d+)', url)
    if m:
        return m.group(1)
    return None

def get_info_web(url, s=None):
    """通过网页获取视频信息"""
    headers = HEADERS.copy()
    headers['Referer'] = url
    
    # 使用独立请求，避免Session状态影响
    r = requests.get(url, headers=headers, timeout=15)
    html = r.text
    print(f"网页长度: {len(html)}")
    
    # 方法1: 直接从HTML提取视频URL（最可靠）
    video_url = extract_video_url_from_html(html)
    print(f"提取到的视频URL: {video_url[:80] if video_url else 'None'}")
    if video_url:
        # 提取基本信息
        desc_m = re.search(r'"desc"\s*:\s*"([^"]+)"', html)
        author_m = re.search(r'"nickname"\s*:\s*"([^"]+)"', html)
        aweme_m = re.search(r'"aweme_id"\s*:\s*"([^"]+)"', html)
        
        item = {
            'video': {'play_addr': {'url_list': [video_url]}},
            'desc': desc_m.group(1) if desc_m else '',
            'author': {'nickname': author_m.group(1) if author_m else '未知'},
            'aweme_id': aweme_m.group(1) if aweme_m else get_video_id_from_url(url) or ''
        }
        return item, False, html
    
    # 方法2: 找ROUTER_DATA
    m = re.search(r'window\._ROUTER_DATA\s*=\s*(\{.+?\})\s*</script>', html, re.DOTALL)
    if m:
        try:
            data = decode_data(json.loads(m.group(1)))
            # 遍历找item_list
            for k, v in data.get('loaderData', {}).items():
                if v and 'videoInfoRes' in v:
                    items = v['videoInfoRes'].get('item_list', [])
                    if items:
                        is_img = 'note' in k or items[0].get('aweme_type') == 2
                        return items[0], is_img, html
        except Exception as e:
            print(f"JSON解析失败: {e}")
    
    return None

def dl_file(url, fname):
    """下载文件"""
    print(f"下载: {fname}")
    
    headers = HEADERS.copy()
    headers['Referer'] = 'https://www.douyin.com/'
    
    r = requests.get(url, headers=headers, stream=True, timeout=60)
    
    # 检查是否是错误响应
    content_type = r.headers.get('content-type', '')
    if 'json' in content_type or 'text' in content_type:
        text = r.text[:200]
        print(f"下载失败，返回: {text}")
        return False
    
    total = int(r.headers.get('content-length', 0))
    got = 0
    
    with open(fname, 'wb') as f:
        for chunk in r.iter_content(8192):
            if chunk:
                f.write(chunk)
                got += len(chunk)
                if total:
                    print(f"\r进度: {got*100//total}% ({got//1024}KB/{total//1024}KB)", end='')
    
    # 检查文件大小
    if os.path.getsize(fname) < 1000:
        print(f"\n文件太小，可能下载失败")
        return False
    
    print(f"\n完成: {fname}")
    return True

def main():
    print("="*40)
    print("  抖音下载 v2.0 - 修复版")
    print("="*40)
    
    # 获取链接
    link = sys.argv[1] if len(sys.argv) > 1 else input("\n粘贴分享链接: ").strip()
    if not link:
        return
    
    link = get_url(link)
    print(f"\n链接: {link}")
    
    # 获取视频ID（通过重定向）
    video_id = None
    real_url = link
    
    try:
        r = requests.get(link, headers=HEADERS, allow_redirects=True, timeout=15)
        real_url = r.url
        video_id = get_video_id_from_url(real_url)
    except Exception as e:
        print(f"请求失败: {e}")
    
    print(f"真实地址: {real_url[:70]}...")
    print(f"视频ID: {video_id}")
    
    if not video_id:
        print("无法获取视频ID")
        return
    
    # 直接用干净的URL获取视频信息
    clean_url = f"https://www.iesdouyin.com/share/video/{video_id}/"
    print(f"请求: {clean_url}")
    
    result = get_info_web(clean_url, None)
    if not result:
        print("\n获取失败，可能原因:")
        print("  1. 视频已删除或设为私密")
        print("  2. 网络问题")
        return
    
    item, is_img = result[0], result[1]
    
    author = item.get('author', {}).get('nickname', '未知')
    desc = item.get('desc', '')[:30]
    
    print(f"\n作者: {author}")
    print(f"描述: {desc}")
    
    # 检查是否图文
    images = item.get('images', [])
    is_img = is_img or len(images) > 0
    
    print(f"类型: {'图文' if is_img else '视频'}")
    
    # 文件名处理
    fname = re.sub(r'[\\/:*?"<>|\n]', '_', desc) or 'douyin'
    cid = item.get('aweme_id', '') or video_id or ''
    
    # 确保保存目录存在
    os.makedirs(SAVE_PATH, exist_ok=True)
    
    if is_img and images:
        # 下载图片
        print(f"图片数: {len(images)}")
        
        for i, img in enumerate(images, 1):
            url_list = img.get('url_list', [])
            if not url_list:
                continue
            url = url_list[0]
            ext = '.jpg' if 'jpeg' in url or '.jpg' in url else '.png'
            name = f"{fname}_{cid}_{i}{ext}" if len(images) > 1 else f"{fname}_{cid}{ext}"
            dl_file(url, os.path.join(SAVE_PATH, name))
    else:
        # 下载视频
        v = item.get('video', {})
        
        # 尝试多种视频地址
        play_urls = []
        
        # 优先使用无水印地址
        if v.get('play_addr'):
            play_urls.extend(v['play_addr'].get('url_list', []))
        if v.get('download_addr'):
            play_urls.extend(v['download_addr'].get('url_list', []))
        if v.get('play_addr_h264'):
            play_urls.extend(v['play_addr_h264'].get('url_list', []))
        
        # 备用：从动态API获取
        if not play_urls and video_id:
            api_url = f"https://www.iesdouyin.com/aweme/v1/play/?video_id={video_id}&ratio=1080p"
            play_urls.append(api_url)
        
        if not play_urls:
            print("拿不到视频地址")
            return
        
        # 尝试下载
        for vurl in play_urls:
            if not vurl:
                continue
            # 去水印处理
            vurl = vurl.replace('/playwm/', '/play/')
            if dl_file(vurl, os.path.join(SAVE_PATH, f"{fname}_{cid}.mp4")):
                break

if __name__ == '__main__':
    main()
