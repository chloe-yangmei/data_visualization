function initStarryBackground() {
  const container = document.getElementById('starryBackground');

  // 创建星星
  for (let i = 0; i < 200; i++) {
    const star = document.createElement('div');
    star.className = 'star';
    star.style.left = Math.random() * 100 + '%';
    star.style.top = Math.random() * 100 + '%';
    star.style.width = (Math.random() * 3 + 1) + 'px';
    star.style.height = star.style.width;
    star.style.animationDelay = Math.random() * 3 + 's';
    star.style.animationDuration = (Math.random() * 3 + 2) + 's';
    container.appendChild(star);
  }

  // 创建星云
  for (let i = 0; i < 3; i++) {
    const nebula = document.createElement('div');
    nebula.className = 'nebula';
    nebula.style.left = Math.random() * 100 + '%';
    nebula.style.top = Math.random() * 100 + '%';
    nebula.style.width = (Math.random() * 400 + 200) + 'px';
    nebula.style.height = nebula.style.width;
    nebula.style.backgroundColor = i % 2 === 0 ? '#4F46E5' : '#7C3AED';
    nebula.style.animationDelay = Math.random() * 5 + 's';
    container.appendChild(nebula);
  }
}
