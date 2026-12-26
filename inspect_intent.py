
from backend.services.rag_services import loaded_metadata

keywords = [
    "track",
    "order",
    "subscription",
    "cancel",
    "email",
    "address"
]

all_intents = sorted(
    set(item["intent"] for item in loaded_metadata)
)

print("\nAVAILABLE MATCHING INTENTS")
print("=" * 60)

for keyword in keywords:

    matches = [
        intent for intent in all_intents
        if keyword in intent.lower()
    ]

    print(f"\n{keyword.upper()}:")

    for intent in matches:
        print("-", intent)


print("\n\nRELEVANT DATASET EXAMPLES")
print("=" * 60)

target_intents = [
    "track_order",
    "cancel_subscription",
    "newsletter_subscription",
    "edit_email",
    "change_shipping_address"
]

for target in target_intents:

    examples = [
        item for item in loaded_metadata
        if item["intent"] == target
    ]

    print(f"\nINTENT: {target}")
    print("Total records:", len(examples))

    for item in examples[:3]:
        print("-", item["instruction"])

print("\nALL AVAILABLE INTENTS")
print("=" * 60)

for intent in all_intents:
    print(intent)

target_intents = [
    "track_order",
    "place_order",
    "edit_account",
    "switch_account",
    "newsletter_subscription",
    "cancel_order"
]

for target in target_intents:

    examples = [
        item for item in loaded_metadata
        if item["intent"] == target
    ]

    print("\n" + "=" * 60)
    print("INTENT:", target)
    print("TOTAL RECORDS:", len(examples))
    print("=" * 60)

    for item in examples[:10]:
        print("-", item["instruction"])

for target in ["edit_account", "switch_account"]:

    examples = [
        item for item in loaded_metadata
        if item["intent"] == target
    ]

    print("\n" + "=" * 60)
    print("INTENT:", target)
    print("TOTAL RECORDS:", len(examples))
    print("=" * 60)

    for item in examples[:20]:
        print("-", item["instruction"])

print("\nEMAIL RELATED DATASET EXAMPLES")
print("=" * 60)

email_keywords = [
    "email",
    "e-mail",
    "mail address",
    "email address"
]

count = 0

for item in loaded_metadata:

    instruction = item["instruction"].lower()

    if any(word in instruction for word in email_keywords):

        print("\nIntent:", item["intent"])
        print("Query:", item["instruction"])

        count += 1

        if count >= 30:
            break

print("\nTotal displayed:", count)
