"""Synthetic workflow rules for Hotel Room Allocation."""
SPEC = {
  "title": "Hotel Room Allocation",
  "summary": "Practice avoiding overlapping stays on an invented property. No guest identities, payment, or booking platform.",
  "fields": [
    [
      "room",
      "Demo room identifier",
      "text"
    ],
    [
      "ready",
      "First sellable day",
      "date"
    ]
  ],
  "action": "Allocate or release a stay",
  "change": [
    [
      "mode",
      "Action",
      "select",
      [
        "allocate",
        "release"
      ]
    ],
    [
      "arrival",
      "Arrival",
      "date"
    ],
    [
      "departure",
      "Departure",
      "date"
    ],
    [
      "reference",
      "Synthetic stay reference",
      "text"
    ]
  ]
}
DEMO = {"room":"ROOM-STAGE-25","ready":"2030-01-01"}
STEP = {"mode":"allocate","arrival":"2030-02-03","departure":"2030-02-06","reference":"DEMO-STAY"}
FAIL = {"mode":"allocate","arrival":"2030-02-14","departure":"2030-02-10","reference":"DEMO-BAD"}

def initialize(data, records):
    if any(x["room"].casefold() == data["room"].casefold() for x in records):
        raise Policy("Room identifiers must be unique")
    return {**data, "allocations": {}}

def transition(data, record, records):
    begin, end, key = data["arrival"], data["departure"], data["reference"]
    if begin < record["ready"] or end <= begin:
        raise Policy("Stay must begin on or after room readiness and depart after arrival")
    allocations = record["allocations"].copy()
    if data["mode"] == "allocate":
        if key in allocations or any(begin < right and left < end for left, right in allocations.values()):
            raise Policy("Reference is in use or stay overlaps an existing allocation")
        allocations[key] = [begin, end]
    else:
        if allocations.get(key) != [begin, end]:
            raise Policy("Release must match both dates and the reservation reference")
        del allocations[key]
    return {**record, "allocations": allocations}

def decorate(record):
    return record
