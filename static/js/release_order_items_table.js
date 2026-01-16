function updateReleaseOrderItemCount() {
    document.getElementById("rowCount").innerText = document.getElementById("releaseOrderItemstableBody").rows.length;
}

function addReleaseOrderItem() {
    let releaseOrderItemstableBody = document.getElementById("releaseOrderItemstableBody");
    let row = document.createElement("tr");
    row.innerHTML = `<td><input type="text" name="site_name[]"
                            class="w-full p-2 border border-gray-300 rounded" required></td>
                     <td><input type="text" name="ad_unit[]"
                            class="w-full p-2 border border-gray-300 rounded" required></td>
                     <td><input type="text" name="buying_type[]"
                            class="w-full p-2 border border-gray-300 rounded" required></td>
                     <td><input type="number" name="media_cost[]" min="0"
                            class="w-full p-2 border border-gray-300 rounded" required></td>`;
    releaseOrderItemstableBody.appendChild(row);
    updateReleaseOrderItemCount();
    setTimeout(() => {
        const rect = row.getBoundingClientRect();
        const absoluteY = window.scrollY + rect.top;
        window.scrollTo({
            top: absoluteY - 100,
            behavior: 'smooth'
        });
    }, 50);
}

function removeReleaseOrderItem() {
    let releaseOrderItemstableBody = document.getElementById("releaseOrderItemstableBody");
    if (releaseOrderItemstableBody.rows.length > 1) {
        releaseOrderItemstableBody.deleteRow(-1);
        updateReleaseOrderItemCount();
    }
}




function calculateReleaseOrderItemsTotal() {
    const amountInputs = document.querySelectorAll('input[name="media_cost[]"]');
    let grossTotal = 0;
    amountInputs.forEach(input => {
        const value = parseFloat(input.value.replace(/,/g, '')) || 0;
        grossTotal += value;
    });

    const gstPercent = parseFloat(document.getElementById('gstInput').value) || 0;
    const gstAmount = (grossTotal * gstPercent) / 100;
    const netTotal = grossTotal + gstAmount;

    document.getElementById('grossTotal').textContent = formatCurrency(grossTotal);
    document.getElementById('gstAmount').textContent = `+ ${formatCurrency(gstAmount)}`;
    document.getElementById('netTotal').textContent = formatCurrency(netTotal);
    return netTotal
}


document.addEventListener('input', (e) => {
    if (e.target.name === "media_cost[]" || e.target.id === "gstInput") {
        calculateReleaseOrderItemsTotal();
    }
});


document.addEventListener("DOMContentLoaded", function () {
    $("#create-release-order-submit-btn").on("click", function (e) {
        const selectedOption = $('#estimate-select option:selected');
        const selectedId = selectedOption.val();
        if (!selectedId) {
            console.log("estimate not selected");
        }else{
            const estimateTotal = selectedOption.data('net_total');
            const amountInputs = document.querySelectorAll('input[name="media_cost[]"]');
            let grossTotal = 0;
            amountInputs.forEach(input => {
                const value = parseFloat(input.value.replace(/,/g, '')) || 0;
                grossTotal += value;
            });

            const gstPercent = parseFloat(document.getElementById('gstInput').value) || 0;
            const gstAmount = (grossTotal * gstPercent) / 100;
            const netTotal = grossTotal + gstAmount;

            if (estimateTotal < netTotal) {
                e.preventDefault();
                alert("RO Total cannot be greater than Estimate Total.");
            }
        }

    });
});


window.onload = updateReleaseOrderItemCount;
window.addEventListener('DOMContentLoaded', calculateReleaseOrderItemsTotal);
