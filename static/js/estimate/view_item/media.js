function release_media_estimate_item(record_id, estimate_item_id){
    console.log(record_id, estimate_item_id)
    const form = document.getElementById(`release_form_${record_id}_${estimate_item_id}`);
    if (!form) {
        alert("Something went wrong.");
        return;
    }
    const estimateItemStatus = form.querySelector('input[name="estimate_item_status"]');
    if(estimateItemStatus.value != 'pending'){
        return;
    }
    const releaseInput = form.querySelector('input[name="release_amount"]');
    const mediaInput = form.querySelector('input[name="media_amount"]');
    const releaseAmount = parseFloat(releaseInput.value);
    const mediaAmount = parseFloat(mediaInput.value);

    if (isNaN(releaseAmount) || isNaN(mediaAmount)) {
        alert("Please enter a valid release amount.");
        return;
    }
    if (releaseAmount > mediaAmount) {
        alert("Release amount cannot be greater than the media estimate amount.");
        return;
    }
    console.log('success');
    const fd = getFormData(`release_form_${record_id}_${estimate_item_id}`);
    if(fd == null) return;
    releaseBtn = $(`#release_media_estimate_item_btn_${record_id}_${estimate_item_id}`);
    releaseBtn.prop('disabled', true).text('Processing');
    const confirmed = confirm((`Estimated: ${formatCurrencyWithoutDigits(mediaAmount)}` +
        `  &  Release: ${formatCurrencyWithoutDigits(releaseAmount)} ?`));
    if (!confirmed) {
        releaseBtn.prop('disabled', false).text('Submit');
        return;
    }

    fetch('/ads-finance/estimate-item/release', {
        method: 'POST',
        body: fd,
    })
        .then(res => {
            if (!res.ok) {
                throw new Error(`HTTP ${res.status}`);
            }
            return res.json();
        })
            .then(estimate_item => {
                console.log(estimate_item);
                if(estimate_item.status == 'review' && estimate_item.media_release_amount){
                    releaseBtn.addClass('hidden');
                    $(`#estimate_item_status_text_${record_id}_${estimate_item_id}`).text('In Review');
                    $(estimateItemStatus).val('review');
                    $(releaseInput).removeAttr('required')
                        .attr('readonly', true)
                        .attr('type', 'text')
                        .removeClass('rounded')
                        .addClass('rounded-l bg-gray-100')
                        .val(formatCurrencyWithoutDigits(estimate_item.media_release_amount)); // releaseAmount from api response
                    $(`#approval_box_release_media_estimate_item_${record_id}_${estimate_item_id}`).removeClass('hidden');
                    $(`#review_estimate_item_ro_btn_${record_id}_${estimate_item_id}`).removeClass('hidden');
                    $(`#download_estimate_item_ro_btn_${record_id}_${estimate_item_id}`).removeClass('hidden');
                }else{
                    $('input[name="release_amount"]').val('');
                    releaseBtn.prop('disabled', false).text('Submit');
                    alert('Something went wrong. Please try again.');
                }
            })
                .catch(err => {
                    $('input[name="release_amount"]').val('');
                    releaseBtn.prop('disabled', false).text('Submit');
                    console.error('Error :', err);
                    alert('Something went wrong. Please try again.');
                });
}


function approve_release_media_estimate_item(record_id, estimate_item_id){
    const fd = getFormData(`release_form_${record_id}_${estimate_item_id}`);
    if(fd == null) return;
    approveBtn = $(`#approve_release_media_estimate_item_btn_${record_id}_${estimate_item_id}`);
    approveBtn.prop('disabled', true).text('Processing');
    const confirmed = confirm("Are you sure you want to proceed?");
    if (!confirmed) {
        approveBtn.prop('disabled', false).text('Approve');
        return;
    }
    fetch('/ads-finance/estimate-item/release/approval', {
        method: 'POST',
        body: fd,
    })
        .then(res => {
            if (!res.ok) {
                throw new Error(`HTTP ${res.status}`);
            }
            return res.json();
        })
            .then(estimate_item => {
                console.log(estimate_item);
                if(estimate_item.status == 'released' && estimate_item.media_release_amount){
                    $(`#approval_box_release_media_estimate_item_${record_id}_${estimate_item_id}`).addClass('hidden');
                    $(`#estimate_item_status_text_${record_id}_${estimate_item_id}`).text('Released');
                }else{
                    approveBtn.prop('disabled', false).text('Approve');
                    alert('Something went wrong. Please try again.');
                }
            })
                .catch(err => {
                    approveBtn.prop('disabled', false).text('Approve');
                    console.error('Error :', err);
                    alert('Something went wrong. Please try again.');
                });
}

