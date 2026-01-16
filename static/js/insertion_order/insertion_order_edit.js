async function on_io_edit_btn_clicked(event){
    event.preventDefault();
    const form = document.getElementById('release_order_edit_form');
    if (!form.checkValidity()) {
        form.reportValidity();
        return false;
    }

    const estimateMediaAmount = Number($("#estimate_media_amount").val());
    let remainingAmount = Number($("#remaining_amount").val());
    const existingReleaseAmount = Number($("#existing_release_amount").val());
    console.log(estimateMediaAmount, remainingAmount, existingReleaseAmount);
    let releaseAmount = 0;
    const inputs = document.querySelectorAll('input[name="release_amount[]"]');
    inputs.forEach(input => {
        const value = parseFloat(input.value);
        if (!isNaN(value)) {
            releaseAmount = releaseAmount + value;
        }
    });
    remainingAmount = remainingAmount + existingReleaseAmount;
    if(remainingAmount > estimateMediaAmount){
        await Swal.fire({
            icon: "error",
            text: `Something is not right... Please refresh the page`,
        });
        return false;
    }

    if(releaseAmount > remainingAmount){
        await Swal.fire({
            icon: "error",
            text: `Budget cannot be greater than ${formatCurrencyWithoutDigits(remainingAmount)}`,
        });
        return false;
    }

    const result = await Swal.fire({
        icon: "question",
        html: `
            <div style="text-align: left; margin: 0 auto; width: fit-content;">
                <div>Previous Budget Amount : <b>${formatCurrencyWithoutDigits(existingReleaseAmount)}</b></div>
                <br>
                <div>New Budget Amount : <b>${formatCurrencyWithoutDigits(releaseAmount)}</b></div>
                <br>
            </div>
        `,
        showCancelButton: true,
        confirmButtonText: 'Yes, submit it!',
        cancelButtonText: 'Cancel',
    });

    if (result.isConfirmed) {
        form.submit();
        return true;
    }
    return false;
}