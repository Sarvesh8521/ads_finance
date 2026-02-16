async function on_ro_wo_io_create_submit(event){
    event.preventDefault();
    const form = document.getElementById('ro_wo_io_generation_form');
    if (!form.checkValidity()) {
        form.reportValidity();
        return false;
    }

    selected_estimate_id = $('#estimate_select').val();
    if (localStorage.getItem(`viewed_purchase-order_download_${selected_estimate_id}`) !== "1") {
        await Swal.fire({
            icon: "info",
            text: "Please open and review the Purchase Order PDF before approving.",
        });

        footer = `<a href="/purchase-order/download/${selected_estimate_id}"
                   target="_blank" rel="noopener"
                   onclick="mark_po_as_viewed()"
                   class="bg-indigo-500 text-white font-medium px-5 py-3 rounded hover:bg-indigo-600
                   transition">
                    Check Purchase Order Pdf Here
                </a>`;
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