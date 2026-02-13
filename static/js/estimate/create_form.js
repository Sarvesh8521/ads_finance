async function showError(message) {
  await Swal.fire({ icon: "error", text: message });
  return false;
}


async function on_create_estimate_submit(event){
    event.preventDefault();
    const form = document.getElementById('estimate_creation_form');
    if (!form.checkValidity()) {
        form.reportValidity();
        return false;
    }

    const business_estimate_item_type = $("#business_estimate_item_type").val();
    let totalEstimateAmount = 0;
    if(business_estimate_item_type == 'media'){
        let mediaEstimateTotal = 0;
        let mediaAgencyFeeTotal = 0;
        const rows = document.querySelectorAll('#estimateMediaItemstableBody tr');
        for (const row of rows) {
            const media_amount = parseFloat(row.querySelector('.media-amount')?.value) || 0;
            if(media_amount == 0){
                row.classList.add("bg-red-100");
                row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                await showError(`Estimate Amount cannot be zero.. Check all items again.`);
                return false;
            }
            const agency_fee_percentage = parseFloat(row.querySelector('.media-agency-fee-perc')?.value) || 0;
            const agency_fee_fixed = parseFloat(row.querySelector('.media-agency-fee-fixed')?.value) || 0;
            if(agency_fee_percentage == 0 && agency_fee_fixed == 0){
                row.classList.add("bg-red-100");
                row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                await showError(`Agency fee cannot be zero.. Check all items again.`);
                return false;
            }
            if(agency_fee_percentage > 0 && agency_fee_fixed > 0){
                row.classList.add("bg-red-100");
                row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                await showError(`Invalid Agency fee.. Check all items again.`);
                return false;
            }
            const agency_fee = agency_fee_fixed + media_amount*agency_fee_percentage/100;
            mediaEstimateTotal += media_amount;
            mediaAgencyFeeTotal += agency_fee;
        }
        totalEstimateAmount = mediaEstimateTotal + mediaAgencyFeeTotal;
    }else if(business_estimate_item_type == 'retainer'){
        let retainerGrossTotal = 0;
        const rows = document.querySelectorAll('#estimateRetainerItemsTableBody tr');
        for (const row of rows) {
            const retainer_amount = parseFloat(row.querySelector('.retainer-amount')?.value) || 0;
            if(retainer_amount == 0){
                row.classList.add("bg-red-100");
                row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                await showError(`Estimate Amount cannot be zero.. Check all items again.`);
                return false;
            }
            retainerGrossTotal += retainer_amount;
        }
        totalEstimateAmount = retainerGrossTotal;
    }else if(business_estimate_item_type == 'one_time'){
        let oneTimeGrossTotal = 0;
        const rows = document.querySelectorAll('#estimateOneTimeItemsTableBody tr');
        for (const row of rows) {
            const one_time_amount = parseFloat(row.querySelector('.one-time-amount')?.value) || 0;
            if(one_time_amount == 0){
                row.classList.add("bg-red-100");
                row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                await showError(`Estimate Amount cannot be zero.. Check all items again.`);
                return false;
            }
            oneTimeGrossTotal += one_time_amount;
        }
        totalEstimateAmount = oneTimeGrossTotal;
    }else{
        await showError(`Check business type.`);
        return false;
    }
    const displayTotal = formatCurrencyWithoutDigits(totalEstimateAmount || 0);
    const result = await Swal.fire({
        icon: "question",
        title: "Submit this estimate?",
        html: `
            <div style="text-align: left; margin: 0 auto; width: fit-content;">
                <div>Total Amount is</div>
                <div><b>${displayTotal}</b> (Excl. GST)</div>
                <br>
            </div>
        `,
        showCancelButton: true,
        confirmButtonText: 'Yes, submit it!',
        cancelButtonText: 'Cancel',
    });

    if (result.isConfirmed) {
        const submitBtn = document.querySelector("#create_estimate_submit_btn");
        submitBtn.disabled = true;
        Swal.fire({ title: "Submitting...", allowOutsideClick: false, didOpen: () => Swal.showLoading() });
        form.submit();
    }
    return false;
}


$(document).ready(function () {
    showEmptyTab('media', false);
});
