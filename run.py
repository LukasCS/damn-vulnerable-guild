"""Start the guild site on this computer only.

    python run.py vulnerable 5000
    python run.py fixed 5001

The address is always 127.0.0.1, so only programs on this computer can
reach it. There is no option to change that on purpose.
"""
import sys

from guild.app import create_app

HOST = "127.0.0.1"


def main(argv):
    mode = argv[1] if len(argv) > 1 else "vulnerable"
    port = int(argv[2]) if len(argv) > 2 else 5000
    app = create_app(mode)
    print(f"Damn Vulnerable Guild ({mode}) on http://{HOST}:{port}/", flush=True)
    app.run(host=HOST, port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    main(sys.argv)
