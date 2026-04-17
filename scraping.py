# Khai báo thư viện
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium import webdriver
from bs4 import BeautifulSoup
import time
import csv
import os

# Đường dẫn cần thu thập bình luận
url = 'https://www.lazada.vn/products/pdp-i3229551793-s15511230153.html?pvid=d5b3ab1c-82c4-4297-b8f6-d0b4ce6c18e4&search=jfy&scm=1007.17519.492200.0&priceCompare=skuId%3A15511230153%3Bsource%3Atpp-recommend-plugin-32104%3Bsn%3Ad5b3ab1c-82c4-4297-b8f6-d0b4ce6c18e4%3BoriginPrice%3A340104%3BdisplayPrice%3A340104%3BsinglePromotionId%3A900000091545151%3BsingleToolCode%3ApromPrice%3BvoucherPricePlugin%3A0%3Btimestamp%3A1776410500676&spm=a2o4n.homepage.just4u.d_3229551793'

# Khởi tạo trình duyệt ảo
edge_options = Options()
edge_options.add_argument("--start-maximized")
driver = webdriver.Edge(options=edge_options)
print("Đang mở trang web...")
driver.get(url)

# Định nghĩa hàm thu thập bình luận (trong từng trang)
def extract_page_reviews(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    page_data = []

    review_blocks = soup.find_all("div", class_="item")

    for block in review_blocks:
        reviewer_tag = block.find("span", class_="reviewer")
        reviewer_name = reviewer_tag.get_text(strip=True) if reviewer_tag else "N/A"

        time_tag = block.find("span", class_="time")
        review_date = time_tag.get_text(strip=True) if time_tag else "N/A"

        helpful_tag = block.find("span", class_="item-content-like-content-text")
        helpfulness = helpful_tag.get_text(strip=True) if helpful_tag else "N/A"

        comment_div = block.find("div", class_="item-content-main-content-reviews-item")
        comment_text = comment_div.get_text(strip=True) if comment_div else ""

        if comment_text or reviewer_name != "N/A":
            page_data.append({
                "User": reviewer_name,
                "Date": review_date,
                "Helpfulness": helpfulness,
                "Comment": comment_text
            })

    return page_data

# Khởi tạo danh sách các bình luận
all_reviews = []

try:
    # Thục hiện cuộn xuống phần bình luận
    print("Đang cuộn xuống phần bình luận!")

    current_pos = 0
    target_pos = 2000
    
    while current_pos < target_pos:
        current_pos += 500
        driver.execute_script(f"window.scrollTo(0, {current_pos});")
        time.sleep(1.5)
    
    # Tránh trường hợp dữ liệu không kịp load
    time.sleep(3)

    # Tiến hành thu thập dữ liệu của từng trang (quan trọng nhất!)
    for page in range(3):
        print(f"Đang thu thập trang {page + 1}")

        # Khi sang trang mới thì trình duyệt sư tự động "vuốt" trang lên trên. Hàm dưới này ngăn chặn điều đó
        driver.execute_script("window.scrollTo(0, 800);")

        # Thu thập bình luận muehehehe
        reviews = extract_page_reviews(driver.page_source)
        all_reviews.extend(reviews)
        print(f"Lấy được {len(reviews)} bình luận.")

        try:
            # Để sang được trang kế tiếp thì phải nhấn nút "Next Page". Đó là mục đích của hàm này.
            next_button = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "li[title='Next Page'].iweb-pagination-next"))
            )
            next_button.click()

            # Tương tự. Tránh trường hợp không tải kịp dữ liệu.
            print("Đang đợi dữ liệu load...")
            time.sleep(4)
        except:
            # Như nội dung in :D
            print("Đã hết trang hoặc bị chặn/Captcha.")
            break
finally:
    # Lưu tất cả các thu thập được vào bình luận vào một file csv
    with open("lazada_final.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["User", "Date", "Helpfulness", "Comment"])
        writer.writeheader()
        writer.writerows(all_reviews)

    print(f"Đã lưu tổng cộng {len(all_reviews)} bình luận.")

    # Tắt trình duyệt, tránh trường hợp tốn RAM :P
    driver.quit()
