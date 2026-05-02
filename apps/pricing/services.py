"""
Pricing Service - Real-time asset price fetching and caching.
Integrates with Yahoo Finance and CoinGecko APIs.
"""
import requests
from decimal import Decimal
from datetime import datetime, timedelta
import yfinance as yf
from pycoingecko import CoinGeckoAPI
from django.core.cache import cache
from apps.pricing.models import PriceHistory
from apps.portfolio.models import Asset
from apps.core.constants import AssetType, CACHE_TTL_SHORT
from apps.core.exceptions import ExternalAPIError


class PriceService:
    """
    Service for fetching and managing asset prices.
    """

    def __init__(self):
        self.coingecko = CoinGeckoAPI()

    def get_current_price(self, symbol, asset_type=AssetType.STOCK):
        """
        Get latest price for asset from cache or API.
        Cache for 5 minutes.
        """
        cache_key = f"price:{symbol}"
        cached_price = cache.get(cache_key)

        if cached_price:
            return cached_price

        if asset_type == AssetType.CRYPTO:
            price = self.fetch_from_coingecko(symbol)
        else:
            price = self.fetch_from_yahoo_finance(symbol)

        if price:
            cache.set(cache_key, price, CACHE_TTL_SHORT)
            return price

        # Fallback to latest from database
        latest = PriceHistory.objects.filter(symbol=symbol).order_by('-date').first()
        return latest.price if latest else None

    def fetch_from_yahoo_finance(self, symbol):
        """
        Fetch stock/ETF price from Yahoo Finance.
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d')

            if data.empty:
                return None

            latest_close = data['Close'].iloc[-1]
            price = Decimal(str(latest_close))

            # Store in database
            PriceHistory.objects.update_or_create(
                symbol=symbol,
                date=datetime.now().date(),
                defaults={
                    'asset_type': AssetType.STOCK,
                    'price': price,
                    'open_price': Decimal(str(data['Open'].iloc[-1])),
                    'high_price': Decimal(str(data['High'].iloc[-1])),
                    'low_price': Decimal(str(data['Low'].iloc[-1])),
                    'close_price': price,
                    'volume': int(data['Volume'].iloc[-1]),
                    'source': 'yahoo_finance',
                }
            )

            return price

        except Exception as e:
            raise ExternalAPIError(f"Error fetching price for {symbol} from Yahoo Finance: {str(e)}")

    def fetch_from_coingecko(self, symbol):
        """
        Fetch cryptocurrency price from CoinGecko.
        """
        try:
            crypto_id = self._get_coingecko_id(symbol)
            data = self.coingecko.get_price(ids=crypto_id, vs_currencies='usd')

            if not data or crypto_id not in data:
                return None

            price = Decimal(str(data[crypto_id]['usd']))

            # Store in database
            PriceHistory.objects.update_or_create(
                symbol=symbol,
                date=datetime.now().date(),
                defaults={
                    'asset_type': AssetType.CRYPTO,
                    'price': price,
                    'close_price': price,
                    'source': 'coingecko',
                }
            )

            return price

        except Exception as e:
            raise ExternalAPIError(f"Error fetching price for {symbol} from CoinGecko: {str(e)}")

    @staticmethod
    def _get_coingecko_id(symbol):
        """
        Map crypto symbol to CoinGecko ID.
        """
        mapping = {
            'BTC': 'bitcoin',
            'ETH': 'ethereum',
            'BNB': 'binancecoin',
            'XRP': 'ripple',
            'ADA': 'cardano',
            'SOL': 'solana',
            'DOGE': 'dogecoin',
            'POLYGON': 'matic-network',
            'LINK': 'chainlink',
            'LTC': 'litecoin',
        }
        return mapping.get(symbol.upper(), symbol.lower())

    def get_historical_prices(self, symbol, days=365, asset_type=AssetType.STOCK):
        """
        Get historical prices for specified period.
        """
        start_date = datetime.now().date() - timedelta(days=days)

        prices = PriceHistory.objects.filter(
            symbol=symbol,
            date__gte=start_date
        ).order_by('date').values('date', 'price', 'open_price', 'high_price', 'low_price', 'close_price')

        if not prices.exists():
            # Fetch from API if not in DB
            self._fetch_historical_from_api(symbol, days, asset_type)
            prices = PriceHistory.objects.filter(
                symbol=symbol,
                date__gte=start_date
            ).order_by('date').values('date', 'price')

        return list(prices)

    def _fetch_historical_from_api(self, symbol, days=365, asset_type=AssetType.STOCK):
        """
        Fetch historical data from API and store in DB.
        """
        try:
            if asset_type == AssetType.CRYPTO:
                # CoinGecko API for crypto
                crypto_id = self._get_coingecko_id(symbol)
                data = self.coingecko.get_coin_market_chart_by_id(
                    id=crypto_id,
                    vs_currency='usd',
                    days=days
                )

                for price_data in data['prices']:
                    date = datetime.fromtimestamp(price_data[0] / 1000).date()
                    price = Decimal(str(price_data[1]))

                    PriceHistory.objects.update_or_create(
                        symbol=symbol,
                        date=date,
                        defaults={
                            'asset_type': AssetType.CRYPTO,
                            'price': price,
                            'close_price': price,
                            'source': 'coingecko',
                        }
                    )
            else:
                # Yahoo Finance for stocks
                ticker = yf.Ticker(symbol)
                end_date = datetime.now()
                start_date = end_date - timedelta(days=days)
                data = ticker.history(start=start_date, end=end_date)

                for date, row in data.iterrows():
                    PriceHistory.objects.update_or_create(
                        symbol=symbol,
                        date=date.date(),
                        defaults={
                            'asset_type': AssetType.STOCK,
                            'open_price': Decimal(str(row['Open'])),
                            'high_price': Decimal(str(row['High'])),
                            'low_price': Decimal(str(row['Low'])),
                            'close_price': Decimal(str(row['Close'])),
                            'price': Decimal(str(row['Close'])),
                            'volume': int(row['Volume']),
                            'source': 'yahoo_finance',
                        }
                    )

        except Exception as e:
            raise ExternalAPIError(f"Error fetching historical prices for {symbol}: {str(e)}")

    def update_all_prices(self):
        """
        Update prices for all assets in system.
        Called by Celery task every 5 minutes.
        """
        # Get all unique symbols across user portfolios
        symbols = Asset.objects.values_list('symbol', flat=True).distinct()
        updated_count = 0

        for symbol in symbols:
            # Determine asset type (try stock first, then crypto)
            asset_types = Asset.objects.filter(symbol=symbol).values_list('asset_type', flat=True).distinct()

            for asset_type in asset_types:
                try:
                    self.get_current_price(symbol, asset_type)
                    updated_count += 1
                except Exception as e:
                    print(f"Error updating price for {symbol}: {str(e)}")

        return {
            'success': True,
            'updated': updated_count,
            'total_symbols': len(symbols)
        }

