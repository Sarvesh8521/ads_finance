function loadselectOptions(selectObj, selectData){
    selectData.forEach(item => {
        const option = new Option(item.name, item.id, false, false);
        $(option).data({
            name: item.name,
        });
        selectObj.append(option);
    });
    selectObj.val('').trigger('change');
}


function init_select2(selectObj, selectData, selectPlaceholder, searchPlaceholder, platform_index){
    selectObj.select2({
        placeholder: selectPlaceholder,
        data: [],
        width: '100%',
        escapeMarkup: function (markup) {
            return markup;
        }
    });

    loadselectOptions(selectObj, selectData);
    const selectedId = selectData[platform_index]?.id;
    selectObj.val(selectedId).trigger('change'); // Set selected value after loading
    selectObj.on('select2:open', function () {
        const input = $(this).data('select2').dropdown.$search || $('.select2-search__field');
        input.attr('placeholder', searchPlaceholder);
    });
}

