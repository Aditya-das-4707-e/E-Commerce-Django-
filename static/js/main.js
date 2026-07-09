setTimeout(() => {
    document.querySelectorAll('.message').forEach(el => {
        el.style.transition = 'opacity 0.3s ease';
        el.style.opacity = '0';
        setTimeout(() => el.remove(), 300);
    });
}, 4000);
