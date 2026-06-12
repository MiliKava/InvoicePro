import re

try:
    # pyrefly: ignore [missing-import]
    from num2words import num2words
    NUM2WORDS_AVAILABLE = True
except ImportError:
    NUM2WORDS_AVAILABLE = False


def sanitize_filename(name):
    return re.sub(r'[^A-Za-z0-9_]+', '_', name.strip())


def is_float(value):
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False


def is_int(value):
    try:
        int(value)
        return True
    except (ValueError, TypeError):
        return False


def amount_to_words(amount):
    if not NUM2WORDS_AVAILABLE:
        return f"Rupees {amount:.2f} Only"

    try:
        rupees = int(amount)
        paise = int(round((amount - rupees) * 100))

        if rupees == 0:
            rupees_words = "Zero"
        else:
            rupees_words = num2words(rupees, lang='en_IN').title()

        result = f"{rupees_words} Rupees"

        if paise > 0:
            paise_words = num2words(paise, lang='en_IN').title()
            result += f" and {paise_words} Paise"

        result += " Only"
        return result

    except Exception:
        return f"Rupees {amount:.2f} Only"
