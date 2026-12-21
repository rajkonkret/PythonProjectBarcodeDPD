const form = document.querySelector("#barcode-form");
const barcodeInput = document.querySelector("#barcode");
const providerInput = document.querySelector("#provider");
const submitButton = document.querySelector("#submit-button");
const message = document.querySelector("#message");
const result = document.querySelector("#result");
const trackingNumber = document.querySelector("#tracking-number");
const copyButton = document.querySelector("#copy-button");
const languageButtons = document.querySelectorAll(".language-button");
const translations = {
  pl: {
    topbarLabel: "Narzędzie do odczytu",
    headlineFirst: "Znajdź numer",
    headlineSecond: "przesyłki.",
    intro: "Wklej zawartość kodu kreskowego DPD. Wyodrębnimy z niego numer śledzenia.",
    providerLabel: "Dostawca",
    barcodeLabel: "Zawartość kodu kreskowego",
    barcodePlaceholder: "Wklej tutaj zeskanowany kod…",
    formatHint: "Wybierz przewoźnika, aby użyć jego formatu",
    submitButton: "Odczytaj kod",
    readingButton: "Odczytuję…",
    resultLabel: "NUMER PRZESYŁKI",
    copyButton: "Kopiuj",
    copiedButton: "Skopiowano",
    copyError: "Nie udało się skopiować numeru.",
    requestError: "Nie udało się odczytać kodu.",
    connectionError: "Nie udało się połączyć z serwerem.",
    footerDescription: "Proste narzędzie do szybkiego odczytu etykiet.",
    privacyNote: "PRYWATNIE · LOKALNIE · BEZ ZAPISYWANIA DANYCH",
    title: "DPD · Odczyt numeru przesyłki",
    languageLabel: "Wybór języka",
    copyAriaLabel: "Kopiuj numer przesyłki",
  },
  en: {
    topbarLabel: "Barcode reader",
    headlineFirst: "Find your",
    headlineSecond: "tracking number.",
    intro: "Paste the contents of a DPD barcode. We'll extract the tracking number for you.",
    providerLabel: "Carrier",
    barcodeLabel: "Barcode contents",
    barcodePlaceholder: "Paste the scanned code here…",
    formatHint: "Choose a carrier to use its barcode format",
    submitButton: "Read barcode",
    readingButton: "Reading…",
    resultLabel: "TRACKING NUMBER",
    copyButton: "Copy",
    copiedButton: "Copied",
    copyError: "Could not copy the tracking number.",
    requestError: "Could not read the barcode.",
    connectionError: "Could not connect to the server.",
    footerDescription: "A simple tool for quickly reading shipping labels.",
    privacyNote: "PRIVATE · LOCAL · NO DATA STORED",
    title: "DPD · Tracking number reader",
    languageLabel: "Choose language",
    copyAriaLabel: "Copy tracking number",
  },
};

let currentLanguage = localStorage.getItem("language") === "en" ? "en" : "pl";
let copyResetTimer;

function translate(key) {
  return translations[currentLanguage][key];
}

function setLanguage(language) {
  currentLanguage = translations[language] ? language : "pl";
  const dictionary = translations[currentLanguage];
  document.documentElement.lang = currentLanguage;
  document.title = dictionary.title;
  document.querySelector(".language-switch").setAttribute("aria-label", dictionary.languageLabel);
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = dictionary[element.dataset.i18n];
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
    element.placeholder = dictionary[element.dataset.i18nPlaceholder];
  });
  languageButtons.forEach((button) => {
    const active = button.dataset.language === currentLanguage;
    button.classList.toggle("is-active", active);
    button.setAttribute("aria-pressed", String(active));
  });
  copyButton.setAttribute("aria-label", dictionary.copyAriaLabel);
  localStorage.setItem("language", currentLanguage);
}

languageButtons.forEach((button) => {
  button.addEventListener("click", () => setLanguage(button.dataset.language));
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  result.hidden = true;
  message.hidden = true;
  submitButton.disabled = true;
  submitButton.querySelector("[data-i18n]").textContent = translate("readingButton");

  try {
    const response = await fetch("/api/parse", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        barcode: barcodeInput.value,
        provider: providerInput.value,
        language: currentLanguage,
      }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || translate("requestError"));
    }

    trackingNumber.textContent = data.tracking_number;
    result.hidden = false;
  } catch (error) {
    message.textContent = error.message || translate("connectionError");
    message.hidden = false;
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("[data-i18n]").textContent = translate("submitButton");
  }
});

copyButton.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(trackingNumber.textContent);
    copyButton.querySelector("[data-i18n]").textContent = translate("copiedButton");
    window.clearTimeout(copyResetTimer);
    copyResetTimer = window.setTimeout(() => {
      copyButton.querySelector("[data-i18n]").textContent = translate("copyButton");
    }, 1600);
  } catch {
    message.textContent = translate("copyError");
    message.hidden = false;
  }
});

setLanguage(currentLanguage);
