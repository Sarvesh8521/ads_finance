let advertiserSelectObj = $('#advertiser-select');


function loadAdvertiserOptions(){
    fetch('/ads-finance/api/advertisers')
        .then(res => {
            if (res.ok) {
                return res.json();
            } else {
                throw new Error(`HTTP error! status: ${res.status}`);
            }
        })
            .then(data => {
                console.log(data);
                advertiserSelectObj.find('option:not(:first)').remove();
                data.forEach(item => {
                    const option = new Option(item.name, item.id, false, false);
                    $(option).data({
                        name: item.name,
                        address: item.address,
                        gstin: item.gstin
                    });
                    advertiserSelectObj.append(option);
                });
                advertiserSelectObj.val('').trigger('change');
            })
                .catch((err) => {
                    console.log("Error fetching advertisers: ");
                    console.log(err);
                });
}


function openAdvertiserModal(name, selectedAdvertiser=null) {
    advertiserSelectObj.select2('close');
    if(selectedAdvertiser){
        $('#modal-advertiser-name').val(selectedAdvertiser.name);
        $('#create-advertiser-form input[name="advertiser_id"]').val(selectedAdvertiser.id);
        $('#create-advertiser-form input[name="advertiser_id"]').prop('required', true);
        $('#create-advertiser-form textarea[name="address"]').val(selectedAdvertiser.address);
        $('#create-advertiser-form input[name="gstin"]').val(selectedAdvertiser.gstin);
        $('#submit-advertiser-modal-btn').text("Modify");
    }else{
        $('#create-advertiser-form input[name="advertiser_id"]').val('-1');
        $('#create-advertiser-form input[name="advertiser_id"]').prop('required', false);
        $('#create-advertiser-form textarea[name="address"]').val('');
        $('#create-advertiser-form input[name="gstin"]').val('');
        $('#modal-advertiser-name').val(name || '');
        $('#submit-advertiser-modal-btn').text("Create");
    }
    document.getElementById('create-advertiser-modal').classList.remove('hidden');
}


function closeAdvertiserModal() {
    document.getElementById('create-advertiser-modal').classList.add('hidden');
    pendingCampaignName = '';
}


$('#advertiser-action-btn').on('click', function () {
    const selectedOption = $('#advertiser-select option:selected');
    const selectedId = selectedOption.val();
    if (!selectedId) {
        openAdvertiserModal('');
    }else{
        const name = selectedOption.data('name');
        const address = selectedOption.data('address');
        const gstin = selectedOption.data('gstin');
        openAdvertiserModal(name, {id:selectedId, name, address, gstin});
    }
});


advertiserSelectObj.on('select2:clear', function () {
    $('#advertiser-action-btn').text("Create");
    advertiserSelectObj.select2('close');
});


advertiserSelectObj.on('select2:open', function () {
    const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
    input.attr('placeholder', 'Type Advertiser Name...');
});


advertiserSelectObj.on('change', function () {
        const advertiserId = $('#advertiser-select').val();
        if(advertiserId && advertiserId !== '-1'){
            $('#advertiser-action-btn').text("Modify");
        }
});


$(document).ready(function () {
    advertiserSelectObj.select2({
        placeholder: "Select or Create Advertiser",
        data: [],
        language: {
            noResults: function () {
                const searchTerm = advertiserSelectObj.data('select2')?.dropdown?.$search?.val() || '';
                if (searchTerm.trim()) {
                    return `<button type="button" onclick="openAdvertiserModal('${searchTerm}')"
                                    class="text-blue-500 hover:underline">+ Create "${searchTerm}"</button>`;
                }
                return "No results found";
            }
        },
        escapeMarkup: function (markup) {
            return markup;
        }
    });
    loadAdvertiserOptions();
});


$('#submit-advertiser-modal-btn').on('click', function () {
    const fd = getFormData('create-advertiser-form');
    if(fd == null) return;

    const advertiserId = $('#create-advertiser-form input[name="advertiser_id"]').val()
    const urlSuffix = (advertiserId && advertiserId !== '-1' ? `modify/${advertiserId}` : `create`);

    fetch(`/ads-finance/advertiser/${urlSuffix}`, {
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
                        address: item.address,
                        gstin: item.gstin
                    });
                    advertiserSelectObj.append(option);
                    advertiserSelectObj.val(item.id).trigger('change');
                }else{
                    const existingOption = advertiserSelectObj.find(`option[value='${item.id}']`);
                    if (existingOption.length > 0) {
                        existingOption.remove();
                        const modifyOption = new Option(item.name, item.id, true, true);
                        $(modifyOption).data({
                            name: item.name,
                            address: item.address,
                            gstin: item.gstin
                        });
                        advertiserSelectObj.append(modifyOption).trigger('change');
                    }
                }
                closeAdvertiserModal();
            })
                .catch(err => {
                    console.error('Error submitting advertiser:', err);
                    alert('Something went wrong. Please try again.');
                });

});
