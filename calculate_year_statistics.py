import pandas as pd
import numpy as np

df = pd.read_csv('data/games_cleaned.csv')

genres = ['action', 'adventure', 'casual', 'indie', 'role-playing-game', 'simulation', 'Other']
years = list(range(1993, 2026))

results = []

for year in years:
    for genre in genres:
        genre_data = df[(df['release_year'] == year) & (df['main_genre'] == genre)]
        
        if len(genre_data) > 0:
            avg_price = genre_data['price'].mean()
            avg_peak_players = genre_data['peak_players'].mean()
            avg_review_score = genre_data['review_score'].mean()
        else:
            avg_price = 0
            avg_peak_players = 0
            avg_review_score = 0
        
        results.append({
            'year': year,
            'main_genre': genre,
            'avg_price': avg_price,
            'avg_peak_players': avg_peak_players,
            'avg_review_score': avg_review_score
        })

result_df = pd.DataFrame(results)
result_df.to_csv('data/year_statistics.csv', index=False)
print('统计完成，结果已保存到 data/year_statistics.csv')
