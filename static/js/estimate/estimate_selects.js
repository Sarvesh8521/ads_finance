$(document).ready(function () {
    $("#advertiser_select").select2(
    {
        placeholder: "Select Advertiser",
        width: '100%'
    }
    );
    $('#advertiser_select_box').removeClass("hidden");
});