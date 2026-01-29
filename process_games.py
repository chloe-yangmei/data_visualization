import csv
import requests
import time
import re
from bs4 import BeautifulSoup
import urllib3
import os
import sys

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def scrape_steam_store(link, original_title):
    max_retries = 3  # 减少重试次数，避免长时间阻塞
    retry_delay = 2  # 减少初始重试延迟
    
    print(f"Entering scrape_steam_store for: {original_title}")
    print(f"Link: {link}")
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Cache-Control': 'max-age=0'
    }
    
    connect_timeout = 10  # 减少连接超时
    read_timeout = 20  # 减少读取超时
    
    for retry in range(max_retries):
        try:
            print(f"Attempt {retry + 1}/{max_retries}")
            
            # 直接使用requests.get，不使用Session，避免可能的连接池问题
            print("Trying to send request...")
            start_time = time.time()
            response = requests.get(link, headers=headers, allow_redirects=True, timeout=(connect_timeout, read_timeout), verify=False)
            end_time = time.time()
            print(f"Request completed in {end_time - start_time:.2f} seconds")
            print(f"Response status code: {response.status_code}")
            print(f"Final URL: {response.url}")
            
            if response.status_code != 200:
                print(f"Non-200 status code: {response.status_code}")
                if retry < max_retries - 1:
                    print(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    continue
                else:
                    print("Max retries reached, returning default values")
                    return {
                        'title': original_title,
                        'price': '0',
                        'peak_players': '0'
                    }
            
            # 快速检查响应内容
            if len(response.text) < 1000:
                print("Response text too short, possible error")
                if retry < max_retries - 1:
                    print(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                    retry_delay *= 2
                    continue
                else:
                    print("Max retries reached, returning default values")
                    return {
                        'title': original_title,
                        'price': '0',
                        'peak_players': '0'
                    }
            
            print("Trying to parse response...")
            start_time = time.time()
            soup = BeautifulSoup(response.text, 'html.parser')
            end_time = time.time()
            print(f"Successfully parsed response in {end_time - start_time:.2f} seconds")
            
            # 提取标题
            print("Trying to extract title...")
            title = original_title
            title_element = soup.find('div', id='appHubAppName')
            if title_element:
                title = title_element.get_text(strip=True)
                print(f"Found title: {title}")
            else:
                print("No title element found")
            
            # 提取价格
            print("Trying to extract price...")
            price = '0'
            # 使用更多的价格选择器
            price_selectors = [
                ('div', 'game_purchase_price'),
                ('div', 'discount_final_price'),
                ('span', 'price'),
                ('div', 'price_value')
            ]
            
            found_price = False
            for tag, class_name in price_selectors:
                if found_price:
                    break
                price_elements = soup.find_all(tag, class_=class_name)
                print(f"Trying selector {tag}.{class_name}: found {len(price_elements)} elements")
                for price_element in price_elements:
                    try:
                        price_text = price_element.get_text(strip=True)
                        if price_text:
                            print(f"Price text: {price_text}")
                            # 跳过包含"Demo"、"Trailer"等非价格文本
                            if any(keyword in price_text.lower() for keyword in ['demo', 'trailer', 'bundle', 'pack', 'edition']):
                                print("Skipping non-price text")
                                continue
                            # 检查是否包含货币符号或明确的价格标识
                            if any(c in price_text for c in ['¥', '$', '€', '£', '₹', 'руб', 'price', 'Price']):
                                if 'free' in price_text.lower():
                                    price = '0'
                                    print("Game is free")
                                    found_price = True
                                    break
                                else:
                                    # 更精确的价格匹配，确保提取的是合理的价格
                                    price_match = re.search(r'[\d,]+\.?\d*', price_text)
                                    if price_match:
                                        extracted_price = price_match.group().replace(',', '')
                                        # 检查价格是否合理（避免提取年份等非价格数字）
                                        try:
                                            price_float = float(extracted_price)
                                            # 价格通常不会超过10000，也不会是单个数字（除非是免费）
                                            if 0 < price_float < 10000 or len(extracted_price) > 1:
                                                price = extracted_price
                                                print(f"Found price: {price}")
                                                found_price = True
                                                break
                                            else:
                                                print(f"Skipping unreasonable price: {extracted_price}")
                                        except ValueError:
                                            print(f"Skipping non-numeric price: {extracted_price}")
                    except Exception as e:
                        print(f"Error processing price element: {e}")
            print(f"Extracted price: {price}")
            
            # 提取峰值玩家数（用所有语言总测评数量代替）
            print("Trying to extract peak players...")
            peak_players = '0'
            
            # 尝试从评论部分提取
            print("1. Searching for review section...")
            review_section = soup.find('div', id='userReviews')
            if review_section:
                print("Found review section")
                review_text = review_section.get_text(strip=True)
                # 提取评论数量，避免提取年份等非相关数字
                # 搜索包含评论数量的模式
                review_count_match = re.search(r'(共|Total|All)\s*[\d,]+\s*(条|reviews|評価)', review_text, re.IGNORECASE)
                if review_count_match:
                    number_match = re.search(r'[\d,]+', review_count_match.group())
                    if number_match:
                        peak_players = number_match.group().replace(',', '')
                        print(f"Found peak players from review section: {peak_players}")
                else:
                    # 如果没有找到特定模式，尝试提取所有数字，但排除年份
                    all_numbers = re.findall(r'[\d,]+', review_text)
                    for num_str in all_numbers:
                        num = num_str.replace(',', '')
                        # 排除年份（2000-2030之间的数字）和单个数字
                        if len(num) > 1 and not (2000 <= int(num) <= 2030):
                            peak_players = num
                            print(f"Found peak players from review section: {peak_players}")
                            break
            else:
                print("No review section found")
            
            # 限制处理时间，避免在单个页面上花费太多时间
            if peak_players == '0':
                print("2. Searching for peak/players elements...")
                # 只搜索前50个元素，加快处理速度
                all_elements = soup.find_all(['div', 'span', 'p'])[:50]
                print(f"Searching first 50 elements")
                for element in all_elements:
                    try:
                        text = element.get_text(strip=True).lower()
                        if 'peak' in text and 'player' in text:
                            number_match = re.search(r'[\d,]+', element.get_text(strip=True))
                            if number_match:
                                peak_players = number_match.group().replace(',', '')
                                print(f"Found peak players from element: {peak_players}")
                                break
                    except Exception as e:
                        print(f"Error processing element: {e}")
            
            print(f"Final peak players: {peak_players}")
            return {
                'title': title,
                'price': price,
                'peak_players': peak_players
            }
        except Exception as e:
            print(f"Error in scrape_steam_store: {e}")
            import traceback
            traceback.print_exc()
            if retry < max_retries - 1:
                print(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                print("Max retries reached, returning default values")
                return {
                    'title': original_title,
                    'price': '0',
                    'peak_players': '0'
                }

def process_games_data(input_file, output_file):
    processed_data = []
    failed_records = []
    batch_size = 10  # 每处理10行就写入一次
    start_row = 0  # 开始处理的行号，用于断点续传
    
    try:
        if not os.path.exists(input_file):
            print(f"Input file does not exist: {input_file}")
            return processed_data
        
        output_dir = os.path.dirname(output_file)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 首先计算总行数
        print("Calculating total rows...")
        with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
            total_rows = sum(1 for _ in f)
        print(f"Total rows in input file: {total_rows}")
        
        # 检查输出文件是否存在，如果存在则计算已经处理的行数
        if os.path.exists(output_file):
            with open(output_file, 'r', encoding='utf-8', errors='replace') as f:
                start_row = sum(1 for _ in f) - 1  # 减去表头行
            print(f"Output file already exists, will continue processing from row {start_row + 1}")
        else:
            # 初始化输出文件，写入表头
            with open(output_file, 'w', encoding='utf-8', newline='') as f:
                fieldnames = ['ids', 'title', 'price', 'peak_players', 'review', 'link', 'Released', 'Short_Description', 'genre', 'image']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
            print("Initialized output file with header")
        
        # 然后重新打开文件进行处理
        print("Opening file for processing...")
        with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
            reader = csv.DictReader(f)
            print(f"CSV headers: {reader.fieldnames}")
            
            # 跳过已经处理的行
            for _ in range(start_row):
                try:
                    next(reader)
                except StopIteration:
                    print("Reached end of file while skipping processed rows")
                    break
            
            i = start_row
            while True:
                try:
                    try:
                        if (i + 1) % 10 == 0:
                            print(f"Trying to read row {i + 1}")
                        row = next(reader)
                        if (i + 1) % 10 == 0:
                            print(f"Successfully read row {i + 1}")
                    except StopIteration:
                        print("Reached end of file")
                        break
                    except Exception as e:
                        print(f"Error reading row {i + 1}: {e}")
                        import traceback
                        traceback.print_exc()
                        i += 1
                        time.sleep(2)
                        continue
                    
                    i += 1
                    
                    if i % 10 == 0:
                        print(f"Processing row {i}/{total_rows}")
                    
                    try:
                        if 'link' not in row:
                            if i % 10 == 0:
                                print(f"Row {i} missing 'link' key")
                            game_data = {
                                'title': row.get('title', ''),
                                'price': '0',
                                'peak_players': '0'
                            }
                        else:
                            if i % 10 == 0:
                                print(f"Processing link: {row['link']}")
                            game_data = scrape_steam_store(row['link'], row.get('title', ''))
                            if i % 10 == 0:
                                print(f"Scraped data: {game_data}")
                    except Exception as e:
                        print(f"Error scraping row {i}: {e}")
                        import traceback
                        traceback.print_exc()
                        game_data = {
                            'title': row.get('title', ''),
                            'price': '0',
                            'peak_players': '0'
                        }
                    
                    if game_data['price'] == '0' and game_data['peak_players'] == '0':
                        if i % 10 == 0:
                            print(f"Adding row {i} to failed records")
                        failed_records.append({
                            'ids': row.get('ids', ''),
                            'title': row.get('title', ''),
                            'link': row.get('link', '')
                        })
                    
                    new_row = {
                        'ids': row.get('ids', ''),
                        'title': game_data['title'],
                        'price': game_data['price'],
                        'peak_players': game_data['peak_players'],
                        'review': row.get('Review', ''),
                        'link': row.get('link', ''),
                        'Released': row.get('Released', ''),
                        'Short_Description': row.get('Short_Description', ''),
                        'genre': row.get('genre', ''),
                        'image': row.get('image', '')
                    }
                    
                    processed_data.append(new_row)
                    if i % 10 == 0:
                        print(f"Added row {i} to processed data")
                    
                    # 每处理batch_size行就写入一次数据
                    if i % batch_size == 0:
                        print(f"Writing batch {i//batch_size} to output file...")
                        with open(output_file, 'a', encoding='utf-8', newline='') as f:
                            fieldnames = ['ids', 'title', 'price', 'peak_players', 'review', 'link', 'Released', 'Short_Description', 'genre', 'image']
                            writer = csv.DictWriter(f, fieldnames=fieldnames)
                            writer.writerows(processed_data)
                        processed_data = []  # 清空processed_data列表
                        print(f"Successfully wrote batch {i//batch_size} to output file")
                    
                    # 增加请求间隔，避免被Steam限制
                    if i % 5 == 0:
                        print("Waiting 2 seconds...")
                        time.sleep(2)
                    else:
                        print("Waiting 1 second...")
                        time.sleep(1)
                except Exception as e:
                    print(f"Error processing row {i}: {e}")
                    import traceback
                    traceback.print_exc()
                    # 不要增加i，因为我们还没有成功处理这一行
                    time.sleep(2)
                    continue
    except Exception as e:
        print(f"Error processing file: {e}")
        import traceback
        traceback.print_exc()
    
    # 处理剩余的数据
    if processed_data:
        print(f"Writing remaining {len(processed_data)} records to output file...")
        with open(output_file, 'a', encoding='utf-8', newline='') as f:
            fieldnames = ['ids', 'title', 'price', 'peak_players', 'review', 'link', 'Released', 'Short_Description', 'genre', 'image']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writerows(processed_data)
        print(f"Successfully wrote remaining {len(processed_data)} records to output file")
    
    if failed_records:
        try:
            print(f"Trying to write {len(failed_records)} failed records")
            with open('data/failed_records.csv', 'w', encoding='utf-8', newline='') as f:
                fieldnames = ['ids', 'title', 'link']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(failed_records)
            print(f"Successfully wrote {len(failed_records)} failed records to data/failed_records.csv")
        except Exception as e:
            print(f"Error writing failed records: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("No failed records")
    
    print("Processing complete")
    return processed_data

if __name__ == '__main__':
    input_file = 'data/games_raw.csv'
    output_file = 'data/games_processed.csv'
    
    print("Starting game data processing...")
    print(f"Input file: {input_file}")
    print(f"Output file: {output_file}")
    print(f"Python version: {sys.version}")
    print(f"Current working directory: {os.getcwd()}")
    
    start_time = time.time()
    process_games_data(input_file, output_file)
    end_time = time.time()
    
    print(f"Total time: {end_time - start_time} seconds")
    print("Game data processing finished!")
