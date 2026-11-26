import json
import re
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests 
from bs4 import BeautifulSoup

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
}

def parse_price_and_currency(raw_text: str) -> tuple[float, str]:
    """
    Extracts the numeric price and currency symbol/code from raw text.
    Examples:
        '£51.77'   -> (51.77, '£')
        '$1,299.00' -> (1299.0, '$')
        '€ 45,90'  -> (45.9, '€')
        '150 ILS'  -> (150.0, 'ILS')
    """
    cleaned = raw_text.strip()

    # Extract non-numeric characters (excluding separators and spaces) as the currency
    currency_match = re.findall(r"[^\d.,\s]+", cleaned)
    currency = "".join(currency_match) if currency_match else "UNKNOWN"

    # Extract the numeric portion
    num_match = re.search(r"[\d.,]+", cleaned)
    if not num_match:
        raise ValueError(f"Could not extract numeric price from: '{raw_text}'")

    num_str = num_match.group(0)

    # Handle European decimal commas (e.g., "45,90" -> "45.90") vs thousands separators ("1,299.00")
    if "," in num_str and "." in num_str:
        num_str = num_str.replace(",", "")
    elif "," in num_str:
        num_str = num_str.replace(",", ".")

    return float(num_str), currency

def fetch_product_data(item: dict) -> dict:
    """
    Fetches the product data from the given URL    
    """
    response = requests.get(item['url'], headers=HEADERS)
    response.raise_for_status()  # Raise an error for bad responses

    soup = BeautifulSoup(response.content, 'html.parser') # Parse the HTML content

    # Extract product raw price
    raw_price = soup.select_one('.price_color').get_text(strip=True)
    price, currency = parse_price_and_currency(raw_price)

    # Extract product availability
    availability = soup.select_one('.instock.availability').get_text(strip=True)
    below_target = price <= item['target_price'] # Check if the price is below or equal to the target price

    return {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Product": item["name"],
        "Currency": currency,
        "Current Price": price,
        "Target Price": item["target_price"],
        "Deal Alert": "YES" if below_target else "No",
        "Availability": availability,
        "URL": item["url"],
    }

def main():
    config_path = Path(__file__).parent / 'urls.json'
    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    items = json.loads(config_path.read_text(encoding='utf-8'))
    results = []

    for item in items:
        try:
            product_data = fetch_product_data(item)
            results.append(product_data)
            print(f"[OK] {product_data['Product']}: {product_data['Currency']}{product_data['Current Price']}")
        except Exception as e:
            print(f"[Error] Failed to fetch data for {item['name']}: {e}")

    if results:
        df = pd.DataFrame(results)
        output_file = Path(__file__).parent / f"price_report_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.xlsx"
        df.to_excel(output_file, index=False)
        print(f"\nResults saved to {output_file}")

if __name__ == '__main__':
    main()