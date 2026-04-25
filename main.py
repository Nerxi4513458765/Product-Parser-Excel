import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time 
import logging
import csv


logging.basicConfig(
    filename="books_loging.log",
    level=logging.INFO,
    format = "%(asctime)s | %(levelname)s | %(message)s ",
    encoding="utf-8"
)
def safe_get(url, max_retries = 2, delay = 2):
    for i in range(1, max_retries+1):
        try:
            logging.info(f"Запрос: {i} : {url}")
            responce = requests.get(url, timeout=10)
            responce.raise_for_status()
            logging.info("Страница получена успешно")
            return responce
        except requests.exceptions.RequestException as e:
            logging.error(f"Попытка {i} не удалась {e}")
            if i<max_retries:
                time.sleep(delay)
            else:
                logging.error(f"Попытки получения ответа от сервера исчерпаны")
                raise RuntimeError(f"Сеть не доступна для {url}") from e
            
url = "https://books.toscrape.com/catalogue/category/books/mystery_3/page-1.html?"

page_num = 1

with open("books_mistery.csv", "w", encoding="utf-8-sig", newline="")as f:
    writer = csv.writer(f, delimiter=";")
    writer.writerow(["Название книги", "Цена", "Наличие", "Ссылка", "Рейтинг"])
    while True:
        try:
            responce = safe_get(url)
            soup = BeautifulSoup(responce.text, "html.parser")
            rows = soup.find_all("article", class_="product_pod")
            if not rows:
                logging.error("Страница не найдена")
            else:
                for r in rows:
                    name = r.find("h3").a["title"].strip()
                    price = r.find("p", class_="price_color").text.strip("Â£\n\t")
                    stock = r.find("p", class_="instock availability").text.strip()
                    http = r.find("a")["href"]
                    real_http = urljoin(url, http)
                    rating_map = {"One": 1, "Two": 2, "Three":3, "Four":4, "Five":5}
                    rating_tag = r.find("p", class_="star-rating")
                    if rating_tag:
                        class_list = rating_tag.get("class", [])
                        if len(class_list) >1:
                            rating_one = class_list[1]
                            rating_num = rating_map.get(rating_one, 0)
                        else:
                            rating_num = 0
                    else:
                        rating_num = 0
                    writer.writerow([name, price, stock, real_http, rating_num])
                next_button = soup.find("li", class_="next")
                if next_button:
                    next_real=next_button.find("a")["href"]
                    url = urljoin(real_http, next_real)
                    time.sleep(1)
                else:
                    logging.info("Все страницы собраны")
                    break
        except Exception as main_error:
            logging.critical(f"Ошибка при парсинге страницы {url} : {main_error}")
            break