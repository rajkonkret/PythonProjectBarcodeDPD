const form = document.querySelector("#barcode-form");
const barcodeInput = document.querySelector("#barcode");
const providerInput = document.querySelector("#provider");
const submitButton = document.querySelector("#submit-button");
const message = document.querySelector("#message");
const result = document.querySelector("#result");
const trackingNumber = document.querySelector("#tracking-number");
const copyButton = document.querySelector("#copy-button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  result.hidden = true;
  message.hidden = true;
  submitButton.disabled = true;
  submitButton.querySelector("span").textContent = "Odczytuję…";

  try {
    const response = await fetch("/api/parse", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        barcode: barcodeInput.value,
        provider: providerInput.value,
      }),
    });
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.error || "Nie udało się odczytać kodu.");
    }

    trackingNumber.textContent = data.tracking_number;
    result.hidden = false;
  } catch (error) {
    message.textContent = error.message || "Nie udało się połączyć z serwerem.";
    message.hidden = false;
  } finally {
    submitButton.disabled = false;
    submitButton.querySelector("span").textContent = "Odczytaj kod";
  }
});

copyButton.addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText(trackingNumber.textContent);
    copyButton.textContent = "Skopiowano ✓";
    window.setTimeout(() => {
      copyButton.textContent = "Kopiuj ▢";
    }, 1600);
  } catch {
    message.textContent = "Nie udało się skopiować numeru.";
    message.hidden = false;
  }
});
