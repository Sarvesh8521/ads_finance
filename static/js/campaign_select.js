const campaignSelectObj = $('#campaign-select');


function loadCampaignOptions(selectedAdvertiserId=null){
    urlSuffix = selectedAdvertiserId ? `/${selectedAdvertiserId}` : "";
    fetch(`/ads-finance/api/campaigns${urlSuffix}`)
        .then( res => {
            if (res.ok) {
                return res.json();
            } else {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
        })
            .then(data => {
                campaignSelectObj.find('option:not(:first)').remove();
                data.forEach(item => {
                    const option = new Option(item.name, item.id, false, false);
                    $(option).data({
                        name: item.name,
                        brand_name: item.brand_name,
                        start_date: item.start_date,
                        end_date: item.end_date
                    });
                    campaignSelectObj.append(option);
                });
                campaignSelectObj.val('').trigger('change');
            })
                .catch((err) => {
                    console.log("Error fetching campaigns: ");
                    console.log(err);
                });
}


function openCampaignModal(name, selectedCampaign=null) {
    campaignSelectObj.select2('close');

    const selectedAdvertiserOption = $('#advertiser-select option:selected');
    const selectedAdvertiserId = selectedAdvertiserOption.val();
    if(!selectedAdvertiserId){alert("Select Advertiser First"); return;}
    $('#create-campaign-form input[name="advertiser_id"]').val(selectedAdvertiserId);
    $('#create-campaign-form input[name="advertiser_name"]').val(selectedAdvertiserOption.data("name"));

    if(selectedCampaign){
        console.log(selectedCampaign);
        $('#modal-campaign-name').val(selectedCampaign.name);
        $('#create-campaign-form input[name="campaign_id"]').val(selectedCampaign.id);
        $('#create-campaign-form input[name="campaign_id"]').prop('required', true);
        $('#create-campaign-form input[name="name"]').val(selectedCampaign.name);
        $('#create-campaign-form input[name="brand_name"]').val(selectedCampaign.brand_name);
        $('#create-campaign-form input[name="start_date"]').val(formatDateForInput(selectedCampaign.start_date));
        $('#create-campaign-form input[name="end_date"]').val(formatDateForInput(selectedCampaign.end_date));
        $('#submit-campaign-modal-btn').text("Modify");
    }else{
        $('#create-campaign-form input[name="campaign_id"]').val('-1');
        $('#create-campaign-form input[name="campaign_id"]').prop('required', false);
        $('#modal-campaign-name').val(name || '');
        $('#create-campaign-form input[name="brand_name"]').val('');
        $('#create-campaign-form input[name="start_date"]').val('');
        $('#create-campaign-form input[name="end_date"]').val('');
        $('#submit-campaign-modal-btn').text("Create");
    }
    document.getElementById('create-campaign-modal').classList.remove('hidden');
}


function closeCampaignModal() {
    document.getElementById('create-campaign-modal').classList.add('hidden');
    pendingCampaignName = '';
}


$('#campaign-action-btn').on('click', function () {
    const selectedOption = $('#campaign-select option:selected');
    const selectedId = selectedOption.val();
    if (!selectedId) {
        openCampaignModal('');
    }else{
        const name = selectedOption.data('name');
        const brand_name = selectedOption.data('brand_name');
        const start_date = selectedOption.data('start_date');
        const end_date = selectedOption.data('end_date');
        openCampaignModal(name, {id:selectedId, name, brand_name, start_date, end_date, });
    }
});


campaignSelectObj.on('select2:clear', function () {
    $('#campaign-action-btn').text("Create");
    campaignSelectObj.select2('close');
});


campaignSelectObj.on('select2:open', function () {
    const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
    input.attr('placeholder', 'Type Campaign Name...');
});


campaignSelectObj.on('change', function () {
    const campaignId = campaignSelectObj.val();
    if (!campaignId) return;
    $('#campaign-action-btn').text("Modify");
});


$('#advertiser-select').on('change', function () {
    const advertiserId = $('#advertiser-select').val();
    if (advertiserId && advertiserId !== '-1'){
        console.log("Load Campaigns");
        loadCampaignOptions(advertiserId);
    }
});


$(document).ready(function () {
    campaignSelectObj.select2({
        allowClear: true,
        placeholder: "Select or Create Campaign",
        data: [],
        language: {
            noResults: function () {
                const advertiserId = $('#advertiser-select').val();
                const searchTerm = campaignSelectObj.data('select2')?.dropdown?.$search?.val() || '';
                if (searchTerm.trim() && advertiserId) {
                    return `<button type="button" onclick="openCampaignModal('${searchTerm}')"
                                    class="text-blue-500 hover:underline">+ Create "${searchTerm}"</button>`;
                }
                if(advertiserId) {return "No results found"}
                else {return "Select Advertiser First";}

            }
        },
        escapeMarkup: function (markup) {
            return markup;
        }
    });
    loadCampaignOptions();
});


$('#submit-campaign-modal-btn').on('click', function () {
    const fd = getFormData('create-campaign-form');
    if(fd == null) return;
    const campaignId = $('#create-campaign-form input[name="campaign_id"]').val()
    const urlSuffix = (campaignId && campaignId !== '-1' ? `modify/${campaignId}` : `create`);

    fetch(`/ads-finance/campaign/${urlSuffix}`, {
        method: 'POST',
        body: fd,
    })
        .then(res => {
            if (!res.ok) {
                throw new Error(`HTTP ${res.status}`);
            }
            return res.json();
        })
            .then(item => {
                if (urlSuffix == `create`){
                    const option = new Option(item.name, item.id, false, false);
                    $(option).data({
                        name: item.name,
                        brand_name: item.brand_name,
                        start_date: item.start_date,
                        end_date: item.end_date,
                    });
                    campaignSelectObj.append(option);
                    campaignSelectObj.val(item.id).trigger('change');
                }else{
                    const existingOption = campaignSelectObj.find(`option[value='${item.id}']`);
                    if (existingOption.length > 0) {
                        existingOption.remove();
                        const modifyOption = new Option(item.name, item.id, true, true);
                        $(modifyOption).data({
                            name: item.name,
                            brand_name: item.brand_name,
                            start_date: item.start_date,
                            end_date: item.end_date,
                        });
                        campaignSelectObj.append(modifyOption).trigger('change');
                    }
                }
                closeCampaignModal();
            })
                .catch(err => {
                    console.error('Error submitting campaign:', err);
                    alert('Something went wrong. Please try again.');
                });

});
