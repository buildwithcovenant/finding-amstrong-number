const menuToggle = document.getElementById('menuToggle');
const sidebar = document.getElementById('sidebar');
const mainArea = document.querySelector('.main-area');

if (menuToggle && sidebar && mainArea) {
    menuToggle.addEventListener('click', () => {
        const isMobile = window.matchMedia('(max-width: 768px)').matches;

        if (isMobile) {
            const isOpen = sidebar.classList.toggle('is-open');
            menuToggle.setAttribute('aria-expanded', String(isOpen));
            menuToggle.setAttribute('aria-label', isOpen ? 'Close menu' : 'Open menu');
            menuToggle.textContent = isOpen ? '×' : '☰';
            return;
        }

        const isCollapsed = sidebar.classList.toggle('is-collapsed');
        mainArea.classList.toggle('is-collapsed', isCollapsed);
        menuToggle.setAttribute('aria-expanded', String(!isCollapsed));
        menuToggle.setAttribute('aria-label', isCollapsed ? 'Open menu' : 'Close menu');
        menuToggle.textContent = isCollapsed ? '☰' : '×';
    });
}
