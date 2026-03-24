// Functions
function sendToSerial(message) {
    fetch('/log_to_console', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 'log': message }),
    });
}


function showDiv(selectElement) {
    // Get the value of the selected option
    const selectedValue = selectElement.value;

    // Get all elements with the class 'hidden-div'
    const divs = document.getElementsByClassName('hidden_div');
    // Hide all divs
    for (let i = 0; i < divs.length; i++) {
        divs[i].style.display = 'none';
    }

    const targetDiv = document.getElementById(selectElement.value + "_filter_option");
    // Show the specific div that matches the selected value
    if (selectedValue !== "none" && targetDiv) {
        targetDiv.style.display = 'block'; // Or 'inline-block', depending on layout needs
    }

    // reset the other hidden div values
    const hiddenDivs = document.getElementsByClassName("hidden_div");
    for (let i=0; i < hiddenDivs.length; i++) {
        // Reset the input values that are not being used right now
        if (hiddenDivs[i].id !== targetDiv.id) {

            hiddenDivs[i].value = ""
        }
    }

}

function hideHiddenDiv() {
    const hiddenDivs = document.getElementsByClassName("hidden_div")
    for (let i=0; i < hiddenDivs.length; i++) {
        hiddenDivs[i].style.display = 'none';
    }
}

// MAIN
document.addEventListener("DOMContentLoaded", main);

function main() {
    const resetButton = document.getElementById("reset_button");
    resetButton.addEventListener("click", hideHiddenDiv);
}
