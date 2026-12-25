"""Open the public dashboard and check that a new visitor can see results."""

import argparse
from time import monotonic

from playwright.sync_api import Error, Page, sync_playwright


APP_URL = "https://kvasir-medical-ir-rifkyrofiq.streamlit.app/"
WAKE_LABEL = "Yes, get this app back up!"


def wait_for_gallery(page: Page, timeout_seconds: int = 180) -> bool:
    """Use the public wake control once if Community Cloud shows it."""
    deadline = monotonic() + timeout_seconds
    wake_requested = False

    while monotonic() < deadline:
        for frame in page.frames:
            try:
                gallery = frame.get_by_role("heading", name="Ranked gallery", exact=True)
                first_result = frame.get_by_role("button", name="Compare #01")
                if gallery.is_visible() and first_result.is_visible():
                    return wake_requested

                wake = frame.get_by_role("button", name=WAKE_LABEL, exact=True)
                if not wake_requested and wake.is_visible():
                    wake.click(timeout=3_000)
                    print("Requested wake-up using Streamlit's public button.", flush=True)
                    wake_requested = True
            except Error:
                if page.is_closed():
                    raise
                # Streamlit may replace the app frame while it starts.

        page.wait_for_timeout(1_000)

    raise RuntimeError(f"The ranked gallery did not appear within {timeout_seconds} seconds.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser-channel", default=None, help="Use an installed browser, e.g. chrome.")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=args.browser_channel)
        page = browser.new_page()
        page.goto(APP_URL, wait_until="domcontentloaded", timeout=30_000)
        woke_app = wait_for_gallery(page)
        browser.close()

    print("Ranked gallery loaded after wake-up." if woke_app else "Ranked gallery was already available.")


if __name__ == "__main__":
    main()
