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
import re

# Đường dẫn cần thu thập bình luận
url = 'https://www.lazada.vn/products/pdp-i2658538107-s12991293291.html?c=&channelLpJumpArgs=&clickTrackInfo=query%253ASkincare%253Bnid%253A2658538107%253Bsrc%253ALazadaMainSrp%253Brn%253Aab79e102239e9fd323522c575a885a79%253Bregion%253Avn%253Bsku%253A2658538107_VNAMZ%253Bprice%253A134227%253Bclient%253Adesktop%253Bsupplier_id%253A200682656048%253Bsession_id%253A%253Bbiz_source%253Aall_channel%253Bslot%253A0%253Butlog_bucket_id%253A470687%253Basc_category_id%253A2283%253Bitem_id%253A2658538107%253Bsku_id%253A12991293291%253Bshop_id%253A4747665%253BtemplateInfo%253A155386_D_E_G%2523-1_A3_C%2523&freeshipping=1&fs_ab=2&fuse_fs=&lang=en&location=Vietnam&price=134227&priceCompare=skuId%3A12991293291%3Bsource%3Alazada-search-voucher%3Bsn%3Aab79e102239e9fd323522c575a885a79%3BoriginPrice%3A134227%3BdisplayPrice%3A134227%3BsinglePromotionId%3A900000609072668%3BsingleToolCode%3AmillionSubsidy%3BvoucherPricePlugin%3A0%3Btimestamp%3A1776435954996&ratingscore=4.940639269406392&request_id=ab79e102239e9fd323522c575a885a79&review=438&sale=2242&search=1&source=search&spm=a2o4n.searchlist.list.0&stock=1'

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

        # Tên người bình luận
        reviewer_tag = block.find("span", class_="reviewer")
        reviewer_name = reviewer_tag.get_text(strip=True) if reviewer_tag else "N/A"

        # Thời gian bình luận
        time_tag = block.find("span", class_="time")
        review_date = time_tag.get_text(strip=True) if time_tag else "N/A"

        # Số lượng người thấy bài bình luận hữu dụng
        helpful_tag = block.find("span", class_="item-content-like-content-text")
        # helpfulness = helpful_tag.get_text(strip=True) if helpful_tag else "N/A"
        if helpful_tag:
            raw_text = helpful_tag.get_text(strip=True)
            match = re.search(r'\d+', raw_text)
            helpfulness = match.group() if match else "0"
        else:
            helpfulness = "0"

        # Đánh giá
        star_count = 0
        star_container = block.find("div", class_="i-rate")
        if star_container:
            yellow_starts = star_container.find_all("path", style=lambda x: x and "rgb(255, 200, 60)" in x)
            star_count = len(yellow_starts)

        # Bình luận :D
        comment_div = block.find("div", class_="item-content-main-content-reviews-item")
        comment_text = comment_div.get_text(strip=True) if comment_div else ""

        if comment_text or reviewer_name != "N/A":
            page_data.append({
                "review/profileName": reviewer_name,
                "review/time": review_date,
                "review/helpfulness": helpfulness,
                "review/score": star_count,
                "review/text": comment_text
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
    for page in range(1):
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
        writer = csv.DictWriter(f, fieldnames=["review/profileName", "review/time", "review/helpfulness", "review/score", "review/text"])
        writer.writeheader()
        writer.writerows(all_reviews)

    print(f"Đã lưu tổng cộng {len(all_reviews)} bình luận.")

    # Tắt trình duyệt, tránh trường hợp tốn RAM :P
    driver.quit()
