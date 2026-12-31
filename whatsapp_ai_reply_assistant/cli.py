import argparse
import sys

from .api import APIError, draft_reply, send_whatsapp_message


def build_parser():
    parser = argparse.ArgumentParser(
        prog="whatsapp-ai-reply-assistant",
        description="Draft WhatsApp replies with Mistral AI and send approved drafts through Meta Cloud API.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    draft_parser = subparsers.add_parser("draft", help="Generate a reply draft without sending")
    draft_parser.add_argument("message", help="Incoming WhatsApp message")
    draft_parser.add_argument("--model", help="Override the MISTRAL_MODEL environment variable")

    send_parser = subparsers.add_parser("send", help="Send an approved draft through Meta Cloud API")
    send_parser.add_argument("--to", required=True, help="Recipient in international digits-only format")
    send_parser.add_argument("--message", required=True, help="Exact reviewed draft to send")
    send_parser.add_argument(
        "--confirm",
        action="store_true",
        help="Confirm sending this exact message and recipient",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "draft":
            print(draft_reply(args.message, model=args.model))
            return 0
        if not args.confirm:
            print("Refusing to send without --confirm.", file=sys.stderr)
            return 2
        message_id = send_whatsapp_message(args.to, args.message)
        print(f"Sent WhatsApp message {message_id}")
        return 0
    except (APIError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
