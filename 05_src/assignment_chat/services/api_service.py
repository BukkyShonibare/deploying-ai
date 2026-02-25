import requests


def get_country_summary(country_name: str) -> str:
    """
    Fetch country data from REST Countries API
    and return a natural-language summary.
    """

    country_name = country_name.strip().title()

    url = f"https://restcountries.com/v3.1/name/{country_name}"

    response = requests.get(url)

    if response.status_code != 200:
        return f"Sorry, I could not find information about {country_name}."

    data = response.json()

    # REST Countries returns a list
    country = data[0]

    # Extract key fields safely
    name = country.get("name", {}).get("common", "Unknown")
    official_name = country.get("name", {}).get("official", "Unknown")
    capital = country.get("capital", ["Unknown"])[0]
    region = country.get("region", "Unknown")
    population = country.get("population", "Unknown")

    languages = country.get("languages", {})
    language_list = ", ".join(languages.values()) if languages else "Unknown"

    currencies = country.get("currencies", {})
    currency_list = ", ".join(
        [curr.get("name", "") for curr in currencies.values()]
    ) if currencies else "Unknown"

    summary = (
        f"{name}, officially known as {official_name}, is located in {region}. "
        f"Its capital city is {capital}. The country has a population of approximately "
        f"{population:,} people. The main languages spoken are {language_list}. "
        f"The primary currency used is {currency_list}."
    )

    return summary