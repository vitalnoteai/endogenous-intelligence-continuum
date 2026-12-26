import argparse

from .entries import read
from .totals import totals


def main():
    parser = argparse.ArgumentParser(prog="ledger")
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report", help="totals of every account")
    report.add_argument("file")
    accounts = commands.add_parser("accounts", help="names of all accounts")
    accounts.add_argument("file")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as f:
        entries = read(f.read())
    if args.command == "report":
        for account, total in sorted(totals(entries).items()):
            print(account, f"{total:.2f}")
    else:
        print("\n".join(sorted({e.account for e in entries})))


if __name__ == "__main__":
    main()
