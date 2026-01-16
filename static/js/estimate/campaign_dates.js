$(document).ready(function () {
    const startPicker = flatpickr("#campaign_start_date", {
        dateFormat: "Y-m-d",
        defaultDate: estimate_campaign_start_date,
        onChange: function(selectedDates, dateStr, instance) {
            const endInput = document.getElementById("campaign_end_date")._flatpickr;
            if (selectedDates.length > 0 && endInput) {
                endInput.set('minDate', selectedDates[0]);
            }
            calculateDuration();
        }
    });

    const endPicker = flatpickr("#campaign_end_date", {
        dateFormat: "Y-m-d",
        defaultDate: estimate_campaign_end_date,
        onChange: function(selectedDates, dateStr, instance) {
            const startInput = document.getElementById("campaign_start_date")._flatpickr;
            if (selectedDates.length > 0 && startInput) {
                startInput.set('maxDate', selectedDates[0]);
            }
            calculateDuration();
        }
    });

    function calculateDuration() {
        const start = document.getElementById("campaign_start_date")._flatpickr.selectedDates[0];
        const end = document.getElementById("campaign_end_date")._flatpickr.selectedDates[0];

        if (start && end) {
            const diffTime = end - start;
            const diffDays = diffTime / (1000 * 60 * 60 * 24);
            document.getElementById("campaign_duration").value = diffDays >= 0 ? (diffDays + 1) : '';
        } else {
            document.getElementById("campaign_duration").value = '';
        }
    }
    calculateDuration();
});