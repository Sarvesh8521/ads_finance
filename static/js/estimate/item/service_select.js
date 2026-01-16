


function loadServiceOptions(serviceSelectObj){
    serviceSelectObj.find('option:not(:first)').remove();
    service_data.forEach(item => {
        const option = new Option(item.name, item.id, false, false);
        $(option).data({
            name: item.name,
        });
        serviceSelectObj.append(option);
    });
    serviceSelectObj.val('').trigger('change');
}


function init_service_select(serviceSelectObj){
    serviceSelectObj.select2({
        placeholder: "Select Service",
        data: [],
        escapeMarkup: function (markup) {
            return markup;
        }
    });
    loadServiceOptions(serviceSelectObj);
    serviceSelectObj.on('select2:open', function () {
        const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
        input.attr('placeholder', 'Type Service Name...');
    });
}

