from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FAQEntry:
    intent: str
    domain: str
    examples: tuple[str, ...]
    answer: str


DEFAULT_FAQ_DATA: tuple[FAQEntry, ...] = (
    FAQEntry(
        intent="order_status",
        domain="ecommerce",
        examples=(
            "Where is my order?",
            "Can you track my package?",
            "I want to check delivery status for my order",
            "Has my parcel shipped yet?",
        ),
        answer="Share your order ID and I can help check the latest status or tracking steps.",
    ),
    FAQEntry(
        intent="refund_policy",
        domain="ecommerce",
        examples=(
            "What is your refund policy?",
            "How do I get a refund?",
            "Can I return a damaged item?",
            "I need money back for my purchase",
        ),
        answer="Refunds are usually processed after return verification. Share the order number and reason for the request.",
    ),
    FAQEntry(
        intent="delivery_time",
        domain="ecommerce",
        examples=(
            "How long does delivery take?",
            "When will my parcel arrive?",
            "What are the shipping times?",
            "How many days for delivery?",
        ),
        answer="Delivery time depends on location and shipping method. Typical dispatch updates appear within one business day.",
    ),
    FAQEntry(
        intent="cancel_order",
        domain="ecommerce",
        examples=(
            "Can I cancel my order?",
            "I want to stop my purchase",
            "Please cancel the order before shipping",
            "How do I cancel an item?",
        ),
        answer="If the order has not shipped yet, I can help with cancellation steps. Please share the order ID.",
    ),
    FAQEntry(
        intent="payment_issue",
        domain="ecommerce",
        examples=(
            "My payment failed",
            "The card was charged twice",
            "I cannot complete checkout",
            "Payment is not going through",
        ),
        answer="Please verify the payment method and retry. If the issue persists, share the last four digits and payment timestamp.",
    ),
    FAQEntry(
        intent="appointment_reschedule",
        domain="healthcare",
        examples=(
            "Can I reschedule my appointment?",
            "I need a new clinic time",
            "How do I change my doctor's visit?",
            "Move my consultation to next week",
        ),
        answer="You can reschedule the appointment by sharing the booking reference and preferred time window.",
    ),
    FAQEntry(
        intent="prescription_refill",
        domain="healthcare",
        examples=(
            "I need a prescription refill",
            "How do I renew my medicine?",
            "Can you refill my prescription?",
            "I am out of my medication",
        ),
        answer="For prescription refills, provide the patient ID or prescription reference so the request can be reviewed.",
    ),
    FAQEntry(
        intent="insurance_claim",
        domain="healthcare",
        examples=(
            "How do I file an insurance claim?",
            "I need help with my health claim",
            "What documents are needed for claim processing?",
            "Can you check my reimbursement?",
        ),
        answer="Claims usually need the policy number, invoice copy, and treatment details. Share those and I can outline the next step.",
    ),
    FAQEntry(
        intent="card_block",
        domain="banking",
        examples=(
            "I lost my debit card",
            "Block my card immediately",
            "My credit card is stolen",
            "Please freeze my bank card",
        ),
        answer="I can guide you through immediate card blocking and account security steps. Please confirm the last four digits.",
    ),
    FAQEntry(
        intent="transfer_status",
        domain="banking",
        examples=(
            "Did my bank transfer go through?",
            "Check the payment transfer status",
            "My wire transfer is pending",
            "When will the money reach the account?",
        ),
        answer="Transfer timing depends on the bank and transfer type. Share the reference number and I can help with the follow-up steps.",
    ),
    FAQEntry(
        intent="account_access",
        domain="banking",
        examples=(
            "I cannot log in to my account",
            "Reset my bank password",
            "My online banking is locked",
            "Help me recover account access",
        ),
        answer="Use the account recovery flow to reset access. If the account remains locked, the verification team can review it.",
    ),
)
