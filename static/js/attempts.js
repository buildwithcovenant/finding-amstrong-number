(function () {
    // Apply the type filter as soon as a choice is made.
    // Without JavaScript the "Apply" button in the template does the same job.
    const typeSelect = document.getElementById('att-type');
    if (typeSelect && typeSelect.form) {
        typeSelect.addEventListener('change', () => typeSelect.form.submit());
    }

    // The database stores UTC. Show each time in the viewer's own time zone,
    // formatted like "May 18, 2025 · 10:42".
    const dateFormat = new Intl.DateTimeFormat('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric'
    });
    const timeFormat = new Intl.DateTimeFormat('en-GB', {
        hour: '2-digit',
        minute: '2-digit',
        hourCycle: 'h23'
    });

    document.querySelectorAll('time[datetime]').forEach((el) => {
        const moment = new Date(el.getAttribute('datetime'));
        if (Number.isNaN(moment.getTime())) {
            return;
        }
        el.textContent = `${dateFormat.format(moment)} \u00b7 ${timeFormat.format(moment)}`;
    });
})();