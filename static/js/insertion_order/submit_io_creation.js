async function on_insertion_order_create_submit(event){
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