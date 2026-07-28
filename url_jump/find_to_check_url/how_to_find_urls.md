# 如何收集可能存在URL跳转漏洞的网址

## 1. Google Dorking（搜索引擎语法）

零工具依赖，最简单的起步方式。利用搜索引擎的高级搜索语法，直接筛选含跳转参数的URL。

常用语法：

```
inurl:url= site:example.com
inurl:redirect= site:example.com
inurl:goto= site:example.com
inurl:next= site:example.com
inurl:callback= site:example.com
inurl:return= site:example.com
inurl:destination= site:example.com
inurl:redir= site:example.com
inurl:forward= site:example.com
inurl:continue= site:example.com
```

将 `site:` 后替换为你要测试的目标域名即可。

组合搜索示例：

```
inurl:url= OR inurl:redirect= site:example.com
```

---

## 2. 从目标站点自身爬取

用爬虫工具爬取目标站点，收集所有含查询参数的URL，再筛选出含跳转关键词的。

常用工具：

| 工具 | 说明 | 安装 |
|------|------|------|
| hakrawler | 轻量级爬虫，快速提取页面中的URL | `go install github.com/hakluke/hakrawler@latest` |
| Dirsearch | 目录扫描，也会发现带参数的URL | `pip install dirsearch` |
| crawlergo | 基于Chrome headless的动态爬虫 | 从GitHub releases下载 |

使用示例：

```bash
echo https://example.com | hakrawler -depth 3 | grep -E "url=|redirect=|goto=" > urls.txt
```

---

## 3. 历史URL收集

从各大互联网档案馆和URL聚合服务中获取目标域名的历史URL，往往能找到已下线但参数仍然有效的页面。

常用工具：

| 工具 | 说明 | 安装 |
|------|------|------|
| waybackurls | 从 Wayback Machine 获取历史URL | `go install github.com/tomnomnom/waybackurls@latest` |
| gau | 聚合多个来源的URL（Wayback、CommonCrawl、URLScan） | `go install github.com/lc/gau/v2/cmd/gau@latest` |

使用示例：

```bash
echo example.com | waybackurls | grep -E "url=|redirect=|goto=" > urls.txt

echo example.com | gau | grep -E "url=|redirect=|goto=" > urls.txt
```

---

## 4. 子域名收集 + 批量爬取

先收集目标的所有子域名，再逐个爬取收集URL，扩大覆盖面。

常用工具：

| 工具 | 说明 | 安装 |
|------|------|------|
| subfinder | 被动子域名收集 | `go install github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest` |
| OneForAll | 综合子域名收集工具 | `git clone https://github.com/shmilylty/OneForAll` |

流程示例：

```bash
# 1. 收集子域名
subfinder -d example.com -o subdomains.txt

# 2. 逐个爬取URL
cat subdomains.txt | waybackurls | grep -E "url=|redirect=|goto=" > urls.txt
```

---

## 5. 漏洞赏金平台

在合法范围内测试，目标范围明确。

| 平台 | 地址 |
|------|------|
| HackerOne | https://hackerone.com |
| Bugcrowd | https://bugcrowd.com |
| Intigriti | https://intigriti.com |
| 补天 | https://butian.net |
| 漏洞盒子 | https://vulbox.com |

---

## 完整收集流程推荐

```
1. Google Dorking 快速获取一批初始URL
2. subfinder 收集子域名
3. waybackurls / gau 获取历史URL
4. hakrawler 爬取当前页面URL
5. 合并去重，筛选含跳转参数的URL
6. 导入 to_hunting_url.yaml 进行测试
```

批量处理脚本示例：

```bash
#!/bin/bash
DOMAIN=$1

echo "[*] Collecting subdomains..."
subfinder -d $DOMAIN -silent -o subs.txt

echo "[*] Collecting URLs from wayback..."
cat subs.txt | waybackurls > all_urls.txt

echo "[*] Collecting URLs from gau..."
cat subs.txt | gau >> all_urls.txt

echo "[*] Filtering redirect params..."
cat all_urls.txt | grep -iE "url=|redirect=|goto=|next=|callback=|return=|destination=|redir=|forward=|continue=" | sort -u > filtered_urls.txt

echo "[*] Done: filtered_urls.txt"
```
