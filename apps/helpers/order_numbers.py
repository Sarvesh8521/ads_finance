from apps.helpers.date_utils import get_financial_year


def get_order_number_txt(order_type, order_number, order_date):
    financial_year_txt = get_financial_year(order_date)
    if order_type == 'estimate':
        return f"ADS/EST/{financial_year_txt}/{order_number:04d}"
    elif order_type == 'insertion_order':
        return f"ADS/IO/{financial_year_txt}/{order_number:04d}"
    elif order_type == 'release_order':
        return f"ADS/RO/{financial_year_txt}/{order_number:04d}"
    else:
        raise NotImplementedError
