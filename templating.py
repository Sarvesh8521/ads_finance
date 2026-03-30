from fastapi.templating import Jinja2Templates
from server.settings import TEMPLATE_DIR


templates = Jinja2Templates(directory=TEMPLATE_DIR)


def wrap_60_chars(text, max_len=20):
    words = text.split(" ")
    lines = []
    current = ""

    for word in words:
        while len(word) > max_len:
            lines.append(word[:max_len - 1] + "-")
            word = word[max_len - 1:]

        test = (current + " " + word).strip()

        if len(test) <= max_len:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return "<div>" + "</div><div>".join(lines) + "</div>"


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
            return f"₹ {formatted_integer}"
        else:
            return f"₹ {formatted_integer}.{decimal_part}"
    except (ValueError, TypeError):
        return num


templates.env.filters["wrap_60"] = wrap_60_chars
templates.env.filters['lac_format'] = lac_format
