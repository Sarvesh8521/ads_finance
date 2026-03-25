def break_long_word(c, word, max_width, font_name, font_size):
    parts = []
    current = ""

    for char in word:
        test = current + char

        if c.stringWidth(test + "-", font_name, font_size) <= max_width:
            current = test
        else:
            parts.append(current + "-")
            current = char

    if current:
        parts.append(current)

    return parts


def wrap_text_lines(c, lines, max_width, font_name="Helvetica-Bold", font_size=9):
    wrapped_lines = []

    for line in lines:
        if not line.strip():
            wrapped_lines.append("")  # keep blank line
            continue

        words = line.split(" ")

        current_line = ""

        for word in words:
            test_line = (current_line + " " + word).strip()

            if c.stringWidth(test_line, font_name, font_size) <= max_width:
                current_line = test_line
            else:
                # push current line
                if current_line:
                    wrapped_lines.append(current_line)

                # now check if single word itself too big
                if c.stringWidth(word, font_name, font_size) <= max_width:
                    current_line = word
                else:
                    # 🔥 rare case: break long word with dash
                    split_word = break_long_word(c, word, max_width, font_name, font_size)
                    wrapped_lines.extend(split_word[:-1])
                    current_line = split_word[-1]

        if current_line:
            wrapped_lines.append(current_line)

    return wrapped_lines