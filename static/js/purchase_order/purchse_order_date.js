$(document).ready(function () {
    const poDatePicker = flatpickr("#po_date", {
        dateFormat: "Y-m-d",
        maxDate: "today",   // disables future dates
        onChange: function(selectedDates, dateStr, instance) {
            if (selectedDates.length > 0) {
                console.log("Selected PO Date:", dateStr);
            }
        }
    });

});