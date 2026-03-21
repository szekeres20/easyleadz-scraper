import asyncio
import csv
from playwright.async_api import async_playwright

URL = "https://www.easyleadz.com/lists/List-of-Staffing-Companies-in-USA"
OUTPUT = "results.csv"


def in_11_50_range(headcount: str) -> bool:
    """Return True only if headcount is exactly the 11-50 bucket."""
    cleaned = headcount.strip().lower().replace(",", "").replace(" ", "")
    # Accept "11-50", "11–50", "11 - 50"
    if cleaned in ("11-50", "11–50"):
        return True
    # Accept numeric ranges like "11" to "50"
    if "-" in cleaned or "–" in cleaned:
        sep = "-" if "-" in cleaned else "–"
        parts = cleaned.split(sep)
        try:
            lo, hi = int(parts[0]), int(parts[1])
            return lo >= 11 and hi <= 50
        except ValueError:
            return False
    return False


async def run_scraper(progress_callback=None, max_results=None):
    results = []

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=True)
        page = await browser.new_page(
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/121.0.0.0 Safari/537.36"
            )
        )

        if progress_callback:
            progress_callback("Opening EasyLeadz…")

        await page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        await page.wait_for_timeout(3000)

        page_num = 1

        while True:
            if progress_callback:
                progress_callback(f"Scraping page {page_num}…")

            await page.wait_for_timeout(1500)
            html = await page.content()

            # ── Try table rows ──────────────────────────────────────────────
            rows = await page.locator("table tbody tr").all()

            if rows:
                for row in rows:
                    cells = await row.locator("td").all()
                    if len(cells) < 4:
                        continue
                    try:
                        name        = (await cells[0].inner_text()).strip()
                        # domain: prefer <a href>, fall back to text
                        try:
                            domain = (await cells[1].locator("a").first.get_attribute("href") or "").strip()
                        except Exception:
                            domain = (await cells[1].inner_text()).strip()
                        description = (await cells[2].inner_text()).strip()
                        headcount   = (await cells[3].inner_text()).strip()

                        if name and in_11_50_range(headcount):
                            results.append({
                                "company_name":        name,
                                "company_domain":      domain,
                                "company_description": description,
                                "company_headcount":   headcount,
                            })
                            if max_results and len(results) >= max_results:
                                await browser.close()
                                return results
                    except Exception:
                        continue

            else:
                # ── Fallback: generic card / list-item layout ──────────────
                cards = await page.locator(
                    "[class*='company'], [class*='card'], [class*='item'], [class*='row']"
                ).all()
                for card in cards:
                    try:
                        name = (await card.locator("h2,h3,[class*='name'],[class*='title']").first.inner_text()).strip()
                    except Exception:
                        continue
                    try:
                        domain = (await card.locator("a[href*='.']").first.get_attribute("href") or "").strip()
                    except Exception:
                        domain = ""
                    try:
                        description = (await card.locator("p,[class*='desc']").first.inner_text()).strip()
                    except Exception:
                        description = ""
                    try:
                        headcount = (await card.locator(
                            "[class*='employee'],[class*='size'],[class*='headcount'],[class*='count']"
                        ).first.inner_text()).strip()
                    except Exception:
                        headcount = ""

                    if name and in_11_50_range(headcount):
                        results.append({
                            "company_name":        name,
                            "company_domain":      domain,
                            "company_description": description,
                            "company_headcount":   headcount,
                        })
                        if max_results and len(results) >= max_results:
                            await browser.close()
                            return results

            # ── Pagination ─────────────────────────────────────────────────
            try:
                nxt = page.locator(
                    "a:has-text('Next'), button:has-text('Next'), "
                    "[aria-label='Next page'], .next > a, [rel='next']"
                ).first
                visible = await nxt.is_visible()
                if not visible:
                    break
                disabled = await nxt.get_attribute("disabled")
                aria_dis = await nxt.get_attribute("aria-disabled")
                if disabled is not None or aria_dis == "true":
                    break
                await nxt.click()
                page_num += 1
            except Exception:
                break

        await browser.close()

    return results


def save_csv(data: list, path: str = OUTPUT):
    fields = ["company_name", "company_domain", "company_description", "company_headcount"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(data)


# ── Run standalone from terminal ────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting scraper…")
    data = asyncio.run(run_scraper(progress_callback=print))
    save_csv(data)
    print(f"\nDone! {len(data)} companies saved to {OUTPUT}")
