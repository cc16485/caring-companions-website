#!/usr/bin/env python3
"""Builds the phone contact cards caregivers save from mo-care.com/save-our-number.

Writes three files into contacts/:
  caring-companions-office.vcf   the office line, with what to call about and when
  axiscare-open-shift-alerts.vcf the number AxisCare open-shift texts come from
  caring-companions-both.vcf     both cards in one file (iPhone offers "Add All")

Run from the repo root:  python3 tools/build-contact-cards.py
Edit the wording below, run it again, and commit the .vcf files with it.
"""
import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "contacts"
PHOTO = ROOT / "assets" / "contact-office-logo.jpg"

OFFICE_NOTE = """CALL 417-234-8494 ANY TIME, DAY OR NIGHT, 7 days a week, weekends and holidays too, if:
- you are running late
- you can't work or can't finish a shift (call-off)
- a client falls, gets hurt, or something is wrong
- there is an emergency (call 911 first, then call us)
Don't wait for office hours. If no one picks up, leave a voicemail and keep trying.

Questions that can wait (schedule requests, availability, pay, paperwork): please call or text during office hours, Monday to Friday, 8:00 AM to 5:00 PM Central.

Clock in and out: AxisCare app, server number 16485. Help: mo-care.com/clock-in
Pay stubs and W-2: Viventium app. Payday is every Friday.
Everything for caregivers: mo-care.com/employee-resources"""

AXIS_NOTE = """Open shift alerts from AxisCare for Caring Companions. This number only sends texts. Replies here don't reach anyone.

To pick up a shift: open the AxisCare app and look at Open Visits, or call the office at 417-234-8494. Alert emails come from alerts@axiscare.com.

AxisCare app login: server number 16485, plus the username and password the office gave you. Forgot it? Call or text 417-234-8494.
Clock-in help: mo-care.com/clock-in"""


def esc(text):
    return (text.replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    """vCard lines are folded at 75 bytes; continuation lines start with a space."""
    data = line.encode("utf-8")
    parts, first = [], True
    while data:
        size = 75 if first else 74
        cut = min(size, len(data))
        while cut < len(data) and (data[cut] & 0xC0) == 0x80:
            cut -= 1  # never split a UTF-8 character
        parts.append(("" if first else " ") + data[:cut].decode("utf-8"))
        data, first = data[cut:], False
    return "\r\n".join(parts)


def card(lines):
    body = ["BEGIN:VCARD", "VERSION:3.0", *lines, "END:VCARD"]
    return "\r\n".join(fold(l) for l in body) + "\r\n"


photo = base64.b64encode(PHOTO.read_bytes()).decode("ascii")

office = card([
    "N:;Caring Companions Office;;;",
    "FN:Caring Companions Office",
    "ORG:Caring Companions In-Home Senior Care",
    "TITLE:Call any time: call-offs\\, running late\\, emergencies",
    "TEL;type=WORK;type=VOICE;type=pref:+1 (417) 234-8494",
    "EMAIL;type=WORK;type=INTERNET:office@mo-care.com",
    "item1.URL:https://mo-care.com/employee-resources",
    "item1.X-ABLabel:Employee resources",
    "item2.URL:https://mo-care.com/clock-in",
    "item2.X-ABLabel:Clock-in help",
    "ADR;type=WORK:;;1331 N Stewart Ave Ste B;Springfield;MO;65802;United States",
    "NOTE:" + esc(OFFICE_NOTE),
    "PHOTO;ENCODING=b;TYPE=JPEG:" + photo,
])

axis = card([
    "N:;AxisCare Open Shift Alerts;;;",
    "FN:AxisCare Open Shift Alerts",
    "ORG:Caring Companions In-Home Senior Care",
    "TITLE:Texts only. To answer\\, call 417-234-8494",
    "TEL;type=OTHER:+1 (855) 709-6441",
    "EMAIL;type=OTHER;type=INTERNET:alerts@axiscare.com",
    "item1.URL:https://mo-care.com/clock-in",
    "item1.X-ABLabel:Clock-in help",
    "NOTE:" + esc(AXIS_NOTE),
])

OUT.mkdir(exist_ok=True)
for name, text in {
    "caring-companions-office.vcf": office,
    "axiscare-open-shift-alerts.vcf": axis,
    "caring-companions-both.vcf": office + axis,
}.items():
    (OUT / name).write_bytes(text.encode("utf-8"))
    print("wrote contacts/" + name, len(text), "bytes")
