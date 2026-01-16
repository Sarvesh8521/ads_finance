function calculateReleaseOrderTotals() {
    let total = 0;

    document.querySelectorAll('.release-media-cost').forEach(input => {
        const val = parseFloat(input.value) || 0;
        total += val;
    });

    const gst = total * 0.18;
    const netTotal = total + gst;

    document.getElementById('releaseGrossTotal').textContent = `₹ ${total.toLocaleString('en-IN', {minimumFractionDigits: 2})}`;
    document.getElementById('releaseGstValue').textContent = `₹ ${gst.toLocaleString('en-IN', {minimumFractionDigits: 2})}`;
    document.getElementById('releaseNetTotal').textContent = `₹ ${netTotal.toLocaleString('en-IN', {minimumFractionDigits: 2})}`;
}



//Attach event listeners
document.addEventListener("input", function(e) {
    if (e.target.classList.contains("release-media-cost")) {
        calculateReleaseOrderTotals();
    }
});


document.addEventListener("DOMContentLoaded", () => {
    calculateReleaseOrderTotals();
});


function updateReleaseSummaryBoxVisibility() {
    var grossTotalText = document.getElementById('releaseGrossTotal').textContent.replace(/[^\d.]/g, '');
    var grossTotal = parseFloat(grossTotalText) || 0;
    var summaryBox = document.getElementById('release-summary-box');
    if (grossTotal > 0) {
        summaryBox.style.display = 'flex';
    } else {
        summaryBox.style.display = 'none';
    }
}
