function initSelect2WithFix() {
    let advertiserSelectObj = $('#advertiser_id');
    advertiserSelectObj.select2(
        {
            placeholder: "Select Advertiser",
            width: '30%'
        }
    );
    advertiserSelectObj.on('select2:select select2:unselect', function () {
        this.dispatchEvent(new Event('change', { bubbles: true }));
    });
}

document.addEventListener("DOMContentLoaded", initSelect2WithFix);
document.addEventListener("htmx:afterSwap", initSelect2WithFix);
