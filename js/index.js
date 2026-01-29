function titlePopEffect() {
  const titleChars = document.querySelectorAll('.title-char');
  const title = document.getElementById('title');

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

  button.addEventListener('click', () => {
    mainContainer.style.opacity = '0';
    mainContainer.style.transform = 'translateY(-50px) scale(0.9)';

    setTimeout(() => {
      narrativeContent.classList.add('visible');
    }, 400);
  });
}

function initIndex() {
  initStarryBackground();
  setTimeout(titlePopEffect, 500);
  setupButton();
}

window.addEventListener('DOMContentLoaded', initIndex);
