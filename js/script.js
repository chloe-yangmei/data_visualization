function initStarryBackground() {
  const container = document.getElementById('starryBackground');

  if (!container) return;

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

  for (let i = 0; i < 3; i++) {
    const nebula = document.createElement('div');
    nebula.className = 'nebula';
    nebula.style.left = Math.random() * 100 + '%';
    nebula.style.top = Math.random() * 100 + '%';
    nebula.style.width = (Math.random() * 400 + 200) + 'px';
    nebula.style.height = nebula.style.width;
    nebula.style.backgroundColor = i % 2 === 0 ? '#4F46E5' : '#7C3AED';
    nebula.style.animationDelay = Math.random() * 5 + 's';
    nebula.style.animationDuration = (Math.random() * 20 + 30) + 's';
    container.appendChild(nebula);
  }
}

function titlePopEffect() {
  const titleChars = document.querySelectorAll('.title-char');
  const title = document.getElementById('title');

  if (!titleChars.length || !title) return;

  titleChars.forEach((char, index) => {
    setTimeout(() => {
      char.style.animation = 'pop 0.6s ease forwards';
      createParticleEffect(char);

      if (index === titleChars.length - 1) {
        setTimeout(() => {
          title.style.animation = 'sway 3s infinite ease-in-out';
        }, 600);
      }
    }, index * 400);
  });
}

function createParticleEffect(element) {
  const rect = element.getBoundingClientRect();
  const centerX = rect.left + rect.width / 2;
  const centerY = rect.top + rect.height / 2;

  for (let i = 0; i < 10; i++) {
    const particle = document.createElement('div');
    particle.className = 'particle';
    particle.style.left = centerX + 'px';
    particle.style.top = centerY + 'px';

    const angle = Math.random() * Math.PI * 2;
    const distance = Math.random() * 100 + 50;
    const tx = Math.cos(angle) * distance;
    const ty = Math.sin(angle) * distance;

    particle.style.setProperty('--tx', tx + 'px');
    particle.style.setProperty('--ty', ty + 'px');

    document.body.appendChild(particle);

    setTimeout(() => {
      particle.remove();
    }, 1000);
  }
}

function setupButton() {
  const button = document.getElementById('pickMeButton');
  const mainContainer = document.getElementById('mainContainer');
  const narrativeContent = document.getElementById('narrativeContent');

  if (!button || !mainContainer || !narrativeContent) return;

  button.addEventListener('click', () => {
    mainContainer.style.opacity = '0';
    mainContainer.style.transform = 'translateY(-50px) scale(0.9)';

    setTimeout(() => {
      narrativeContent.classList.add('visible');
    }, 400);
  });
}

function initPage() {
  initStarryBackground();

  if (document.getElementById('title')) {
    setTimeout(titlePopEffect, 500);
  }

  if (document.getElementById('pickMeButton')) {
    setupButton();
  }
}

document.addEventListener('DOMContentLoaded', initPage);
