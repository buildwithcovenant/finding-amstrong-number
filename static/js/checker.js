const MAX_DIGITS = 10;
const MAX_NUMBER = 9999999999;
const MAX_RANGE_SPAN = 1000000;

const GENERIC_ERROR = "Something went wrong. Please refresh the page and log in again.";

async function postJSON(url, payload) {
  const response = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return response.json();
}

/* ---------- Find in Range ---------- */
const rangeForm = document.getElementById("range-number-checker-form");
const rangeError = document.getElementById("range-error-message");
const totalCount = rangeForm.querySelector(".total-count");
const resultList = rangeForm.querySelector(".result-list");

function clearRange() {
  rangeError.textContent = "";
  resultList.innerHTML = "";
  totalCount.textContent = "0";
}

rangeForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearRange();

  const minValue = Number(document.getElementById("min").value);
  const maxValue = Number(document.getElementById("max").value);

  // Quick checks in the browser (the server repeats them)
  if (minValue > maxValue) {
    rangeError.textContent = `Min: ${minValue} / Max: ${maxValue}. Min must be less than or equal to Max.`;
    return;
  }
  if (maxValue > MAX_NUMBER) {
    rangeError.textContent = `Numbers can have at most ${MAX_DIGITS} digits.`;
    return;
  }
  if (maxValue - minValue > MAX_RANGE_SPAN) {
    rangeError.textContent = `Search up to ${MAX_RANGE_SPAN.toLocaleString()} numbers at a time (Max minus Min).`;
    return;
  }

  try {
    const data = await postJSON(rangeForm.dataset.url, {
      min: document.getElementById("min").value,
      max: document.getElementById("max").value,
    });

    if (!data.ok) {
      rangeError.textContent = data.error;
      return;
    }

    totalCount.textContent = data.total;

    if (data.total === 0) {
      const li = document.createElement("li");
      li.className = "result-empty";
      li.textContent = `No matches in ${data.min}–${data.max}. Try a wider range, such as 100–2000.`;
      resultList.appendChild(li);
      return;
    }

    data.found.forEach((n) => {
      const li = document.createElement("li");
      li.className = "chip";
      li.textContent = n;
      resultList.appendChild(li);
    });
  } catch (err) {
    rangeError.textContent = GENERIC_ERROR;
  }
});

rangeForm.addEventListener("reset", clearRange);

/* ---------- Check a Number ---------- */
const singleForm = document.getElementById("single-number-checker");
const singleError = document.getElementById("single-error-message");
const singleResult = singleForm.querySelector(".armstrong-result");
const statusEl = document.getElementById("armstrong-number-success");
const numberEl = document.getElementById("armstrong-number-display");
const digitsEl = document.getElementById("armstrong-number-digits");
const powerEl = document.getElementById("armstrong-number-power");
const formulaEl = document.getElementById("armstrong-number-formula");

function clearSingle() {
  singleError.textContent = "";
  singleResult.hidden = true;
  singleResult.classList.remove("is-success", "is-fail");
}

singleForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearSingle();

  const value = Number(document.getElementById("single-number").value);
  if (value > MAX_NUMBER) {
    singleError.textContent = `Numbers can have at most ${MAX_DIGITS} digits.`;
    return;
  }

  try {
    const data = await postJSON(singleForm.dataset.url, {
      number: document.getElementById("single-number").value,
    });

    if (!data.ok) {
      singleError.textContent = data.error;
      return;
    }

    numberEl.textContent = data.number;
    digitsEl.textContent = data.digits;
    powerEl.textContent = data.power;
    formulaEl.textContent = data.working;

    if (data.is_armstrong) {
      statusEl.textContent = "✓ It is an Armstrong Number";
      singleResult.classList.add("is-success");
    } else {
      statusEl.textContent = "× Not an Armstrong Number";
      singleResult.classList.add("is-fail");
    }
    singleResult.hidden = false;
  } catch (err) {
    singleError.textContent = GENERIC_ERROR;
  }
});

singleForm.addEventListener("reset", clearSingle);