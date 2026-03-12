let estimateSelectObj = $('#estimate-select');


function loadEstimateOptions(){
    fetch('/ads-finance/api/estimates')
        .then(res => {
            if (res.ok) {
                return res.json();
            } else {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
        })
            .then(data => {
                console.log(data);
                estimateSelectObj.find('option:not(:first)').remove();
                data.forEach(item => {
                    const option = new Option(item.estimate_number, item.id, false, false);
                    gst_rate = item.gst_rate/100 || 0;
                    $(option).data({
                        advertiser_name: item.advertiser_name,
                        advertiser_id: item.advertiser_id,
                        campaign_id: item.campaign_id,
                        net_total: item.gross_total + gst_rate*item.gross_total
                    });
                    estimateSelectObj.append(option);
                });
                estimateSelectObj.val('').trigger('change');
            })
                .catch((err) => {
                    console.log("Error fetching estimates: ");
                    console.log(err);
                });
}


estimateSelectObj.on('select2:clear', function () {
    $('#create_release_order_campaign_id').val('');
    document.getElementById('estimateTotal').textContent = '-';
    estimateSelectObj.select2('close');
});


estimateSelectObj.on('select2:open', function () {
    const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
    input.attr('placeholder', 'Type Estimate Name...');
});


estimateSelectObj.on('change', function () {
    const selectedOption = $('#estimate-select option:selected');
    const selectedId = selectedOption.val();
    if (!selectedId) {
        $('#create_release_order_campaign_id').val('');
        document.getElementById('estimateTotal').textContent = '-';
    }else{
        $('#create_release_order_campaign_id').val(selectedOption.data('campaign_id'));
        document.getElementById('estimateTotal').textContent = formatCurrency(selectedOption.data('net_total'));
    }
});


$(document).ready(function () {
    estimateSelectObj.select2({
        allowClear: true,
        placeholder: "Select or Create Estimate",
        data: [],
        language: {
            noResults: function () {
                return "No results found";
            }
        },
        escapeMarkup: function (markup) {
            return markup;
        }
    });
    loadEstimateOptions();
});
