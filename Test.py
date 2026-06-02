import pyotp
import configparser

cfg = configparser.ConfigParser()
cfg.read("config.ini")

secret = cfg["SMARTAPI"]["TOTP_SECRET"]

print("SECRET:", secret)

totp = pyotp.TOTP(secret)

print("CURRENT OTP:", totp.now())
print("CURRENT OTP:", totp.now())
