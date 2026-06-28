"""猫眼TOP100电影爬虫 —— 保存到 MongoDB（纯净无错版）"""
import requests
from lxml import etree
import time
import random
from pymongo import MongoClient

class MaoyanSpider:
    def __init__(self):
        self.url = "https://www.maoyan.com/board/4?offset={}"
        self.headers = {
            "User-Agent": "User-Agent,Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 6.0)",
            "Referer": "https://www.maoyan.com/",
            'Cookie': '__mta=244211386.1775129201218.1775129201218.1775129229726.2; uuid_n_v=v1; uuid=D1EB73402E8611F1913F55F5896137C2E004200A65974A1CA61BBCCE6394BD85; _csrf=2b730ce8c77a931fe3ecc600a7ca9e92fd1ebde8b2bc8f42693cd7766934e76c; _lxsdk_cuid=19d4df20a04c8-027b9ebd11bb8e-4c657b58-13c680-19d4df20a04c8; _lxsdk=D1EB73402E8611F1913F55F5896137C2E004200A65974A1CA61BBCCE6394BD85; _lxsdk_s=19d4df20a06-705-1d8-87d%7C%7C4'

        }
        self.movies = []

        # 连接 MongoDB（本地默认端口，最稳定）
        self.client = MongoClient("localhost", 27017)
        self.db = self.client["maoyan_db"]
        self.collection = self.db["top100_movies"]

    def get_html(self, url):
        try:
            time.sleep(random.uniform(1, 2))
            res = requests.get(url, headers=self.headers, timeout=10)
            return res.text
        except:
            return ""

    def parse_html(self, html):
        tree = etree.HTML(html)
        items = tree.xpath('//dl[@class="board-wrapper"]/dd')

        for item in items:
            movie = {}
            # 排名
            rank = item.xpath('./i[1]/text()')
            movie["排名"] = rank[0].strip() if rank else ""

            # 电影名
            name = item.xpath('.//p[@class="name"]/a/@title')
            movie["电影名"] = name[0].strip() if name else ""

            # 主演
            star = item.xpath('.//p[@class="star"]/text()')
            movie["主演"] = star[0].strip().replace("主演：", "") if star else ""

            # 时间
            time_str = item.xpath('.//p[@class="releasetime"]/text()')
            movie["上映时间"] = time_str[0].strip().replace("上映时间：", "") if time_str else ""

            # 评分
            score_i = item.xpath('.//p[@class="score"]/i/text()')
            movie["评分"] = "".join(score_i).strip() if score_i else ""

            self.movies.append(movie)

    def save_mongodb(self):
        if self.movies:
            self.collection.insert_many(self.movies)
            print(f"✅ 成功保存 {len(self.movies)} 条数据到 MongoDB")

    def run(self):
        print("开始爬取猫眼TOP100电影...")
        for i in range(0, 100, 10):
            html = self.get_html(self.url.format(i))
            self.parse_html(html)
            print(f"已爬取第 {i//10 + 1} 页")

        self.save_mongodb()
        print("🎉 爬取 & 保存 MongoDB 全部完成！")

if __name__ == '__main__':
    spider = MaoyanSpider()
    spider.run()