import logging

from scraper.config import ROOT_URL
from scraper.crawl import crawl


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    crawl(ROOT_URL)


if __name__ == "__main__":
    main()
