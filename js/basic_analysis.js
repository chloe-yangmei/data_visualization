function initBasicAnalysis() {
  initStarryBackground();

  const observerOptions = {
    root: null,
    rootMargin: '0px',
    threshold: 0.1
  };

  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      const bottles = entry.target.querySelectorAll('.bottle');
      if (entry.isIntersecting) {
        bottles.forEach((bottle, index) => {
          setTimeout(() => {
            bottle.classList.add('visible');
          }, index * 100);
        });
      } else {
        bottles.forEach((bottle) => {
          bottle.classList.remove('visible');
        });
      }
    });
  }, observerOptions);

  const narrativeObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
      }
    });
  }, observerOptions);

  const containers = document.querySelectorAll('.bottles-container');
  containers.forEach(container => {
    observer.observe(container);
  });

  const narrativeContent = document.getElementById('narrativeContent');
  if (narrativeContent) {
    narrativeObserver.observe(narrativeContent);
  }

  function setMarkerPosition(sectionIndex, positionPercent) {
    const axisLine = document.querySelectorAll('.price-axis')[sectionIndex].querySelector('.axis-line');
    const axisRect = axisLine.getBoundingClientRect();
    const axisWidth = axisRect.width;

    const averageMarker = document.querySelectorAll('.price-axis')[sectionIndex].querySelector('.axis-marker');

    averageMarker.style.left = `calc(70px + ${positionPercent}% * ${(axisWidth - 140) / axisWidth})`;
  }

  setTimeout(() => {
    setMarkerPosition(0, 42);
    setMarkerPosition(1, 71);
    setMarkerPosition(2, 57.5);
  }, 100);

  window.addEventListener('resize', () => {
    setMarkerPosition(0, 18);
    setMarkerPosition(1, 68);
    setMarkerPosition(2, 55);
  });
}

document.addEventListener('DOMContentLoaded', initBasicAnalysis);
