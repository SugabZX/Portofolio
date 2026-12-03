(function(){
  'use strict';

  // Mobile nav toggle
  const navToggle = document.getElementById('nav-toggle');
  const navList = document.getElementById('nav-list');
  if (navToggle && navList) {
    navToggle.addEventListener('click', () => {
      const isOpen = navList.classList.toggle('show');
      const icon = navToggle.querySelectorAll('span');
      if (icon.length === 3) {
        icon.forEach((s, i) => {
          s.style.width = (i === 1 ? (isOpen ? '0px' : '100%') : (isOpen ? '100%' : '0px'));
        });
      }
    });
    navList.addEventListener('click', (e) => {
      if (e.target.tagName === 'A' && window.innerWidth < 768) {
        navList.classList.remove('show');
        navToggle.querySelectorAll('span').forEach(s => s.style.width = '100%');
      }
    });
    navList.addEventListener('click', () => {
      navList.classList.remove('show');
      navToggle.querySelectorAll('span').forEach(s => s.style.width = '100%');
    });
  }

  // Accordion (Experiences)
  document.querySelectorAll('.exp-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const item = btn.closest('.exp-card');
      const isOpen = item.classList.contains('open');
      document.querySelectorAll('.exp-card.open').forEach(el => {
        el.classList.remove('open');
        el.querySelectorAll('.exp-toggle').forEach(b => b.setAttribute('aria-expanded', 'false'));
      });
      if (!isOpen) {
        item.classList.add('open');
        btn.setAttribute('aria-expanded', 'true');
      }
    });
  });

  // Skill bars animation on scroll
  const skillObserver = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const fill = entry.target.querySelector('.skill-fill');
        if (fill) {
          const width = fill.style.width;
          fill.style.width = '0%';
          fill.style.transition = 'width 1.2s ease';
          setTimeout(() => { fill.style.width = width; }, 50);
        }
      }
    });
  }, { threshold: 0.3 });
  document.querySelectorAll('.skill-card').forEach(s => skillObserver.observe(s));

  // Sticky header on scroll
  const header = document.getElementById('header');
  if (header) {
    window.addEventListener('scroll', () => {
      if (window.scrollY > 60) {
        header.style.boxShadow = '0 4px 20px rgba(53,116,113,.3)';
      } else {
        header.style.boxShadow = '0 3px 0 #1d272e';
      }
    }, { passive: true });
  }

  // Smooth scroll for anchor links
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', (e) => {
      const id = a.getAttribute('href');
      if (id === '#') return;
      const target = document.querySelector(id);
      if (target) {
        e.preventDefault();
        const top = target.getBoundingClientRect().top + window.scrollY - 80;
        window.scrollTo({ top, behavior: 'smooth' });
      }
    });
  });

  // Contact form submit
  const form = document.querySelector('.contact-form');
  if (form) {
    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const btn = form.querySelector('button[type="submit"]');
      const original = btn.innerHTML;
      btn.innerHTML = '<span class="icon">✓</span> Terkirim!';
      btn.style.background = '#1e7a3c';
      setTimeout(() => {
        btn.innerHTML = 'Send message';
        btn.style.background = '';
        form.reset();
      }, 3500);
    });
  }

  // Lightbox functionality
  document.querySelectorAll('.project-card').forEach(card => {
    card.addEventListener('click', () => {
      const img = card.querySelector('.project-img');
      const alt = img.getAttribute('alt');
      const src = img.getAttribute('src');
      if (src) {
        const lightbox = document.createElement('div');
        lightbox.className = 'lightbox';
        const caption = card.querySelector('.p-body h4').textContent;
        lightbox.innerHTML = `
          <img src="${src}" alt="${alt}" loading="lazy"/>
          <span class="lightbox-caption">${caption}</span>
        `;
        lightbox.addEventListener('click', (e) => {
          if (e.target === lightbox) {
            lightbox.classList.remove('open');
            lightbox.remove();
          }
        });
        document.body.appendChild(lightbox);
        setTimeout(() => {
          lightbox.classList.add('open');
        }, 50);
      }
    });
  });

  // Login modal (halaman publik -> /admin/login)
  const loginModal = document.getElementById('login-modal');
  const loginForm = document.getElementById('login-form');
  const loginError = document.getElementById('login-error');
  const loginOpenButtons = document.querySelectorAll('.js-login-open');
  if (loginModal && loginForm && loginError && loginOpenButtons.length) {
    const openLogin = () => {
      loginModal.classList.add('open');
      loginModal.setAttribute('aria-hidden', 'false');
      loginError.textContent = '';
      const firstInput = loginForm.querySelector('input[name="username"]');
      if (firstInput) firstInput.focus();
    };
    const closeLogin = () => {
      loginModal.classList.remove('open');
      loginModal.setAttribute('aria-hidden', 'true');
      loginError.textContent = '';
      loginForm.reset();
    };

    loginOpenButtons.forEach((btn) => btn.addEventListener('click', openLogin));
    loginModal.querySelectorAll('[data-close-login]').forEach((el) => {
      el.addEventListener('click', closeLogin);
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && loginModal.classList.contains('open')) closeLogin();
    });

    loginForm.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = loginForm.querySelector('button[type="submit"]');
      const originalText = btn.textContent;
      btn.disabled = true;
      btn.textContent = 'Memeriksa...';
      loginError.textContent = '';
      try {
        const res = await fetch(loginForm.action, {
          method: 'POST',
          headers: { 'X-Requested-With': 'XMLHttpRequest' },
          body: new URLSearchParams(new FormData(loginForm)),
        });
        const data = await res.json();
        if (res.ok && data.ok) {
          window.location.href = data.redirect || '/admin';
          return;
        }
        loginError.textContent = data.error || 'Login gagal. Coba lagi.';
      } catch (err) {
        loginError.textContent = 'Tidak dapat terhubung ke server.';
      } finally {
        btn.disabled = false;
        btn.textContent = originalText;
      }
    });
  }
})();
