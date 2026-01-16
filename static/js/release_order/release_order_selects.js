let estimate_data = {};
let vendorSelectObj = $("#vendor_select");
let retainerSelectObj = $("#retainer_select");
let oneTimeSelectObj = $("#one_time_select");
let estimateSelectObj = $("#estimate_select");



function populateVendors(transactionType) {
    vendorSelectObj.empty().append('<option></option>');

    vendor_data.forEach(vendor => {
        const isInternal = vendor.type === 'agency';
        const isMedia = vendor.type === 'media';


        if ((transactionType === 'retainer' || transactionType === 'one_time')
            && (isInternal || isMedia)){
            const option = new Option(vendor.name, vendor.id, false, false);
            vendorSelectObj.append(option);
        }else if(transactionType === 'media' && isMedia){
            const option = new Option(vendor.name, vendor.id, false, false);
            vendorSelectObj.append(option);
        }
    });
    vendorSelectObj.val(null).trigger('change.select2');
}


$(document).ready(function () {
    vendorSelectObj.select2(
    {
        placeholder: "Select Vendor",
        width: '100%'
    }
    );
});


$(document).ready(function () {
    retainerSelectObj.select2(
    {
        placeholder: "Select Retainer Service",
        width: '100%'
    }
    );
});


$(document).ready(function () {
    oneTimeSelectObj.select2(
    {
        placeholder: "Select One Time Payment",
        width: '100%'
    }
    );
});


$(document).ready(function () {
    estimateSelectObj.select2(
    {
        placeholder: "Select Estimate",
    }
    );
    pre_selected_estimate_id = $("#pre_selected_estimate_id").val();
    if(pre_selected_estimate_id){
        estimateSelectObj.val(pre_selected_estimate_id).trigger('change');
    }else{
        console.log("Estimate not pre selected", pre_selected_estimate_id);
    }

});


function update_po_status_box(selectedEstimateId=null){
    if(selectedEstimateId === null){
        selectedEstimateId = Number(estimateSelectObj.val());
    }
    const data = estimate_data[selectedEstimateId]

    $("#po_status_span").text(data.po_status);
    const actionBtn = $("#po_status_action_button");
    populateVendors(data.business_transaction_type);
    if (data.po_status === "uploaded") {
        $('#vendor_select_box').removeClass("hidden");
        const transactions = data.transactions;
        if(data.business_transaction_type == 'retainer'){
            retainerSelectObj.find('option:not(:first)').remove();
            transactions.forEach(transaction => {
                if(transaction.agency_service_name == 'Other'){
                    const option = new Option(transaction.retainer_remark, transaction.id, false, false);
                    retainerSelectObj.append(option);
                }else{
                    const option = new Option(transaction.agency_service_name, transaction.id, false, false);
                    retainerSelectObj.append(option);
                }
            });
            retainerSelectObj.val('').trigger('change');
            $("#retainer_select_box").removeClass("hidden");
        } else if(data.business_transaction_type == 'one_time'){
            oneTimeSelectObj.find('option:not(:first)').remove();
            transactions.forEach(transaction => {
                const option = new Option(transaction.one_time_particular, transaction.id, false, false);
                oneTimeSelectObj.append(option);
            });
            oneTimeSelectObj.val('').trigger('change');
            $("#one_time_select_box").removeClass("hidden");
        }

        actionBtn.removeClass("bg-yellow-500 hover:bg-yellow-600")
                 .addClass("bg-indigo-400 hover:bg-indigo-500");
        actionBtn.text("Download PO");
        actionBtn.attr('target', '_blank');
        actionBtn.attr('rel', 'noopener');
        actionBtn.attr("href", `/purchase-order/download/${ data.id }`);
    } else {
        actionBtn.removeClass("bg-indigo-400 hover:bg-indigo-500")
                 .addClass("bg-yellow-500 hover:bg-yellow-600");
        actionBtn.text("Upload PO");
        actionBtn.removeAttr('target').removeAttr('rel');
        actionBtn.attr("href", `/purchase-order/create/${ data.id }`);
    }
    $("#po_status_box").removeClass("hidden");
}


estimateSelectObj.on('change', function () {
    vendorSelectObj.val(null).trigger('change');
    $("#retainer_select_box").removeClass("hidden").addClass("hidden");
    $("#one_time_select_box").removeClass("hidden").addClass("hidden");
    $('#vendor_select_box').removeClass("hidden").addClass("hidden");
    $(".estimate-info-box-item").removeClass("hidden").addClass("hidden");
    $("#po_status_box").removeClass("hidden").addClass("hidden");
    $("#transaction_id").val(null);
    $("#transaction_type").val(null);
    const estimateId = estimateSelectObj.val();
    if (!estimateId) return;
    if (estimate_data[estimateId]){
        update_po_status_box(estimateId);
        return;
    }

    fetch(`/api/estimate/${estimateId}`)
        .then(res => {
            if (res.ok) {
                return res.json();
            } else {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
        })
            .then(data => {
                const updatedEstimateId = estimateSelectObj.val();
                if(updatedEstimateId == estimateId){
                    estimate_data[estimateId] = data;
                    update_po_status_box();
                }

            })
                .catch((err) => {
                    console.log("Error fetching advertisers: ");
                    console.log(err);
                });
});


function update_estimate_info_box(estimate, vendorId, transaction, third_party_transaction_flag){
    $(".estimate-info-box-item").removeClass("hidden").addClass("hidden");
    const updatedEstimateId = estimateSelectObj.val();
    const updatedVendorId = vendorSelectObj.val();
    if(updatedEstimateId == estimate.id && updatedVendorId == vendorId){
        $("#transaction_id").val(transaction.id);
        $("#transaction_type").val('media');
        $("#vendor_estimate_box").val(transaction.agency_service_name);
        $("#estimate_amount_in_estimate_box").val(formatCurrencyWithoutDigits(estimate.estimate_amount));
        remaining_amount = estimate.estimate_amount - estimate.released_amount;
        $("#remaining_amount").val(remaining_amount);
        $("#remaining_amount_in_estimate_box").val(formatCurrencyWithoutDigits(remaining_amount));
        $(".estimate-info-box-item").removeClass("hidden");
    }else{
        $("#transaction_id").val(null);
        $("#transaction_type").val(null);
    }
}


function update_media_estimate_transaction(estimateId, vendorId){
    if(vendorId == '0'){
        $(".estimate-info-box-item").removeClass("hidden").addClass("hidden");
        $("#noEstimateItemMessage").removeClass("hidden");
        return;
    }
    data = estimate_data[estimateId];
    transactions = data.transactions;
    if(data.po_status == "pending") return;
    let third_party_transaction = null;
    let selected_transaction = null;
    transactions.forEach((transaction) => {
        if(transaction.agency_service_id == vendorId){
            selected_transaction = transaction;
        }
        if(transaction.media_hidden_platform_estimate_flag == 1){
            third_party_transaction = transaction;
        }
    });
    let resolved_transaction = null;
    if(selected_transaction != null){
        update_estimate_info_box(data, vendorId, selected_transaction, 0);
    }else{
        if(third_party_transaction != null){
            update_estimate_info_box(data, vendorId, third_party_transaction, 1);
        }else{
            $(".estimate-info-box-item").removeClass("hidden").addClass("hidden");
            $("#noEstimateItemMessage").removeClass("hidden");
        }
    }
}


vendorSelectObj.on('change', function () {
    $("#noEstimateItemMessage").removeClass("hidden").addClass("hidden");
    const estimateId = estimateSelectObj.val();
    const vendorId = vendorSelectObj.val();
    if (!estimateId || !vendorId) return;
    selectedEstimateData = estimate_data[estimateId];
    if (selectedEstimateData){
        if(selectedEstimateData.business_transaction_type == 'media'){
            $("#transaction_id").val(null);
            $("#transaction_type").val(null);
            update_media_estimate_transaction(estimateId, vendorId);
        }
        return;
    }
});


function update_non_media_estimate_info_box(estimate, transaction, selectObj){
    $(".estimate-info-box-item").removeClass("hidden").addClass("hidden");
    const updatedEstimateId = estimateSelectObj.val();
    const selectedTransactionId = selectObj.val();
    if(updatedEstimateId == estimate.id && selectedTransactionId == transaction.id){
        $("#transaction_id").val(transaction.id);
        $("#transaction_type").val(transaction.type);
        $("#estimate_amount_in_estimate_box").val(
            formatCurrencyWithoutDigits(estimate.estimate_amount));
        remaining_amount = estimate.estimate_amount - estimate.released_amount;
        $("#remaining_amount").val(remaining_amount);
        $("#remaining_amount_in_estimate_box").val(formatCurrencyWithoutDigits(remaining_amount));
        $(".estimate-info-box-item").removeClass("hidden");
        $("#vendor_in_estimate_box").removeClass("hidden").addClass("hidden");
    }else{
        $("#transaction_id").val(null);
        $("#transaction_type").val(null);
    }
}


retainerSelectObj.on('change', function () {
    const estimateId = estimateSelectObj.val();
    const retainerTransactionId = retainerSelectObj.val();
    if (!estimateId || !retainerTransactionId) return;
    $("#transaction_id").val(null);
    $("#transaction_type").val(null);
    selectedEstimateData = estimate_data[estimateId];
    if (selectedEstimateData){
        transactions = selectedEstimateData.transactions;
        let selected_transaction = null;
        transactions.forEach((transaction) => {
            if(transaction.id == retainerTransactionId){
                selected_transaction = transaction;
            }
        });
        if(selected_transaction){
            update_non_media_estimate_info_box(selectedEstimateData, selected_transaction, retainerSelectObj)
        }


    }
});


oneTimeSelectObj.on('change', function () {
    const estimateId = estimateSelectObj.val();
    const retainerTransactionId = oneTimeSelectObj.val();
    if (!estimateId || !retainerTransactionId) return;
    $("#transaction_id").val(null);
    $("#transaction_type").val(null);
    selectedEstimateData = estimate_data[estimateId];
    if (selectedEstimateData){
        transactions = selectedEstimateData.transactions;
        let selected_transaction = null;
        transactions.forEach((transaction) => {
            if(transaction.id == retainerTransactionId){
                selected_transaction = transaction;
            }
        });
        if(selected_transaction){
            update_non_media_estimate_info_box(selectedEstimateData, selected_transaction, oneTimeSelectObj)
        }


    }
});


async function on_release_order_create_submit(event){
    event.preventDefault();
    const form = document.getElementById('io_generation_form');
    if (!form.checkValidity()) {
        form.reportValidity();
        return false;
    }

    const checkedDepartments = $('input[name="approval_departments[]"]:checked')
        .map(function () {
            return this.value;
        })
            .get();
    const checkedDepartmentsLength = checkedDepartments.length;
    if(checkedDepartmentsLength > 1){
        await Swal.fire({
          icon: "error",
          text: "Select only 1 department of approval",
        });
        return false;
    }

    const remainingAmount = $("#remaining_amount").val();
    let releaseAmount = 0;
    const inputs = document.querySelectorAll('input[name="release_amount[]"]');
    inputs.forEach(input => {
        const value = parseFloat(input.value);
        if (!isNaN(value)) {
            releaseAmount = releaseAmount + value;
        }
    });
    if(releaseAmount <= 0){
        await Swal.fire({
          icon: "error",
          text: "Release amount cannot be less than or equal to 0.",
        });
        return false;
    }
    if(releaseAmount > remainingAmount){
        await Swal.fire({
          icon: "error",
          text: `Release amount cannot be greater than ${formatCurrencyWithoutDigits(remainingAmount)}.`,
        });
        return false;
    }
    const result = await Swal.fire({
        icon: "question",
        html: `
            <div style="text-align: left; margin: 0 auto; width: fit-content;">
                <div>Estimate Amount : <b>${formatCurrencyWithoutDigits(remainingAmount)}</b> (unused amount)</div>
                <br>
                <div>Release Amount : <b>${formatCurrencyWithoutDigits(releaseAmount)}</b></div>
                <br>
            </div>
        `,
        showCancelButton: true,
        confirmButtonText: 'Yes, submit it!',
        cancelButtonText: 'Cancel',
    });

    if (result.isConfirmed) {
        form.submit();
    }
    return false;
}





