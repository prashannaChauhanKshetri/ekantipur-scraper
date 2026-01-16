import json
from playwright.sync_api import sync_playwright


def scrape_cartoon(page):
    """Scrape cartoon from homepage"""
    try:
        print("Navigating to homepage...")
        page.goto("https://ekantipur.com", wait_until="domcontentloaded")
        
        # Explicit wait for cartoon section
        print("Waiting for cartoon section...")
        try:
            page.wait_for_selector("div.cartoon-section", timeout=10000)
            print("Cartoon section appeared!")
        except Exception as e:
            print(f"Timeout waiting for div.cartoon-section: {e}")
        
        # Add wait time for JavaScript to load
        print("Waiting 3 seconds for page to fully load...")
        page.wait_for_timeout(3000)
        
        # Scroll to trigger lazy loading
        print("Scrolling to trigger lazy loading...")
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        page.wait_for_timeout(1000)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_load_state("domcontentloaded")
        
        # # Take screenshot for debugging
        # print("Taking screenshot: homepage_debug.png")
        # page.screenshot(path="homepage_debug.png")
        
        # Check if cartoon section exists
        cartoon_section = page.query_selector("div.cartoon-section")
        print(f"Cartoon section found: {cartoon_section is not None}")
        
        # Print HTML of cartoon section if found
        if cartoon_section:
            print("Cartoon section HTML:")
            print(cartoon_section.inner_html()[:500])  # First 500 chars
        else:
            print("Cartoon section NOT FOUND")
        
        # Try waiting for specific elements with timeout
        print("Waiting for cartoon image...")
        try:
            page.wait_for_selector("div.cartoon-img img", timeout=10000)
            print("Cartoon image selector found!")
        except Exception as e:
            print(f"Timeout waiting for div.cartoon-img img: {e}")
        
        # Try alternative selectors
        print("\nTrying alternative selectors...")
        
        # Try div.cartoon-img directly (without parent)
        cartoon_img_container = page.query_selector("div.cartoon-img")
        print(f"div.cartoon-img found: {cartoon_img_container is not None}")
        if cartoon_img_container:
            img_in_container = cartoon_img_container.query_selector("img")
            print(f"  img inside div.cartoon-img found: {img_in_container is not None}")
        
        # Try p.cartoon-caption directly
        caption_direct = page.query_selector("p.cartoon-caption")
        print(f"p.cartoon-caption found: {caption_direct is not None}")
        if caption_direct:
            print(f"  Caption text: {caption_direct.text_content()}")
        
        # Check for iframes
        iframes = page.query_selector_all("iframe")
        print(f"Found {len(iframes)} iframes on the page")
        
        # Extract image - try multiple selectors
        cartoon_img = None
        image_url = None
        
        # Try primary selector
        cartoon_img = page.query_selector("div.cartoon-img img")
        if cartoon_img:
            image_url = cartoon_img.get_attribute("src")
            print(f"Image found via div.cartoon-img img: {image_url}")
        else:
            # Try alternative: just div.cartoon-img and then img
            cartoon_img_container = page.query_selector("div.cartoon-img")
            if cartoon_img_container:
                cartoon_img = cartoon_img_container.query_selector("img")
                if cartoon_img:
                    image_url = cartoon_img.get_attribute("src")
                    print(f"Image found via alternative selector: {image_url}")
        
        # Extract caption and split by " - "
        caption_el = page.query_selector("p.cartoon-caption")
        caption_text = caption_el.text_content() if caption_el else ""
        
        print(f"Caption text extracted: {caption_text}")
        
        # Split caption by " - " to get title and author
        if caption_text and " - " in caption_text:
            parts = caption_text.split(" - ", 1)
            title = parts[0].strip()
            author = parts[1].strip() if len(parts) > 1 else None
        else:
            title = caption_text.strip() if caption_text else None
            author = None
        
        print(f"\nExtracted data:")
        print(f"  Title: {title}")
        print(f"  Image URL: {image_url}")
        print(f"  Author: {author}")
        
        return {
            "title": title,
            "image_url": image_url,
            "author": author
        }
    except Exception as e:
        print(f"Error scraping cartoon: {e}")
        import traceback
        traceback.print_exc()
        return {
            "title": None,
            "image_url": None,
            "author": None
        }


def scrape_entertainment(page):
    """Scrape entertainment news from /entertainment page"""
    try:
        print("Navigating to entertainment page...")
        page.goto("https://ekantipur.com/entertainment", wait_until="networkidle")
        
        print("Waiting for articles...")
        page.wait_for_selector("article.normal")
        
        # Get first 5 articles
        articles = page.query_selector_all("article.normal")[:5]
        print(f"Found {len(articles)} articles")
        
        entertainment_news = []
        
        for i, article in enumerate(articles, 1):
            try:
                print(f"Processing article {i}...")
                
                # Extract title
                title_el = article.query_selector("h2 a")
                title = title_el.text_content().strip() if title_el else None
                
                # Extract image
                image_el = article.query_selector("div.image img")
                image_url = image_el.get_attribute("src") if image_el else None
                
                # Extract author (handle missing element safely)
                author_el = article.query_selector("div.author a")
                author = author_el.text_content().strip() if author_el else None
                
                # Category is hardcoded
                category = "मनोरञ्जन"
                
                entertainment_news.append({
                    "title": title,
                    "image_url": image_url,
                    "category": category,
                    "author": author
                })
                
            except Exception as e:
                print(f"Error processing article {i}: {e}")
                continue
        
        return entertainment_news
        
    except Exception as e:
        print(f"Error scraping entertainment news: {e}")
        return []


def main():
    """Main function to run the scraper"""
    try:
        with sync_playwright() as p:
            print("Launching browser...")
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            # Scrape cartoon from homepage
            cartoon_data = scrape_cartoon(page)
            
            # Scrape entertainment news
            entertainment_data = scrape_entertainment(page)
            
            # Prepare output structure
            output = {
                "entertainment_news": entertainment_data,
                "cartoon_of_the_day": cartoon_data
            }
            
            # Save to output.json
            print("Saving to output.json...")
            with open("output.json", "w", encoding="utf-8") as f:
                json.dump(output, f, ensure_ascii=False, indent=2)
            
            print("Scraping completed successfully!")
            print(f"Found {len(entertainment_data)} entertainment articles")
            
            browser.close()
            
    except Exception as e:
        print(f"Fatal error: {e}")
        raise


if __name__ == "__main__":
    main()
