const singleNumberInput = document.getElementById('single-number');
const singleNumberCheckerForm = document.getElementById('single-number-checker');
const minimumInput = document.getElementById('min');
const maximumInput = document.getElementById('max');
const rangeNumberCheckerForm = document.getElementById('range-number-checker-form');
const armstrongRangeResults = document.querySelector('.result-list');
const armstrongRangeCount = document.querySelector('.total-count');
const rangeErrorMessage = document.getElementById('range-error-message');
const MAX_RANGE_SIZE = 10;

const armStrongNumberResult = document.querySelector('.armstrong-result');
const armStrongNumberSuccess = document.getElementById('armstrong-number-success');
const armStrongNumberDisplay = document.getElementById('armstrong-number-display');
const armStrongNumberDigits = document.getElementById('armstrong-number-digits');
const armStrongNumberPower = document.getElementById('armstrong-number-power');
const armStrongNumberFormula = document.getElementById('armstrong-number-formula');
const armStrongNumberDescription = document.getElementById('armstrong-number-description');

// Return an object so both forms can reuse the math & formula data
function checkArmstrongNumber(num) {
    const digits = String(num).split('').map(Number);
    const power = digits.length;
    const sum = digits.reduce((total, d) => total + d ** power, 0);
    const formulaHTML = digits.map(d => `${d}<sup>${power}</sup>`).join(' + ') + ` = ${sum}`;

    return {
        isArmstrong: sum === num,
        power,
        sum,
        formulaHTML
    };
}

// Single number form
singleNumberCheckerForm.addEventListener('submit', (e) => {
    e.preventDefault();

    const rawValue = singleNumberInput.value.trim();
    const num = Number(rawValue);

    if (!rawValue || Number.isNaN(num) || num < 0 || !Number.isInteger(num)) {
        console.log('Please enter a valid positive whole number.');
        return;
    }

    const { isArmstrong, power, formulaHTML } = checkArmstrongNumber(num);
    armStrongNumberResult.style.display = 'block';
    armStrongNumberSuccess.innerHTML = `<i class="${isArmstrong ? 'fa-solid fa-check' : 'fa-solid fa-times'}"></i> ${num} is ${isArmstrong ? '' : 'not '}an Armstrong number.`;
    armStrongNumberDisplay.textContent = num;
    armStrongNumberDigits.textContent = power;
    armStrongNumberPower.textContent = power;
    armStrongNumberFormula.innerHTML = formulaHTML;
    armStrongNumberSuccess.style.color = isArmstrong ? '' : 'var(--color-error)';
    armStrongNumberDescription.style.display = isArmstrong ? '' : 'none';
    if (!isArmstrong) {
        armStrongNumberFormula.innerHTML = `${num} <i class="fa-solid fa-arrow-right"></i> ${formulaHTML} <i class="fa-solid fa-not-equal"></i> ${num}`;
    }

    armStrongNumberResult.classList.toggle('armstrong-result--success', isArmstrong);
    armStrongNumberResult.classList.toggle('armstrong-result--error', !isArmstrong);
});

singleNumberCheckerForm.addEventListener('reset', () => {
    armStrongNumberResult.style.display = 'none';
    armStrongNumberSuccess.textContent = '';
    armStrongNumberDisplay.textContent = '';
    armStrongNumberDigits.textContent = '';
    armStrongNumberPower.textContent = '';
    armStrongNumberFormula.textContent = '';
    armStrongNumberSuccess.style.color = '';
    armStrongNumberDescription.style.display = '';
    armStrongNumberResult.classList.remove('armstrong-result--success', 'armstrong-result--error');
});


rangeNumberCheckerForm.addEventListener('submit', (e) => {
    e.preventDefault();
    rangeErrorMessage.textContent = '';
    armstrongRangeResults.replaceChildren();
    armstrongRangeCount.textContent = '0';

    const minValue = minimumInput.value.trim();
    const maxValue = maximumInput.value.trim();
    const min = Number(minValue);
    const max = Number(maxValue);

    if (
        !minValue ||
        !maxValue ||
        !Number.isSafeInteger(min) ||
        !Number.isSafeInteger(max) ||
        min < 0 ||
        max < 0 ||
        min > max
    ) {
        rangeErrorMessage.textContent = 'Enter a valid range using non-negative whole numbers, with Min less than or equal to Max.';
        return;
    }

    if (max - min + 1 > MAX_RANGE_SIZE) {
        rangeErrorMessage.textContent = `Please choose a range containing no more than ${MAX_RANGE_SIZE} numbers.`;
        return;
    }

    const armstrongNumbers = [];
    for (let i = min; i <= max; i++) {
        const { isArmstrong } = checkArmstrongNumber(i);
        if (isArmstrong) {
            armstrongNumbers.push(i);
        }
    }

    armstrongRangeCount.textContent = armstrongNumbers.length;

    if (armstrongNumbers.length === 0) {
        const emptyMessage = document.createElement('li');
        emptyMessage.textContent = 'No Armstrong numbers found.';
        armstrongRangeResults.append(emptyMessage);
        return;
    }

    armstrongNumbers.forEach((number) => {
        const resultItem = document.createElement('li');
        resultItem.className = 'result-item';
        resultItem.textContent = number;
        armstrongRangeResults.append(resultItem);
    });
});

rangeNumberCheckerForm.addEventListener('reset', () => {
    rangeErrorMessage.textContent = '';
    armstrongRangeResults.replaceChildren();
    armstrongRangeCount.textContent = '0';
});
