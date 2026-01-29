import csv
import os
import json
import statistics
from datetime import datetime
from collections import Counter

class GameDataPreprocessor:
    def __init__(self, input_file, output_file, report_file):
        self.input_file = input_file
        self.output_file = output_file
        self.report_file = report_file
        self.data = []
        self.headers = []
        self.missing_data = {}
        self.outlier_data = {}
        self.conversion_rules = {}
        self.final_data_info = {}
    
    def read_file(self):
        """读取文件内容并分析字段"""
        print(f"Reading file: {self.input_file}")
        try:
            with open(self.input_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                self.headers = next(reader)
                print(f"Headers: {self.headers}")
                
                for row in reader:
                    if len(row) == len(self.headers):
                        self.data.append(row)
                    else:
                        print(f"Skipping invalid row: {row}")
            
            print(f"Total rows: {len(self.data)}")
            return True
        except Exception as e:
            print(f"Error reading file: {e}")
            return False
    
    def analyze_data_types(self):
        """分析所有字段的数据类型"""
        print("Analyzing data types...")
        data_types = {}
        
        for header in self.headers:
            column_data = [row[self.headers.index(header)] for row in self.data if len(row) > self.headers.index(header)]
            
            # 尝试确定数据类型
            if header in ['price', 'peak_players']:
                data_types[header] = 'continuous'
            elif header in ['review', 'genre']:
                data_types[header] = 'categorical'
            elif header in ['Released']:
                data_types[header] = 'date'
            else:
                data_types[header] = 'other'
        
        self.final_data_info['data_types'] = data_types
        return data_types
    
    def calculate_missing_rates(self):
        """统计所有字段的缺失数量与缺失率"""
        print("Calculating missing rates...")
        total_records = len(self.data)
        missing_info = {}
        
        for header in self.headers:
            missing_count = 0
            for row in self.data:
                if len(row) <= self.headers.index(header) or row[self.headers.index(header)] == '' or row[self.headers.index(header)] == 'NaN':
                    missing_count += 1
            
            missing_rate = (missing_count / total_records) * 100 if total_records > 0 else 0
            missing_info[header] = {
                'missing_count': missing_count,
                'missing_rate': round(missing_rate, 2)
            }
        
        self.missing_data = missing_info
        return missing_info
    
    def handle_missing_values(self):
        """按缺失率阈值处理缺失值"""
        print("Handling missing values...")
        
        # 确定需要剔除的字段
        fields_to_remove = []
        for header, info in self.missing_data.items():
            if info['missing_rate'] > 20:
                fields_to_remove.append(header)
        
        print(f"Fields to remove (missing rate > 20%): {fields_to_remove}")
        
        # 剔除高缺失率字段
        new_headers = [header for header in self.headers if header not in fields_to_remove]
        new_data = []
        
        for row in self.data:
            new_row = []
            for header in new_headers:
                if header in self.headers:
                    idx = self.headers.index(header)
                    if len(row) > idx and row[idx] != '' and row[idx] != 'NaN':
                        new_row.append(row[idx])
                    else:
                        new_row.append('')
                else:
                    new_row.append('')
            new_data.append(new_row)
        
        self.headers = new_headers
        self.data = new_data
        
        print(f"After removing high missing rate fields: {len(self.headers)} fields, {len(self.data)} rows")
        return fields_to_remove
    
    def calculate_iqr(self, values):
        """计算四分位距"""
        sorted_values = sorted(values)
        n = len(sorted_values)
        
        if n == 0:
            return 0, 0, 0
        
        q1_idx = n // 4
        q3_idx = 3 * n // 4
        
        q1 = sorted_values[q1_idx]
        q3 = sorted_values[q3_idx]
        iqr = q3 - q1
        
        return q1, q3, iqr
    
    def identify_outliers(self):
        """使用IQR法识别连续型变量的异常值"""
        print("Identifying outliers...")
        outlier_info = {}
        
        # 处理 price 字段
        if 'price' in self.headers:
            price_idx = self.headers.index('price')
            price_values = []
            
            for row in self.data:
                if len(row) > price_idx and row[price_idx] != '':
                    try:
                        price = float(row[price_idx])
                        price_values.append(price)
                    except ValueError:
                        pass
            
            if price_values:
                q1, q3, iqr = self.calculate_iqr(price_values)
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                outliers = [price for price in price_values if price < lower_bound or price > upper_bound]
                outlier_info['price'] = {
                    'q1': q1,
                    'q3': q3,
                    'iqr': iqr,
                    'lower_bound': lower_bound,
                    'upper_bound': upper_bound,
                    'outlier_count': len(outliers),
                    'outliers': outliers[:10]  # 只保存前10个异常值作为示例
                }
        
        # 处理 peak_players 字段
        if 'peak_players' in self.headers:
            peak_idx = self.headers.index('peak_players')
            peak_values = []
            
            for row in self.data:
                if len(row) > peak_idx and row[peak_idx] != '':
                    try:
                        peak = int(row[peak_idx])
                        peak_values.append(peak)
                    except ValueError:
                        pass
            
            if peak_values:
                q1, q3, iqr = self.calculate_iqr(peak_values)
                lower_bound = q1 - 1.5 * iqr
                upper_bound = q3 + 1.5 * iqr
                
                outliers = [peak for peak in peak_values if peak < lower_bound or peak > upper_bound]
                outlier_info['peak_players'] = {
                    'q1': q1,
                    'q3': q3,
                    'iqr': iqr,
                    'lower_bound': lower_bound,
                    'upper_bound': upper_bound,
                    'outlier_count': len(outliers),
                    'outliers': outliers[:10]  # 只保存前10个异常值作为示例
                }
        
        self.outlier_data = outlier_info
        return outlier_info
    
    def handle_outliers(self):
        """处理连续型变量的异常值"""
        print("Handling outliers...")
        removed_rows = 0
        corrected_rows = 0
        
        # 处理 price 字段的异常值
        if 'price' in self.headers and 'price' in self.outlier_data:
            price_idx = self.headers.index('price')
            price_info = self.outlier_data['price']
            upper_bound = price_info['upper_bound']
            
            new_data = []
            for row in self.data:
                if len(row) > price_idx and row[price_idx] != '':
                    try:
                        price = float(row[price_idx])
                        # 逻辑异常值：价格 < 0
                        if price < 0:
                            removed_rows += 1
                            continue
                        # 极端异常值：价格 > 1000
                        elif price > 1000:
                            # 检查占比
                            total_price_rows = sum(1 for r in self.data if len(r) > price_idx and r[price_idx] != '')
                            outlier_ratio = price_info['outlier_count'] / total_price_rows if total_price_rows > 0 else 0
                            
                            if outlier_ratio <= 0.01:
                                removed_rows += 1
                                continue
                            else:
                                # 用上限值替换
                                row[price_idx] = str(upper_bound)
                                corrected_rows += 1
                    except ValueError:
                        pass
                new_data.append(row)
            self.data = new_data
        
        # 处理 peak_players 字段的异常值
        if 'peak_players' in self.headers and 'peak_players' in self.outlier_data:
            peak_idx = self.headers.index('peak_players')
            peak_info = self.outlier_data['peak_players']
            upper_bound = peak_info['upper_bound']
            
            new_data = []
            for row in self.data:
                if len(row) > peak_idx and row[peak_idx] != '':
                    try:
                        peak = int(row[peak_idx])
                        # 逻辑异常值：峰值玩家数 < 0
                        if peak < 0:
                            removed_rows += 1
                            continue
                        # 极端异常值：峰值玩家数 > 1000000
                        elif peak > 1000000:
                            # 检查占比
                            total_peak_rows = sum(1 for r in self.data if len(r) > peak_idx and r[peak_idx] != '')
                            outlier_ratio = peak_info['outlier_count'] / total_peak_rows if total_peak_rows > 0 else 0
                            
                            if outlier_ratio <= 0.01:
                                removed_rows += 1
                                continue
                            else:
                                # 用上限值替换
                                row[peak_idx] = str(int(upper_bound))
                                corrected_rows += 1
                    except ValueError:
                        pass
                new_data.append(row)
            self.data = new_data
        
        print(f"Removed {removed_rows} rows with outliers")
        print(f"Corrected {corrected_rows} rows with outliers")
        return removed_rows, corrected_rows
    
    def handle_categorical_outliers(self):
        """识别并处理分类变量的异常值"""
        print("Handling categorical outliers...")
        
        # 处理 review 字段
        if 'review' in self.headers:
            review_idx = self.headers.index('review')
            review_values = []
            
            for row in self.data:
                if len(row) > review_idx and row[review_idx] != '':
                    review_values.append(row[review_idx])
            
            if review_values:
                # 计算众数
                review_counter = Counter(review_values)
                most_common = review_counter.most_common(1)
                if most_common:
                    review_mode = most_common[0][0]
                    
                    # 替换无效分类值
                    for row in self.data:
                        if len(row) > review_idx and (row[review_idx] == '' or row[review_idx] == 'NaN'):
                            row[review_idx] = review_mode
        
        # 处理 genre 字段
        if 'genre' in self.headers:
            genre_idx = self.headers.index('genre')
            genre_values = []
            
            for row in self.data:
                if len(row) > genre_idx and row[genre_idx] != '':
                    genre_values.append(row[genre_idx])
            
            if genre_values:
                # 计算众数
                genre_counter = Counter(genre_values)
                most_common = genre_counter.most_common(1)
                if most_common:
                    genre_mode = most_common[0][0]
                    
                    # 替换无效分类值
                    for row in self.data:
                        if len(row) > genre_idx and (row[genre_idx] == '' or row[genre_idx] == 'NaN'):
                            row[genre_idx] = genre_mode
    
    def convert_review_to_score(self):
        """转换评分文本（review字段）为量化数值"""
        print("Converting review to score...")
        review_mapping = {
            'Overwhelmingly Positive': 5.0,
            'Very Positive': 4.0,
            'Positive': 3.0,
            'Mostly Positive': 2.5,
            'Mixed': 2.0,
            'Mostly Negative': 1.5,
            'Negative': 1.0,
            'Very Negative': 0.5,
            'Overwhelmingly Negative': 0.0
        }
        
        # 添加新字段 review_score
        self.headers.append('review_score')
        
        for row in self.data:
            review = ''
            if 'review' in self.headers:
                review_idx = self.headers.index('review')
                if len(row) > review_idx:
                    review = row[review_idx]
            
            score = review_mapping.get(review, 0.0)
            row.append(str(score))
        
        self.conversion_rules['review_to_score'] = review_mapping
    
    def convert_genre_to_main(self):
        """转换游戏类型（genre字段）为主类型并合并小众类型"""
        print("Converting genre to main genre...")
        # 添加新字段 main_genre
        self.headers.append('main_genre')
        
        # 提取所有主类型
        main_genres = []
        for row in self.data:
            genre = ''
            if 'genre' in self.headers:
                genre_idx = self.headers.index('genre')
                if len(row) > genre_idx:
                    genre = row[genre_idx]
            
            # 提取主类型
            main_genre = 'Other'
            if genre and genre.startswith('[') and genre.endswith(']'):
                # 尝试解析 genre 字符串
                try:
                    genre_list = eval(genre)
                    if genre_list:
                        main_genre = genre_list[0]
                except:
                    pass
            
            main_genres.append(main_genre)
            row.append(main_genre)
        
        # 统计主类型占比并合并小众类型
        genre_counter = Counter(main_genres)
        total_genre_rows = len(main_genres)
        genre_ratios = {genre: count / total_genre_rows for genre, count in genre_counter.items()}
        
        # 合并占比 < 3% 的类型为 'Other'
        for row in self.data:
            main_genre_idx = self.headers.index('main_genre')
            if len(row) > main_genre_idx:
                main_genre = row[main_genre_idx]
                if genre_ratios.get(main_genre, 0) < 0.03:
                    row[main_genre_idx] = 'Other'
        
        self.conversion_rules['genre_to_main'] = genre_ratios
    
    def standardize_date(self):
        """转换发布日期（released字段）为标准化日期并提取年份"""
        print("Standardizing date...")
        # 添加新字段 release_year
        self.headers.append('release_year')
        
        # 收集有效的日期
        valid_dates = []
        for row in self.data:
            released = ''
            if 'Released' in self.headers:
                released_idx = self.headers.index('Released')
                if len(row) > released_idx:
                    released = row[released_idx]
            
            if released:
                try:
                    # 尝试解析日期
                    date_obj = datetime.strptime(released, '%Y/%m/%d')
                    valid_dates.append(date_obj)
                except ValueError:
                    pass
        
        # 计算中位数日期
        median_date = None
        if valid_dates:
            valid_dates.sort()
            median_idx = len(valid_dates) // 2
            median_date = valid_dates[median_idx]
        
        # 标准化日期并提取年份
        for row in self.data:
            released = ''
            if 'Released' in self.headers:
                released_idx = self.headers.index('Released')
                if len(row) > released_idx:
                    released = row[released_idx]
            
            standardized_date = ''
            release_year = ''
            
            if released:
                try:
                    # 解析日期
                    date_obj = datetime.strptime(released, '%Y/%m/%d')
                    # 转换为 YYYY-MM-DD 格式
                    standardized_date = date_obj.strftime('%Y-%m-%d')
                    release_year = str(date_obj.year)
                except ValueError:
                    # 使用中位数日期
                    if median_date:
                        standardized_date = median_date.strftime('%Y-%m-%d')
                        release_year = str(median_date.year)
            else:
                # 使用中位数日期
                if median_date:
                    standardized_date = median_date.strftime('%Y-%m-%d')
                    release_year = str(median_date.year)
            
            # 更新 Released 字段
            if 'Released' in self.headers:
                released_idx = self.headers.index('Released')
                if len(row) > released_idx:
                    row[released_idx] = standardized_date
            
            # 添加 release_year 字段
            row.append(release_year)
        
        self.conversion_rules['date_standardization'] = {'median_date': median_date.strftime('%Y-%m-%d') if median_date else None}
    
    def create_price_segment(self):
        """转换价格（price字段）为价格分段（人民币单位）"""
        print("Creating price segments...")
        # 添加新字段 price_segment
        self.headers.append('price_segment')
        
        price_segments = {
            'free': '免费（￥0）',
            'low': '低价（￥0.01-50）',
            'medium': '中价（￥50.01-199）',
            'high': '高价（￥＞199）'
        }
        
        for row in self.data:
            price = 0.0
            if 'price' in self.headers:
                price_idx = self.headers.index('price')
                if len(row) > price_idx and row[price_idx] != '':
                    try:
                        price = float(row[price_idx])
                    except ValueError:
                        pass
            
            # 确定价格分段
            if price == 0:
                segment = price_segments['free']
            elif 0 < price <= 50:
                segment = price_segments['low']
            elif 50 < price <= 199:
                segment = price_segments['medium']
            else:
                segment = price_segments['high']
            
            row.append(segment)
        
        self.conversion_rules['price_segmentation'] = price_segments
    
    def write_output_file(self):
        """输出最终清洁数据文件"""
        print(f"Writing output file: {self.output_file}")
        try:
            with open(self.output_file, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                writer.writerow(self.headers)
                writer.writerows(self.data)
            print(f"Successfully wrote {len(self.data)} rows to {self.output_file}")
            return True
        except Exception as e:
            print(f"Error writing output file: {e}")
            return False
    
    def generate_report(self):
        """生成数据预处理说明报告"""
        print(f"Generating report: {self.report_file}")
        try:
            with open(self.report_file, 'w', encoding='utf-8') as f:
                f.write("# 数据预处理说明\n\n")
                
                # 缺失值统计结果
                f.write("## 一、缺失值统计结果\n\n")
                f.write("| 字段 | 缺失数量 | 缺失率 | 处理方式 |\n")
                f.write("|------|----------|--------|----------|\n")
                
                for header, info in self.missing_data.items():
                    if info['missing_rate'] > 20:
                        treatment = "剔除该字段"
                    else:
                        treatment = "保留并标记为空"
                    f.write(f"| {header} | {info['missing_count']} | {info['missing_rate']:.2f}% | {treatment} |\n")
                
                # 异常值处理明细
                f.write("\n## 二、异常值处理明细\n\n")
                f.write("| 字段 | 异常值数量 | 处理方式 |\n")
                f.write("|------|------------|----------|\n")
                
                for field, info in self.outlier_data.items():
                    if field in ['price', 'peak_players']:
                        f.write(f"| {field} | {info['outlier_count']} | 极端异常值剔除，逻辑异常值剔除 |\n")
                
                # 数据转换规则
                f.write("\n## 三、数据转换规则\n\n")
                
                # 评分转换
                f.write("### 3.1 评分文本转换为量化数值\n")
                f.write("| 原始文本评分 | 量化分数 |\n")
                f.write("|--------------|----------|\n")
                if 'review_to_score' in self.conversion_rules:
                    for review, score in self.conversion_rules['review_to_score'].items():
                        f.write(f"| {review} | {score} |\n")
                
                # 游戏类型转换
                f.write("\n### 3.2 游戏类型转换为主类型\n")
                f.write("- 提取主类型：按逗号分隔取第一个类型\n")
                f.write("- 合并小众类型：占比＜3%的类型合并为'Other'\n")
                
                # 日期标准化
                f.write("\n### 3.3 发布日期标准化\n")
                f.write("- 格式标准化：转换为'YYYY-MM-DD'格式\n")
                f.write("- 无效日期处理：用中位数日期填充\n")
                if 'date_standardization' in self.conversion_rules:
                    median_date = self.conversion_rules['date_standardization']['median_date']
                    f.write(f"- 中位数日期：{median_date}\n")
                
                # 价格分段
                f.write("\n### 3.4 价格分段\n")
                f.write("| 价格范围（人民币） | 价格分段标签 |\n")
                f.write("|------------------|--------------|\n")
                f.write("| price = 0 | 免费（￥0） |\n")
                f.write("| 0 ＜ price ≤ 50 | 低价（￥0.01-50） |\n")
                f.write("| 50 ＜ price ≤ 199 | 中价（￥50.01-199） |\n")
                f.write("| price ＞ 199 | 高价（￥＞199） |\n")
                
                # 最终清洁数据的基础信息
                f.write("\n## 四、最终清洁数据的基础信息\n\n")
                f.write(f"- 总记录数：{len(self.data)}\n")
                f.write(f"- 总字段数：{len(self.headers)}\n")
                f.write("- 各字段数据类型：\n")
                if 'data_types' in self.final_data_info:
                    for field, dtype in self.final_data_info['data_types'].items():
                        f.write(f"  - {field}: {dtype}\n")
            
            print(f"Successfully generated report: {self.report_file}")
            return True
        except Exception as e:
            print(f"Error generating report: {e}")
            return False
    
    def run(self):
        """运行完整的预处理流程"""
        print("Starting data preprocessing...")
        
        # 1. 读取文件
        if not self.read_file():
            return False
        
        # 2. 分析数据类型
        self.analyze_data_types()
        
        # 3. 统计缺失值
        self.calculate_missing_rates()
        
        # 4. 处理缺失值
        self.handle_missing_values()
        
        # 5. 识别异常值
        self.identify_outliers()
        
        # 6. 处理异常值
        self.handle_outliers()
        
        # 7. 处理分类变量异常值
        self.handle_categorical_outliers()
        
        # 8. 数据转换
        self.convert_review_to_score()
        self.convert_genre_to_main()
        self.standardize_date()
        self.create_price_segment()
        
        # 9. 输出清洁数据
        if not self.write_output_file():
            return False
        
        # 10. 生成报告
        if not self.generate_report():
            return False
        
        print("Data preprocessing completed successfully!")
        return True

if __name__ == '__main__':
    input_file = 'data/games_all.csv'
    output_file = 'data/games_cleaned.csv'
    report_file = 'data/数据预处理说明.txt'
    
    preprocessor = GameDataPreprocessor(input_file, output_file, report_file)
    preprocessor.run()
