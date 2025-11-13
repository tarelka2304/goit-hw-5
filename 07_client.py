from http.client import responses
import sys
from datetime import datetime, timedelta
import httpx
import asyncio
import platform

class HttpError(Exception):
    pass



async def request(url: str):
    async with httpx.AsyncClient() as client:
        r = await client.get(url)

        if r.status_code == 200:
            result =  r.json()
            return result
        else:
            raise HttpError(f"Error status: {r.status_code} for {url}")


def get_dates(n_days: int):
    dates = []
    today = datetime.now()
    for i in range(n_days):
        d = today - timedelta(days=i)
        dates.append(d.strftime("%d.%m.%Y"))
    return dates

def extract_usd_eur(data):
    result = {}
    for item in data.get("exchange_rate", []):
        if item.get("currency") in ["EUR", "USD"]:
            result[item["currency"]] = {
                "sale":item.get("sale_rate"),
                "purchase":item.get("purchase_rate"),
            }
    return result

async def main(n_days):
    n = int(n_days)
    if n < 1 or n > 10:
        print("Можна від 1 до 10 днів")
        return

    dates = get_dates(n)
    result = []

    for date_str in dates:
        url = f'https://api.privatbank.ua/p24api/exchange_rates?json&date={date_str}'
        try:
            data = await request(url)
            clean = extract_usd_eur(data)
            result.append({date_str:clean})
        except HttpError as err:
            print(err)
    return result





if __name__ == '__main__':
    if platform.system() == 'Windows':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    days = sys.argv[1]
    r = asyncio.run(main(days))
    print(r)

