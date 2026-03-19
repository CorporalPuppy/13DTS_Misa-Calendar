const divElements = document.getElementsByClassName('.hidden_div');

    for (let div of divElements) {
        div.addEventListener('')
        div.style.display = 'none';
    }

const resetButton = document.getElementById('reset_button')
    resetButton.addEventListener('click', function () {
        if ()
    })

function sendToSerial(message) {
    fetch('/log_to_console', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ 'log': message }),
    });
}


function showDiv(selectElement, target_div_id) {
    // Get the value of the selected option
    var selectedValue = selectElement.value;

    // Get all elements with the class 'hidden-div'
    var divs = document.getElementsByClassName('hidden_div');

    // Hide all divs
    for (var i = 0; i < divs.length; i++) {
        divs[i].style.display = 'none';
    }

    target_div_id = target_div_id + "_filter_option"
    // Show the specific div that matches the selected value
    if (selectedValue !== "none") {
        var targetDiv = document.getElementById(target_div_id);
        if (targetDiv) {
            targetDiv.style.display = 'block'; // Or 'inline-block', depending on layout needs
        }
    }
}

function resetHiddenDiv() {

}