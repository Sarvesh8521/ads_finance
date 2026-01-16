function loadPublisherOptions(publisherSelectObj){
    publisherSelectObj.find('option:not(:first)').remove();
    publisher_data.forEach(item => {
        const option = new Option(item.name, item.id, false, false);
        $(option).data({
            name: item.name,
            address: item.address,
            gstin: item.gstin
        });
        publisherSelectObj.append(option);
    });
    publisherSelectObj.val('').trigger('change');
}


function init_publisher_select(publisherSelectObj){
    publisherSelectObj.select2({
        placeholder: "Select Platform",
        data: [],
        escapeMarkup: function (markup) {
            return markup;
        }
    });
    loadPublisherOptions(publisherSelectObj);
    publisherSelectObj.on('select2:open', function () {
        const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
        input.attr('placeholder', 'Type Publisher Name...');
    });
}


$(document).ready(function () {
    let publisherSelectObj = $('#publisher_id_0');
    init_publisher_select(publisherSelectObj);


});

