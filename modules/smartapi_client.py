from SmartApi import SmartConnect

import pyotp
import configparser


class SmartAPIClient:

    def __init__(self):

        cfg = configparser.ConfigParser()

        cfg.read("config.ini")

        self.api_key = cfg["SMARTAPI"]["API_KEY"]

        self.client_code = cfg["SMARTAPI"]["CLIENT_CODE"]

        self.pin = cfg["SMARTAPI"]["PIN"]

        self.totp_secret = cfg["SMARTAPI"]["TOTP_SECRET"]

        self.obj = None

        self.feed_token = None

        self.auth_token = None

    def login(self):

        self.obj = SmartConnect(
            api_key=self.api_key
        )

        data = self.obj.generateSession(
            self.client_code,
            self.pin,
            pyotp.TOTP(
                self.totp_secret
            ).now()
        )

        self.feed_token = self.obj.getfeedToken()

        self.auth_token = data["data"]["jwtToken"]

        return self

    def get_client(self):
        return self.obj