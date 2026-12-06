document.querySelectorAll('.toggle-pw').forEach((toggleButton) => {
    const inputWrap = toggleButton.closest('.input-wrap');
    const passwordInput = inputWrap && inputWrap.querySelector('input');
    const eyeIcon = toggleButton.querySelector('i');

    if (!passwordInput || !eyeIcon) {
        return;
    }

    toggleButton.setAttribute('aria-label', 'Show password');
    toggleButton.setAttribute('aria-pressed', 'false');

    toggleButton.addEventListener('click', () => {
        const isPasswordVisible = passwordInput.type === 'text';
        passwordInput.type = isPasswordVisible ? 'password' : 'text';
        toggleButton.setAttribute('aria-label', isPasswordVisible ? 'Show password' : 'Hide password');
        toggleButton.setAttribute('aria-pressed', String(!isPasswordVisible));
        eyeIcon.classList.toggle('fa-eye', isPasswordVisible);
        eyeIcon.classList.toggle('fa-eye-slash', !isPasswordVisible);
    });
});

const registerPasswordInput = document.getElementById('password');
const strengthBar = document.getElementById('strengthBar');
const strengthLabel = document.getElementById('strengthLabel');

if (registerPasswordInput && strengthBar && strengthLabel) {
    const strengthSegments = strengthBar.querySelectorAll('span');

    registerPasswordInput.addEventListener('input', () => {
        const password = registerPasswordInput.value;
        const criteria = [
            password.length >= 8,
            /[a-z]/.test(password) && /[A-Z]/.test(password),
            /\d/.test(password),
            /[^A-Za-z0-9]/.test(password)
        ];
        const score = password.length >= 8
            ? criteria.filter(Boolean).length
            : 0;
        const strengthNames = ['', 'Weak', 'Fair', 'Good', 'Strong'];

        strengthSegments.forEach((segment, index) => {
            segment.classList.toggle('is-active', index < score);
        });
        strengthBar.dataset.strength = String(score);
        strengthLabel.textContent = password
            ? `Password Strength: ${password.length < 8 ? 'Too short' : strengthNames[score]}`
            : 'Password Strength: ';
    });
}