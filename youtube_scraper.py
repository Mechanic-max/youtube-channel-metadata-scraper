import csv
import os
import time

import gspread
import pandas as pd
from dotenv import load_dotenv
from google.oauth2 import service_account
from scrapy.selector import Selector
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

load_dotenv()

channel_handle = os.getenv("YOUTUBE_CHANNEL_HANDLE", "@example")
item_links = [
    f"https://www.youtube.com/{channel_handle}/videos",
    f"https://www.youtube.com/{channel_handle}/shorts",
    f"https://www.youtube.com/{channel_handle}/streams",
]
OUT_NAME = "output.xlsx"


class YouTubeChannelScraper:
    """Scrapes video, short, and livestream metadata from a YouTube channel."""

    count = 0

    def start(self):
        options = Options()
        options.add_experimental_option("detach", True)
        # options.add_argument("--headless")
        # options.add_argument("--no-sandbox")
        # options.add_argument("--disable-gpu")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
        )
        options.add_argument("start-maximized")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        self.driver = webdriver.Chrome(options=options)

    def target_url(self, link):
        self.driver.get(link)
        time.sleep(5)
        print("Main_links:", link)
        video_type = "regular"
        if "videos" in link:
            video_type = "regular"
        elif "shorts" in link:
            video_type = "shorts"
        elif "streams" in link:
            video_type = "live"
        self.scrolling()
        self.link_scrap(video_type)

    def scrolling(self):
        scroll_pause_time = 8
        last_height = self.driver.execute_script(
            "return document.documentElement.scrollHeight"
        )
        while True:
            self.driver.execute_script(
                "window.scrollTo(0, document.documentElement.scrollHeight);"
            )
            time.sleep(scroll_pause_time)
            new_height = self.driver.execute_script(
                "return document.documentElement.scrollHeight"
            )
            if new_height == last_height:
                print("Reached end of channel feed.")
                break
            last_height = new_height

    def link_scrap(self, video_type):
        html = self.driver.page_source
        resp = Selector(text=html)
        total_links = resp.xpath("//a[@id='video-title-link']/@href").getall()
        if not total_links:
            total_links = resp.xpath(
                "//a[@class='yt-simple-endpoint focus-on-expand style-scope ytd-rich-grid-slim-media']/@href"
            ).getall()
        for li in total_links:
            li = "https://www.youtube.com" + str(li).strip()
            with open("links.csv", "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([li, video_type])

    def scrape_video(self):
        with open("links.csv", "r", encoding="utf-8") as input_file:
            reader = csv.reader(input_file, delimiter=",")
            for row in reader:
                link = row[0]
                type_of_video = row[1]
                self.driver.get(link)
                time.sleep(6)
                print(link)
                html = self.driver.page_source
                resp = Selector(text=html)

                if type_of_video != "shorts":
                    title = resp.xpath(
                        "normalize-space(//h1[@class='style-scope ytd-watch-metadata']//text()[last()])"
                    ).extract_first()
                    like = resp.xpath(
                        "normalize-space((//button[@class='yt-spec-button-shape-next yt-spec-button-shape-next--tonal yt-spec-button-shape-next--mono yt-spec-button-shape-next--size-m yt-spec-button-shape-next--icon-leading yt-spec-button-shape-next--segmented-start ']/div[@class='cbox yt-spec-button-shape-next__button-text-content']/span[@class='yt-core-attributed-string yt-core-attributed-string--white-space-no-wrap'])[1])"
                    ).extract_first()
                    views = resp.xpath(
                        "normalize-space(//span[@class='view-count style-scope ytd-video-view-count-renderer']/text())"
                    ).extract_first()
                    if views:
                        views = str(views).replace(" views", "").strip()
                    duration = resp.xpath(
                        "normalize-space(//span[@class='ytp-time-duration']/text())"
                    ).extract_first()
                    published_date = resp.xpath(
                        "normalize-space(//span[@id='dot']/following-sibling::yt-formatted-string/text())"
                    ).extract_first()
                else:
                    title = resp.xpath(
                        "normalize-space((//div[@id='badge']/following-sibling::h2)[1]/yt-formatted-string/text())"
                    ).extract_first()
                    like = resp.xpath(
                        "normalize-space((//span[@class='yt-core-attributed-string yt-core-attributed-string--white-space-pre-wrap yt-core-attributed-string--text-alignment-center yt-core-attributed-string--word-wrapping'])[1]/text())"
                    ).extract_first()
                    views = resp.xpath(
                        "normalize-space(//div[@class='factoid style-scope ytd-factoid-renderer' and contains(@aria-label,'views')]/yt-formatted-string[1]/text())"
                    ).extract_first()
                    if views:
                        views = str(views).replace(" views", "").strip()
                    duration = resp.xpath(
                        "normalize-space(//span[@class='ytp-time-duration style-scope ytd-player']/text())"
                    ).extract_first()
                    published_date = resp.xpath(
                        "normalize-space(//div[@class='factoid style-scope ytd-factoid-renderer' and contains(@aria-label,', ')]/@aria-label)"
                    ).extract_first()

                try:
                    df = pd.read_excel(OUT_NAME)
                except Exception as e:
                    df = pd.DataFrame(
                        {
                            "link": [],
                            "title": [],
                            "like": [],
                            "views": [],
                            "duration": [],
                            "published_date": [],
                            "type_of_video": [],
                        }
                    )
                    print(e)

                item = {
                    "link": link,
                    "title": title,
                    "like": like,
                    "views": views,
                    "duration": duration,
                    "published_date": published_date,
                    "type_of_video": type_of_video,
                }
                df = pd.concat([df, pd.DataFrame(item, index=[0])], ignore_index=True)
                df.to_excel(OUT_NAME, index=False)
                # self.save_to_google_sheets(list(item.values()))

    def exit(self):
        self.driver.quit()

    def save_to_google_sheets(self, data):
        credentials_file = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
        sheet_name = os.getenv("GOOGLE_SHEET_NAME", "YouTubeMetadata")

        credentials = service_account.Credentials.from_service_account_file(
            credentials_file,
            scopes=["https://www.googleapis.com/auth/spreadsheets"],
        )
        client = gspread.authorize(credentials)
        spreadsheet = client.open(sheet_name)
        worksheet = spreadsheet.sheet1
        worksheet.append_row(data)


if __name__ == "__main__":
    scraper = YouTubeChannelScraper()
    scraper.start()
    # for item in item_links:
    #     scraper.target_url(item)
    scraper.scrape_video()
    scraper.exit()
