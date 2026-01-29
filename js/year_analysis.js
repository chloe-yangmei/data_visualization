console.log('year_analysis.js loaded');

const ROOT_PATH = window.location.href.substring(0, window.location.href.lastIndexOf('/'));
const updateFrequency = 1000;

const genreColors = {
  'action': '#FF6B6B',
  'adventure': '#4ECDC4',
  'role-playing-game': '#45B7D1',
  'strategy': '#96CEB4',
  'simulation': '#FFEAA7',
  'sports': '#DDA0DD',
  'racing': '#98D8C8',
  'casual': '#FFA07A',
  'indie': '#7FD1AE',
  'Other': '#F7A278'
};

function loadCSV(path, callback) {
  console.log('Attempting to load CSV from:', path);
  fetch(path)
    .then(response => {
      console.log('Response status:', response.status);
      return response.text();
    })
    .then(csvData => {
      console.log('CSV data length:', csvData.length);
      Papa.parse(csvData, {
        header: true,
        complete: function (results) {
          console.log('Parsed data rows:', results.data.length);
          console.log('Sample data:', results.data.slice(0, 5));
          callback(results.data);
        },
        error: function (error) {
          console.error('CSV parsing error:', error);
        }
      });
    })
    .catch(error => {
      console.error('Failed to load CSV:', error);
    });
}

function createDynamicChart(chartId, title, dimension, unit, data) {
  const chartElement = document.getElementById(chartId);
  if (!chartElement) {
    console.error('Chart element not found:', chartId);
    return;
  }

  const chart = echarts.init(chartElement);
  const years = [...new Set(data.map(d => d.year))].sort();
  const startYear = years[0];
  const startIndex = 0;
  const allGenres = [...new Set(data.map(d => d.main_genre))];

  const option = {
    backgroundColor: 'transparent',
    title: {
      text: title,
      left: 'center',
      textStyle: {
        color: '#E0E8FF',
        fontSize: 12
      }
    },
    grid: {
      top: 30,
      bottom: 20,
      left: 85,
      right: 50
    },
    xAxis: {
      type: 'value',
      max: 'dataMax',
      axisLabel: {
        color: '#A0A8FF',
        fontSize: 8,
        formatter: function (n) {
          if (dimension === 'avg_price') {
            return Math.round(n) + '¥';
          } else if (dimension === 'avg_peak_players') {
            return Math.round(n) + '';
          } else {
            return n.toFixed(1);
          }
        }
      }
    },
    yAxis: {
      type: 'category',
      inverse: true,
      max: 6,
      data: allGenres,
      axisLabel: {
        show: true,
        fontSize: 9,
        color: '#A0A8FF',
        formatter: function (value) {
          return value;
        }
      },
      animationDuration: 300,
      animationDurationUpdate: 300
    },
    series: [
      {
        realtimeSort: true,
        type: 'bar',
        data: data.filter(function (d) {
          return d.year === startYear;
        }).map(function (d) {
          return {
            value: parseFloat(String(d[dimension]).trim()),
            itemStyle: {
              color: genreColors[d.main_genre] || '#5470c6'
            },
            name: d.main_genre
          };
        }).sort(function (a, b) {
          return b.value - a.value;
        }),
        label: {
          show: true,
          precision: dimension === 'avg_review_score' ? 1 : 0,
          position: 'right',
          valueAnimation: true,
          fontFamily: 'monospace',
          fontSize: 8,
          formatter: function (params) {
            if (dimension === 'avg_price') {
              return Math.round(params.value) + '¥';
            } else if (dimension === 'avg_peak_players') {
              return Math.round(params.value);
            } else {
              return params.value.toFixed(1);
            }
          }
        }
      }
    ],
    animationDuration: 0,
    animationDurationUpdate: updateFrequency,
    animationEasing: 'linear',
    animationEasingUpdate: 'linear',
    graphic: {
      elements: [
        {
          type: 'text',
          right: 60,
          bottom: 8,
          style: {
            text: startYear,
            font: 'bolder 24px monospace',
            fill: 'rgba(100, 100, 100, 0.25)'
          },
          z: 100
        }
      ]
    }
  };

  chart.setOption(option);

  function updateYear(year) {
    const sortedData = data.filter(function (d) {
      return d.year === year;
    }).map(function (d) {
      return {
        value: parseFloat(String(d[dimension]).trim()),
        itemStyle: {
          color: genreColors[d.main_genre] || '#5470c6'
        },
        name: d.main_genre
      };
    }).sort(function (a, b) {
      return b.value - a.value;
    });

    option.series[0].data = sortedData;
    option.yAxis.data = sortedData.map(d => d.name);
    option.graphic.elements[0].style.text = year;
    chart.setOption(option);
  }

  for (let i = startIndex; i < years.length - 1; ++i) {
    (function (i) {
      setTimeout(function () {
        updateYear(years[i + 1]);
      }, (i - startIndex) * updateFrequency);
    })(i);
  }
}

function createStackedChart(chartId, title, dimension, unit, data) {
  const chartElement = document.getElementById(chartId);
  if (!chartElement) {
    console.error('Chart element not found:', chartId);
    return;
  }

  const chart = echarts.init(chartElement);
  const years = [...new Set(data.map(d => d.year))].sort((a, b) => a - b);
  const genres = [...new Set(data.map(d => d.main_genre))];

  const series = genres.map(genre => {
    const genreData = years.map(year => {
      const yearData = data.find(d => d.year === year && d.main_genre === genre);
      const value = yearData ? parseFloat(String(yearData[dimension]).trim()) : 0;
      if (isNaN(value)) {
        console.error('Invalid value for', genre, year, ':', yearData);
      }
      return value;
    });

    const color = genreColors[genre];
    if (!color) {
      console.error('No color defined for genre:', genre);
    }

    return {
      name: genre,
      type: 'bar',
      stack: 'total',
      label: {
        show: false
      },
      emphasis: {
        focus: 'series'
      },
      itemStyle: {
        color: color || '#5470c6'
      },
      data: genreData
    };
  });

  const yearlyAverages = years.map(year => {
    const yearData = data.filter(d => d.year === year);
    const sum = yearData.reduce((acc, curr) => acc + parseFloat(String(curr[dimension]).trim()), 0);
    return sum / yearData.length;
  });

  const maxAverage = Math.max(...yearlyAverages);
  const maxRightAxis = maxAverage * 1.5;

  series.push({
    name: '平均值',
    type: 'line',
    yAxisIndex: 1,
    data: yearlyAverages,
    smooth: true,
    symbol: 'circle',
    symbolSize: 6,
    lineStyle: {
      color: '#FFD700',
      width: 2
    },
    itemStyle: {
      color: '#FFD700'
    }
  });

  const option = {
    backgroundColor: 'transparent',
    title: {
      text: title,
      left: 'center',
      textStyle: {
        fontSize: 12,
        fontWeight: 'bold',
        color: '#E0E8FF'
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      }
    },
    legend: {
      data: [...genres, '平均值'],
      bottom: 2,
      textStyle: {
        color: '#A0A8FF',
        fontSize: 8
      },
      type: 'scroll'
    },
    grid: {
      left: '3%',
      right: '15%',
      bottom: '15%',
      top: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: years,
      axisLabel: {
        rotate: 45,
        interval: 2,
        color: '#A0A8FF',
        fontSize: 8
      }
    },
    yAxis: [
      {
        type: 'value',
        name: unit,
        nameTextStyle: {
          color: '#A0A8FF',
          fontSize: 8
        },
        axisLabel: {
          formatter: function (n) {
            if (dimension === 'avg_price') {
              return Math.round(n) + '¥';
            } else if (dimension === 'avg_peak_players') {
              return Math.round(n);
            } else {
              return n.toFixed(1);
            }
          },
          color: '#A0A8FF',
          fontSize: 8
        }
      },
      {
        type: 'value',
        name: '平均值',
        nameTextStyle: {
          color: '#FFD700',
          fontSize: 8
        },
        max: maxRightAxis,
        axisLabel: {
          formatter: function (n) {
            if (dimension === 'avg_price') {
              return Math.round(n) + '¥';
            } else if (dimension === 'avg_peak_players') {
              return Math.round(n);
            } else {
              return n.toFixed(1);
            }
          },
          color: '#FFD700',
          fontSize: 8
        },
        splitLine: {
          show: false
        }
      }
    ],
    series: series
  };

  chart.setOption(option);

  window.addEventListener('resize', function () {
    chart.resize();
  });
}

function createPolarChart(chartId, title, dimension, unit, data) {
  const chartElement = document.getElementById(chartId);
  if (!chartElement) {
    console.error('Chart element not found:', chartId);
    return;
  }

  const chart = echarts.init(chartElement);
  const years = [...new Set(data.map(d => d.year))].sort((a, b) => a - b);
  const genres = [...new Set(data.map(d => d.main_genre))];

  const series = genres.map(genre => {
    const genreData = years.map(year => {
      const yearData = data.find(d => d.year === year && d.main_genre === genre);
      const value = yearData ? parseFloat(String(yearData[dimension]).trim()) : 0;
      if (isNaN(value)) {
        console.error('Invalid value for', genre, year, ':', yearData);
      }
      return value;
    });

    const color = genreColors[genre];
    if (!color) {
      console.error('No color defined for genre:', genre);
    }

    return {
      type: 'bar',
      data: genreData,
      coordinateSystem: 'polar',
      name: genre,
      stack: 'a',
      emphasis: {
        focus: 'series'
      },
      itemStyle: {
        color: color || '#5470c6'
      }
    };
  });

  const verticalTitle = title.split('').join('\n');

  const option = {
    backgroundColor: 'transparent',
    title: {
      text: verticalTitle,
      left: 'right',
      top: 'middle',
      textStyle: {
        fontSize: 12,
        fontWeight: 'bold',
        color: '#E0E8FF',
        lineHeight: 14
      }
    },
    angleAxis: {
      type: 'category',
      data: years,
      startAngle: 90,
      clockwise: false,
      axisLabel: {
        rotate: 0,
        fontSize: 7,
        color: '#A0A8FF'
      }
    },
    radiusAxis: {
      name: unit,
      nameTextStyle: {
        color: '#A0A8FF',
        fontSize: 8
      },
      axisLabel: {
        formatter: function (n) {
          if (dimension === 'avg_price') {
            return Math.round(n) + '¥';
          } else if (dimension === 'avg_peak_players') {
            return Math.round(n);
          } else {
            return n.toFixed(1);
          }
        },
        color: '#A0A8FF',
        fontSize: 7
      }
    },
    polar: {},
    series: series,
    legend: {
      show: true,
      data: genres,
      bottom: 2,
      type: 'scroll',
      textStyle: {
        color: '#A0A8FF',
        fontSize: 8
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: function (params) {
        let value;
        if (dimension === 'avg_price') {
          value = Math.round(params.value) + '¥';
        } else if (dimension === 'avg_peak_players') {
          value = Math.round(params.value);
        } else {
          value = params.value.toFixed(1);
        }
        return params.name + ' - ' + params.seriesName + ': ' + value;
      }
    }
  };

  chart.setOption(option);

  window.addEventListener('resize', function () {
    chart.resize();
  });
}

document.addEventListener('DOMContentLoaded', function () {
  const csvPath = ROOT_PATH + '/../data/year_statistics.csv';
  console.log('Loading CSV from:', csvPath);

  loadCSV(csvPath, function (data) {
    console.log('Data loaded, length:', data.length);
    console.log('Raw data:', data);

    const validData = data.filter(row => {
      return row.year && row.main_genre && row.year !== '' && row.main_genre !== '';
    });

    console.log('Valid data length:', validData.length);
    console.log('Filtered out:', data.length - validData.length, 'invalid rows');

    createDynamicChart('dynamicChart1', '游戏类型平均价格变化', 'avg_price', '平均价格 (¥)', validData);
    createDynamicChart('dynamicChart2', '游戏类型高峰人气均值变化', 'avg_peak_players', '高峰人气均值', validData);
    createDynamicChart('dynamicChart3', '游戏类型平均量化评分变化', 'avg_review_score', '平均量化评分', validData);

    createStackedChart('stackedChart1', '游戏类型平均价格堆叠分析', 'avg_price', '平均价格 (¥)', validData);
    createStackedChart('stackedChart2', '游戏类型高峰人气均值堆叠分析', 'avg_peak_players', '高峰人气均值', validData);
    createStackedChart('stackedChart3', '游戏类型平均量化评分堆叠分析', 'avg_review_score', '平均量化评分', validData);

    createPolarChart('polarChart1', '游戏类型平均价格极坐标分析', 'avg_price', '平均价格 (¥)', validData);
    createPolarChart('polarChart2', '游戏类型高峰人气均值极坐标分析', 'avg_peak_players', '高峰人气均值', validData);
    createPolarChart('polarChart3', '游戏类型平均量化评分极坐标分析', 'avg_review_score', '平均量化评分', validData);
  });

  const pickMeBtn = document.getElementById('pickMeButton');
  if (pickMeBtn) {
    pickMeBtn.addEventListener('click', function () {
      console.log('Pick Me button clicked');
    });
  }
});