import urllib.parse


class WhatsAppHelper:

    def format_number(self, phone: str):

        """
        Convert phone to WhatsApp format:
        +92 300 1234567 → 923001234567
        """

        if not phone:
            return ""

        digits = ''.join(filter(str.isdigit, phone))

        # Pakistan fix (optional)
        if digits.startswith("0"):
            digits = "92" + digits[1:]

        return digits


    def create_link(self, phone: str, message: str):

        number = self.format_number(phone)

        if not number:
            return None

        encoded_msg = urllib.parse.quote(message)

        return f"https://wa.me/{number}?text={encoded_msg}"