let topChart = null;
let bottomCharts = {};

function initDetailAnalysis() {
  Papa.parse('../data/games_cleaned_nomissing.csv', {
    header: true,
    download: true,
    complete: function (results) {
      initTopChart(results.data);
      initBottomCharts(results.data);
    }
  });
}

function initTopChart(rawData) {
  const data = rawData.filter(row => row.price && row.review && row.peak_players && row.title && row.main_genre);

  const reviewCategories = [
    'Very Negative',
    'Negative',
    'Mostly Negative',
    'Mixed',
    'Mostly Positive',
    'Positive',
    'Very Positive',
    'Overwhelmingly Positive'
  ];

  const categoryColors = [
    '#4CAF50',
    '#8BC34A',
    '#CDDC39',
    '#FFEB3B',
    '#FFC107',
    '#FF9800',
    '#FF5722',
    '#F44336'
  ];

  const scatterData = data.map((row, index) => {
    const categoryIndex = reviewCategories.indexOf(row.review);
    const jitterX = (Math.random() - 0.5) * 0.8;

    const originalPrice = parseFloat(row.price);
    const displayPrice = originalPrice === 0 ? 0.99 : originalPrice;

    return {
      name: row.title,
      value: [jitterX + categoryIndex, displayPrice, parseFloat(row.peak_players)],
      reviewLevel: row.review,
      originalPrice: originalPrice,
      mainGenre: row.main_genre
    };
  });

  const grid = {
    left: 50,
    right: 20,
    top: 10,
    bottom: 50
  };

  const option = {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'item',
      padding: 10,
      backgroundColor: 'rgba(10, 15, 37, 0.95)',
      borderColor: '#4F46E5',
      borderWidth: 1,
      formatter: function (params) {
        highlightBottomChart(params.data.mainGenre, params.data.name);
        const displayPrice = params.data.originalPrice === 0.99 ? 0 : params.data.originalPrice;
        return `<strong>${params.data.name}</strong><br/>
                评分等级: ${params.data.reviewLevel}<br/>
                价格: ¥${displayPrice.toFixed(2)}<br/>
                高峰人气: ${Math.round(params.data.value[2])}<br/>
                类型: ${params.data.mainGenre}`;
      }
    },
    grid,
    xAxis: {
      type: 'value',
      name: '评分等级',
      nameLocation: 'middle',
      nameGap: 40,
      nameTextStyle: { fontSize: 11, fontWeight: 'bold', color: '#E0E8FF' },
      min: 0,
      max: 7.5,
      interval: 1,
      axisLabel: {
        fontSize: 10,
        rotate: 0,
        margin: 15,
        formatter: function (value) {
          const index = Math.round(value);
          return reviewCategories[index] || '';
        },
        color: '#A0A8FF',
        align: 'left',
        padding: [0, 0, 0, 50]
      },
      axisLine: { lineStyle: { color: '#555' } },
      splitLine: {
        show: true,
        lineStyle: { color: '#333', width: 1 },
        data: [-0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5]
      },
      axisTick: {
        interval: 1,
        alignWithLabel: false
      }
    },
    yAxis: {
      type: 'log',
      name: '价格 (¥)',
      nameLocation: 'middle',
      nameGap: 35,
      nameTextStyle: { fontSize: 11, fontWeight: 'bold', color: '#E0E8FF' },
      axisLabel: {
        formatter: function (value) {
          return value === 0.99 ? '¥0' : `¥${value}`;
        },
        color: '#A0A8FF'
      },
      axisLine: { lineStyle: { color: '#555' } },
      splitLine: { lineStyle: { color: '#333' } },
      scale: true,
      logBase: 10,
      min: 0.99
    },
    series: [
      {
        name: '游戏',
        type: 'scatter',
        data: scatterData,
        symbolSize: function (data) {
          const maxPlayers = Math.max(...scatterData.map(d => d.value[2]));
          const minPlayers = Math.min(...scatterData.map(d => d.value[2]));
          const range = maxPlayers - minPlayers || 1;
          const normalized = (data[2] - minPlayers) / range;
          return 6 + Math.sqrt(normalized) * 32;
        },
        itemStyle: {
          color: function (params) {
            const categoryIndex = Math.round(params.data.value[0]);
            return categoryColors[categoryIndex];
          },
          opacity: 0.7
        },
        emphasis: {
          itemStyle: { opacity: 1 }
        }
      }
    ]
  };

  topChart = echarts.init(document.getElementById('topChart'));
  topChart.setOption(option);

  topChart.on('globalout', function () {
    clearHighlights();
  });

  window.addEventListener('resize', function () {
    topChart.resize();
  });
}

function initBottomCharts(rawData) {
  const genreConfig = {
    'action': { color: '#FF6B6B', chartId: 'chart-action' },
    'adventure': { color: '#4ECDC4', chartId: 'chart-adventure' },
    'role-playing-game': { color: '#45B7D1', chartId: 'chart-role-playing-game' },
    'simulation': { color: '#96CEB4', chartId: 'chart-simulation' },
    'indie': { color: '#FFEAA7', chartId: 'chart-indie' },
    'casual': { color: '#DDA0DD', chartId: 'chart-casual' },
    'Other': { color: '#F7A278', chartId: 'chart-other' }
  };

  const data = rawData.filter(row => row.main_genre && row.peak_players && row.price && row.review_score);

  const genreNames = Object.keys(genreConfig);

  genreNames.forEach(genre => {
    const genreData = data
      .filter(row => row.main_genre === genre)
      .map(row => {
        let price = parseFloat(row.price);
        const peakPlayers = parseFloat(row.peak_players);
        const reviewScore = parseFloat(row.review_score);

        if (price === 0) {
          price = 0.9;
        }

        return {
          name: row.title,
          value: [price, peakPlayers, reviewScore],
          originalPrice: price,
          originalPeak: peakPlayers,
          reviewScore: reviewScore
        };
      });

    if (genreData.length === 0) return;

    const { color, chartId } = genreConfig[genre];
    const chart = echarts.init(document.getElementById(chartId));

    const prices = genreData.map(d => d.value[0]);
    const peaks = genreData.map(d => d.value[1]);

    const avgPrice = prices.reduce((a, b) => a + b, 0) / prices.length;
    const avgPeak = peaks.reduce((a, b) => a + b, 0) / peaks.length;

    const logPrices = prices.map(p => Math.log10(p));
    const logPeaks = peaks.map(p => Math.log10(p));

    const n = logPrices.length;
    const sumX = logPrices.reduce((a, b) => a + b, 0);
    const sumY = logPeaks.reduce((a, b) => a + b, 0);
    const sumXY = logPrices.reduce((sum, x, i) => sum + x * logPeaks[i], 0);
    const sumX2 = logPrices.reduce((sum, x) => sum + x * x, 0);

    const slope = (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX);
    const intercept = (sumY - slope * sumX) / n;

    const minLogPrice = Math.min(...logPrices);
    const maxLogPrice = Math.max(...logPrices);
    const regressionLine = [
      [Math.pow(10, minLogPrice), Math.pow(10, slope * minLogPrice + intercept)],
      [Math.pow(10, maxLogPrice), Math.pow(10, slope * maxLogPrice + intercept)]
    ];

    const option = {
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        formatter: function (params) {
          const data = params.data;
          const displayPrice = data.originalPrice === 0.9 ? 0 : data.originalPrice;
          return `<strong style="color: #E0E8FF;">${data.name}</strong><br/>
                  <span style="color: #A0A8FF;">价格:</span> ¥${displayPrice.toFixed(2)}<br/>
                  <span style="color: #A0A8FF;">人气:</span> ${Math.round(data.originalPeak)}<br/>
                  <span style="color: #A0A8FF;">评分:</span> ${data.reviewScore}`;
        }
      },
      grid: {
        left: '15%',
        right: '5%',
        top: '5%',
        bottom: '12%'
      },
      xAxis: {
        type: 'log',
        name: '',
        nameLocation: 'middle',
        nameGap: 15,
        min: 0.9,
        max: 1000,
        nameTextStyle: {
          fontSize: 10,
          fontWeight: 'bold',
          color: '#E0E8FF'
        },
        axisLabel: {
          formatter: function (value) {
            if (value === 0.9) {
              return '¥0';
            }
            return '¥' + value;
          },
          color: '#A0A8FF',
          fontSize: 9
        },
        axisLine: {
          lineStyle: {
            color: '#555'
          }
        },
        splitLine: {
          lineStyle: {
            color: '#333'
          }
        }
      },
      yAxis: {
        type: 'log',
        name: '人气',
        nameLocation: 'middle',
        nameGap: 25,
        nameTextStyle: {
          fontSize: 10,
          fontWeight: 'bold',
          color: '#E0E8FF'
        },
        axisLabel: {
          formatter: function (value) {
            if (value >= 1000000) {
              return (value / 1000000).toFixed(1) + 'M';
            } else if (value >= 1000) {
              return (value / 1000).toFixed(0) + 'K';
            }
            return value;
          },
          color: '#A0A8FF',
          fontSize: 9
        },
        axisLine: {
          lineStyle: {
            color: '#555'
          }
        },
        splitLine: {
          lineStyle: {
            color: '#333'
          }
        }
      },
      series: [
        {
          type: 'scatter',
          data: genreData,
          symbolSize: function (data) {
            const reviewScore = data[2];
            return 5 + (reviewScore / 5) * 10;
          },
          itemStyle: {
            color: color,
            opacity: 0.7
          },
          emphasis: {
            itemStyle: {
              opacity: 1,
              color: '#FFD700'
            }
          },
          markLine: {
            symbol: 'none',
            label: {
              show: true,
              position: 'end',
              formatter: '回归线',
              color: '#E0E8FF',
              fontSize: 8
            },
            lineStyle: {
              color: '#FFD700',
              width: 2,
              type: 'solid'
            },
            data: [
              [
                {
                  coord: regressionLine[0],
                  lineStyle: { color: '#FFD700', width: 2 }
                },
                {
                  coord: regressionLine[1],
                  lineStyle: { color: '#FFD700', width: 2 }
                }
              ]
            ]
          }
        },
        {
          type: 'line',
          name: '平均价格',
          data: [[avgPrice, 1], [avgPrice, 10000000]],
          lineStyle: {
            color: '#FFFFFF',
            width: 1.5,
            type: 'dashed'
          },
          symbol: 'none',
          markLine: {
            symbol: 'none',
            label: {
              show: true,
              position: 'end',
              formatter: '平均价格: ¥' + avgPrice.toFixed(2),
              color: '#FFFFFF',
              fontSize: 8
            },
            lineStyle: {
              color: '#FFFFFF',
              width: 1.5,
              type: 'dashed'
            },
            data: [
              [
                { yAxis: avgPrice },
                { yAxis: avgPrice }
              ]
            ]
          }
        },
        {
          type: 'line',
          name: '平均人气',
          data: [[0.9, avgPeak], [1000, avgPeak]],
          lineStyle: {
            color: '#FFFFFF',
            width: 1.5,
            type: 'dashed'
          },
          symbol: 'none',
          markLine: {
            symbol: 'none',
            label: {
              show: true,
              position: 'end',
              formatter: '平均人气: ' + Math.round(avgPeak),
              color: '#FFFFFF',
              fontSize: 8
            },
            lineStyle: {
              color: '#FFFFFF',
              width: 1.5,
              type: 'dashed'
            },
            data: [
              [
                { yAxis: avgPeak },
                { yAxis: avgPeak }
              ]
            ]
          }
        }
      ]
    };

    chart.setOption(option);
    bottomCharts[chartId] = chart;

    window.addEventListener('resize', function () {
      chart.resize();
    });
  });
}

function highlightBottomChart(genre, gameName) {
  Object.keys(bottomCharts).forEach(chartId => {
    const chart = bottomCharts[chartId];
    if (!chart) return;

    const container = document.getElementById(chartId);
    if (chartId.includes(genre.toLowerCase())) {
      container.classList.add('highlighted');

      if (gameName) {
        chart.dispatchAction({
          type: 'highlight',
          seriesIndex: 0,
          name: gameName
        });
      }
    } else {
      container.classList.remove('highlighted');
      chart.dispatchAction({
        type: 'downplay',
        seriesIndex: 0
      });
    }
  });
}

function clearHighlights() {
  Object.keys(bottomCharts).forEach(chartId => {
    const chart = bottomCharts[chartId];
    if (!chart) return;

    const container = document.getElementById(chartId);
    container.classList.remove('highlighted');

    chart.dispatchAction({
      type: 'downplay',
      seriesIndex: 0
    });
  });
}

document.addEventListener('DOMContentLoaded', function () {
  initStarryBackground();
  initDetailAnalysis();
});
