
const userInput = document.getElementById("user_input");

const convertButton = document.getElementById("convert_button");

const loadingMessage = document.getElementById("loading");
const errorMessage = document.getElementById("error_message");
const resultSection = document.getElementById("result_section");


// Convert currency using natural language
convertButton.addEventListener("click", async function () {

    const userRequest = userInput.value.trim();

    // Validate input
    if (!userRequest) {

        errorMessage.textContent =
            "Please enter a currency conversion request.";

        errorMessage.style.display = "block";
        resultSection.style.display = "none";

        return;
    }

    // Show loading message
    errorMessage.style.display = "none";
    resultSection.style.display = "none";

    loadingMessage.textContent =
        "Understanding your request and fetching exchange rates...";

    loadingMessage.style.display = "block";

    convertButton.disabled = true;

    try {

        // Send the complete sentence to Flask
        const response = await fetch("/convert", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({
                user_input: userRequest
            })

        });

        // Receive response from Python
        const result = await response.json();

        if (!response.ok || !result.success) {

            throw new Error(
                result.error || "Currency conversion failed."
            );

        }

        // Display converted amount
        document.getElementById("converted_amount").textContent =
            `${Number(result.converted_amount).toLocaleString(
                "en-IN",
                { maximumFractionDigits: 2 }
            )} ${result.to_currency}`;

        // Display exchange rate
        document.getElementById("exchange_rate").textContent =
            `1 ${result.from_currency} = ${Number(
                result.exchange_rate
            ).toFixed(6)} ${result.to_currency}`;

        // Display rate date
        document.getElementById("conversion_date").textContent =
            `Rate Date: ${result.rate_date}`;

        resultSection.style.display = "block";

    } catch (error) {

        errorMessage.textContent = error.message;
        errorMessage.style.display = "block";

    } finally {

        loadingMessage.style.display = "none";
        convertButton.disabled = false;

    }

});


// Allow Enter key to submit the request
userInput.addEventListener("keydown", function (event) {

    if (event.key === "Enter") {
        convertButton.click();
    }

});


// Make example requests clickable
const exampleButtons = document.querySelectorAll(".example-button");

exampleButtons.forEach(function (button) {

    button.addEventListener("click", function () {

        // Get the selected example
        const exampleText = button.dataset.example;

        // Populate the input field
        userInput.value = exampleText;

        // Clear previous messages and results
        errorMessage.style.display = "none";
        resultSection.style.display = "none";

        // Focus on the input field
        userInput.focus();

    });

});
