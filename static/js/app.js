document.addEventListener('DOMContentLoaded', () => {
  const root = document.documentElement;
  const themeButton = document.querySelector('[data-theme-toggle]');
  const savedTheme = localStorage.getItem('eballot-theme');
  if (savedTheme === 'dark') root.dataset.theme = 'dark';
  themeButton?.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    localStorage.setItem('eballot-theme', root.dataset.theme);
    if (window.lucide) lucide.createIcons();
  });
  const menuButton = document.querySelector('[data-menu-toggle]');
  const nav = document.querySelector('[data-main-nav]');
  menuButton?.addEventListener('click', () => {
    const expanded = menuButton.getAttribute('aria-expanded') === 'true';
    menuButton.setAttribute('aria-expanded', String(!expanded));
    nav?.classList.toggle('is-open', !expanded);
  });
  document.querySelectorAll('[data-copy]').forEach(button => button.addEventListener('click', async () => {
    const target = document.querySelector(button.dataset.copy);
    if (!target) return;
    try { await navigator.clipboard.writeText(target.textContent.trim()); button.innerHTML = '<i data-lucide="check"></i> Copied'; if (window.lucide) lucide.createIcons(); }
    catch { button.textContent = 'Copy unavailable'; }
  }));
});
