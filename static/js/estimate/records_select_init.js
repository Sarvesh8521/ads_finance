function initSelect2WithFix() {
    $("#advertiser_select").select2(
        {
            placeholder: "Select Advertiser",
            width: '30%'
        }
    );
}

document.addEventListener("DOMContentLoaded", initSelect2WithFix);
document.addEventListener("htmx:afterSwap", initSelect2WithFix);
