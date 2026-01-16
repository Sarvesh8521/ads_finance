function showEstimateCannotBeEdited(estimate_number){
    Swal.fire({
        icon: "info",
        html: `${estimate_number} cannot be edited as purchase order is uploaded`,
    });
}