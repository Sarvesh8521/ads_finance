const defaultAgencyFeePercInput = 10;

function calculateMediaItemTotal(row, type) {
    //get elements
    const mediaAmountInput = row.querySelector('.media-amount');
    const agencyFeePercInput = row.querySelector('.media-agency-fee-perc');
    const agencyFeeFixedInput = row.querySelector('.media-agency-fee-fixed');
    const mediaTotalInput = row.querySelector('.media-total');
    //calculate
    const media_amount = parseFloat(mediaAmountInput?.value) || 0;
    const media_agency_perc = parseFloat(agencyFeePercInput?.value) || 0;
    const media_agency_fixed = parseFloat(agencyFeeFixedInput?.value) || 0;


    let media_agency_fee = null;
    if(type == 'media-agency-fee-perc'){
        agencyFeeFixedInput.value = 0;
        media_agency_fee = media_amount * media_agency_perc / 100;
    }else if(type == 'media-agency-fee-fixed'){
        agencyFeePercInput.value = 0;
        media_agency_fee = media_agency_fixed;
    }else if(type == 'media-amount'){
        isPerc = media_agency_perc > 0;
        isFixed = media_agency_fixed > 0;
        if(isPerc && isFixed){
            agencyFeeFixedInput.value = 0;
            agencyFeePercInput.value = defaultAgencyFeePercInput;
            media_agency_fee = media_amount * defaultAgencyFeePercInput / 100;
        }else{
            const current_media_agency_perc = parseFloat(agencyFeePercInput?.value) || 0;
            const current_media_agency_fixed = parseFloat(agencyFeeFixedInput?.value) || 0;
            media_agency_fee = current_media_agency_fixed +
                                         (media_amount * current_media_agency_perc / 100);
        }

    }
    const total = media_amount + media_agency_fee;
    //set values
    const displayText = `<div>
                            <span>${formatCurrencyWithoutDigits(media_amount)}</span>
                            <span>+ ${formatCurrencyWithoutDigits(media_agency_fee)}</span>
                         </div>`;

    if (mediaTotalInput) {
        mediaTotalInput.innerHTML = media_amount ? displayText : '';
    }
    return { media_amount, media_agency_fee };
}


function calculateMediaGrossTotal() {
    let mediaEstimateTotal = 0;
    let mediaAgencyFeeTotal = 0;

    const rows = document.querySelectorAll('#estimateMediaItemstableBody tr');
    rows.forEach(row => {
        const media_amount = parseFloat(row.querySelector('.media-amount')?.value) || 0;
        const agency_fee_percentage = parseFloat(row.querySelector('.media-agency-fee-perc')?.value) || 0;
        const agency_fee_fixed = parseFloat(row.querySelector('.media-agency-fee-fixed')?.value) || 0;
        const agency_fee = agency_fee_fixed + media_amount*agency_fee_percentage/100;

        mediaEstimateTotal += media_amount;
        mediaAgencyFeeTotal += agency_fee;
    });
    mediaGrossTotal = mediaEstimateTotal + mediaAgencyFeeTotal;
    document.getElementById('mediaGrossTotal').textContent = formatCurrency(mediaGrossTotal);
    return {mediaEstimateTotal, mediaAgencyFeeTotal}
}


function calculateRetainerGrossTotal() {
    let retainerGrossTotal = 0;
    const rows = document.querySelectorAll('#estimateRetainerItemsTableBody tr');
    rows.forEach(row => {
        const retainer_amount = parseFloat(row.querySelector('.retainer-amount')?.value) || 0;
        retainerGrossTotal += retainer_amount;
    });
    document.getElementById('retainerGrossTotal').textContent = formatCurrency(retainerGrossTotal);
    return retainerGrossTotal
}


function calculateOneTimeGrossTotal() {
    let oneTimeGrossTotal = 0;
    const rows = document.querySelectorAll('#estimateOneTimeItemsTableBody tr');
    rows.forEach(row => {
        const one_time_amount = parseFloat(row.querySelector('.one-time-amount')?.value) || 0;
        oneTimeGrossTotal += one_time_amount;
    });
    document.getElementById('oneTimeGrossTotal').textContent = formatCurrency(oneTimeGrossTotal);
    return oneTimeGrossTotal
}


function calculateGrandTotals(mediaEstimateTotal, mediaAgencyFeeTotal, retainerGrossTotal, oneTimeGrossTotal){
    estimateGrossTotal = mediaEstimateTotal + retainerGrossTotal + oneTimeGrossTotal;
    document.getElementById('estimateGrossTotal').textContent = formatCurrency(estimateGrossTotal);
    agencyFeeSpanBox = document.getElementById('agencyFeeSpanBox');
    document.getElementById('agencyFeeGrossTotal').textContent = formatCurrency(mediaAgencyFeeTotal);
    grossTotal = estimateGrossTotal + mediaAgencyFeeTotal;
    document.getElementById('grossTotal').textContent = formatCurrency(grossTotal);
    gstValue = 18 * grossTotal/100;
    document.getElementById('gstValue').textContent = formatCurrency(gstValue);
    netTotal = grossTotal + gstValue;
    document.getElementById('netTotal').textContent = formatCurrency(netTotal);
}


function calcMedia(){
    const {mediaEstimateTotal, mediaAgencyFeeTotal} = calculateMediaGrossTotal();
    retainerGrossTotal = calculateRetainerGrossTotal();
    oneTimeGrossTotal = calculateOneTimeGrossTotal();
    calculateGrandTotals(mediaEstimateTotal, mediaAgencyFeeTotal, retainerGrossTotal, oneTimeGrossTotal);
}


function calcRetainer(){
    retainerGrossTotal = calculateRetainerGrossTotal();
    const {mediaEstimateTotal, mediaAgencyFeeTotal} = calculateMediaGrossTotal();
    oneTimeGrossTotal = calculateOneTimeGrossTotal();
    calculateGrandTotals(mediaEstimateTotal, mediaAgencyFeeTotal, retainerGrossTotal, oneTimeGrossTotal);
}


function calcOneTime(){
    oneTimeGrossTotal = calculateOneTimeGrossTotal();
    const {mediaEstimateTotal, mediaAgencyFeeTotal} = calculateMediaGrossTotal();
    retainerGrossTotal = calculateRetainerGrossTotal();
    calculateGrandTotals(mediaEstimateTotal, mediaAgencyFeeTotal, retainerGrossTotal, oneTimeGrossTotal);
}


document.addEventListener('input', (e) => {
    if (e.target.matches('.media-amount') ||
        e.target.matches('.media-agency-fee-perc') ||
        e.target.matches('.media-agency-fee-fixed')
    ){
        const row = e.target.closest('tr');
        if(e.target.matches('.media-agency-fee-perc')){
            calculateMediaItemTotal(row, 'media-agency-fee-perc');
        }

        if(e.target.matches('.media-agency-fee-fixed')){
            calculateMediaItemTotal(row, 'media-agency-fee-fixed');
        }

        if(e.target.matches('.media-amount')){
            calculateMediaItemTotal(row, 'media-amount');
        }


        calcMedia();
    }
    if (e.target.matches('.retainer-amount')) {
        calcRetainer();
    }
    if (e.target.matches('.one-time-amount')) {
        calcOneTime();
    }
});