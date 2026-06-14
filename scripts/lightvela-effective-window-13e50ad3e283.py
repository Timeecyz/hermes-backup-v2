#!/usr/bin/env python3
# lightvela-effective-window
# start_at=2026-06-06T08:05
# end_at=2027-06-07T08:05
import datetime
import json

START_AT = "2026-06-06T08:05"
END_AT = "2027-06-07T08:05"

def parse(value):
    return datetime.datetime.fromisoformat(value) if value else None

now = datetime.datetime.now()
start_at = parse(START_AT)
end_at = parse(END_AT)
wake = True
if start_at is not None and now < start_at:
    wake = False
if end_at is not None and now > end_at:
    wake = False
print(json.dumps({"wakeAgent": wake}))
