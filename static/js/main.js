let sideBarOpen = true;
let justLoaded = true;

function toggleSidebar(button) {
    const sidebar = document.getElementById("sidebar");
    const isOpen = !sidebar.classList.contains("-translate-x-full");
    if (isOpen) {
        sidebar.classList.add("-translate-x-full");
        sidebar.classList.add("hidden");
        sidebar.classList.remove("sm:block");
        if(!window.matchMedia('(min-width: 640px)').matches){
            if(justLoaded){
                justLoaded = false;
                sidebar.classList.remove("-translate-x-full");
                sidebar.classList.remove("hidden");
                sidebar.classList.add("sm:block");
            }
            $("#main_content").toggle("hidden");
        }
    } else {
        sidebar.classList.remove("-translate-x-full");
        sidebar.classList.remove("hidden");
        sidebar.classList.add("sm:block");

        if(!window.matchMedia('(min-width: 640px)').matches){
            $("#main_content").toggle("hidden");
        }
    }

    const logoBox = document.getElementById("logo_box");
    logoBox.classList.toggle("-translate-x-full");

    button.classList.toggle("left-[9rem]");
    button.classList.toggle("sm:left-[14rem]");
    button.classList.toggle("left-[2rem]");
    button.classList.toggle("sm:left-[0.9rem]");
    sideBarOpen = !sideBarOpen;
}


function getCookie(c_name) {
    if(document.cookie.length > 0) {
        c_start = document.cookie.indexOf(c_name + "=");
        if(c_start != -1) {
            c_start = c_start + c_name.length + 1;
            c_end = document.cookie.indexOf(";", c_start);
            if(c_end == -1) c_end = document.cookie.length;
            return unescape(document.cookie.substring(c_start,c_end));
        }
    }
    return "";
}


function validate_form_fields(form_id){
    const required_fields = $('#'+ form_id + ' [required]');
    for (let req_ind = 0; req_ind < required_fields.length; req_ind++) {
        required_field = required_fields[req_ind];
        if(required_field.value == '' || required_field.value == undefined){
            return 0;
        }
    }
    return 1;
}


function getFormData(form_id){
    if(!validate_form_fields(form_id)){
        alert("Check all form fields");
        console.log("Validation Failure");
        return null;
    }
    const myform = document.getElementById(form_id);
    let fd = new FormData(myform );
    return fd
}

function formatDateForInput(dateStr) {
    return dateStr.split('T')[0]; // Just cut off the time part
}

function formatCurrency(num) {
    return  "₹ " + Number(num).toLocaleString('en-IN', { minimumFractionDigits: 2 });
}

function formatCurrencyWithoutDigits(num) {
    const number = Number(num);
    const formatted = number % 1 === 0
        ? number.toLocaleString('en-IN')
        : number.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    return "₹ " + formatted;
}


function toggleDropdown() {
    const dropdown = document.getElementById("userDropdown");
    dropdown.classList.toggle("hidden");
}

// Optional: Close dropdown on outside click
document.addEventListener('click', function (e) {
    const dropdown = document.getElementById("userDropdown");
    if (!e.target.closest('#userDropdown') && !e.target.closest('[onclick="toggleDropdown()"]')) {
        dropdown.classList.add('hidden');
    }
});

$(document).ready(function () {
    const endPicker = flatpickr("#po_date", {
        dateFormat: "Y-m-d",
    });
});













