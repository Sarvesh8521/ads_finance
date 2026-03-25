import re


def lac_format(num):
    try:
        number = float(num)
        is_integer = number.is_integer()
        integer_part, decimal_part = f"{number:.2f}".split(".")
        last_three = integer_part[-3:]
        rest = integer_part[:-3]
        if rest:
            rest = re.sub(r'(\d)(?=(\d{2})+(?!\d))', r'\1,', rest)
            formatted_integer = f"{rest},{last_three}"
        else:
            formatted_integer = last_three

        if is_integer:
            return f"Rs. {formatted_integer}"
        else:
            return f"Rs. {formatted_integer}.{decimal_part}"
    except (ValueError, TypeError):
        return num