from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from .models import StockTechnicalData
import csv
import io

class HealthCheck(APIView):
    def get(self, request):
        return Response({ "status": "online", "message": "Backend connected" })

class UploadCSVView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({"error": "No file uploaded"}, status=400)
        
        # Get record_date (mandatory)
        record_date = request.data.get('record_date')
        if not record_date:
            return Response({"error": "record_date is required (format: YYYY-MM-DD)"}, status=400)
        
        # Validate date format
        from datetime import datetime
        try:
            datetime.strptime(record_date, '%Y-%m-%d')
        except ValueError:
            return Response({"error": "Invalid date format. Use YYYY-MM-DD"}, status=400)
        
        # Get shouldOverride (optional, default to 0)
        should_override = request.data.get('shouldOverride', '0')
        should_override = int(should_override) if should_override in ['0', '1'] else 0

        try:
            # Check if 'aurora' database is configured
            from django.conf import settings
            db_alias = 'aurora' if 'aurora' in settings.DATABASES else 'default'
            
            # Check if records exist for this date
            existing_count = StockTechnicalData.objects.using(db_alias).filter(record_date=record_date).count()
            
            if existing_count > 0:
                if should_override == 0:
                    return Response({
                        "error": f"Data already exists for date {record_date}. Set shouldOverride=1 to replace.",
                        "existing_records": existing_count
                    }, status=409)  # 409 Conflict
                else:
                    # Delete existing records for this date
                    deleted_count, _ = StockTechnicalData.objects.using(db_alias).filter(record_date=record_date).delete()
                    print(f"[INFO] Deleted {deleted_count} existing records for date {record_date}")
            
            # Parse CSV
            decoded_file = file_obj.read().decode('utf-8')
            io_string = io.StringIO(decoded_file)
            reader = csv.DictReader(io_string)
            
            stock_data_list = []
            
            for row in reader:
                # Helper function to clean and convert decimal fields
                def clean_decimal(value):
                    if not value or value.strip() == '':
                        return None
                    return value.strip()
                
                # Helper function to clean integer fields
                def clean_int(value):
                    if not value or value.strip() == '':
                        return None
                    return int(float(value.strip())) # Handle cases like "30.0"

                # Map all CSV columns to model fields
                stock_data = StockTechnicalData(
                    name=row.get('Name'),
                    ticker=row.get('Ticker'),
                    sub_sector=row.get('Sub-Sector'),
                    market_cap=clean_decimal(row.get('Market Cap')),
                    percentage_upside=clean_decimal(row.get('Percentage Upside')),
                    percentage_buy_recos=clean_decimal(row.get("Percentage Buy Reco\u2019s")),
                    no_of_analysts_with_buy_reco=clean_int(row.get('No. of analysts with buy reco')),
                    percentage_hold_recos=clean_decimal(row.get("Percentage Hold Reco's")),
                    total_no_of_analysts=clean_int(row.get('Total no. of analysts')),
                    price_momentum_rank=clean_int(row.get('Price Momentum Rank')),
                    weekly_change_in_volume=clean_decimal(row.get('1W Change in Volume')),
                    weekly_change_in_obv=clean_decimal(row.get('1W Change in On Balance Volume')),
                    fii_holding_change_3m=clean_decimal(row.get('FII Holding Change – 3M')),
                    dii_holding_change_3m=clean_decimal(row.get('DII Holding Change – 3M')),
                    close_price=clean_decimal(row.get('Close Price')),
                    daily_return=clean_decimal(row.get('1D Return')),
                    weekly_return=clean_decimal(row.get('1W Return')),
                    monthly_return=clean_decimal(row.get('1M Return')),
                    ema_10d=clean_decimal(row.get('10D EMA')),
                    ema_50d=clean_decimal(row.get('50D EMA')),
                    ema_100d=clean_decimal(row.get('100D EMA')),
                    ema_200d=clean_decimal(row.get('200D EMA')),
                    rsi_14d=clean_decimal(row.get('RSI Exponential – 14D')),
                    macd_line_1=clean_decimal(row.get('MACD Line 1 – Trend Indicator')),
                    macd_line_2=clean_decimal(row.get('MACD Line 2 – Signal Line Comp')),
                    adx_rating=clean_decimal(row.get('ADX Rating – Trend Strength')),
                    record_date=record_date  # Add the record date
                )
                stock_data_list.append(stock_data)
            
            StockTechnicalData.objects.using(db_alias).bulk_create(stock_data_list)
            
            response_message = f"Successfully uploaded {len(stock_data_list)} records for date {record_date}"
            if should_override == 1 and existing_count > 0:
                response_message += f" (replaced {existing_count} existing records)"
            
            return Response({"message": response_message}, status=201)

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Error during CSV upload: {error_details}")
            return Response({"error": str(e)}, status=500)


class TopStocksView(APIView):
    """
    API endpoint to fetch top 10 stocks from the latest record date.
    Sorted by percentage_buy_recos (descending - higher is better).
    """
    def get(self, request, *args, **kwargs):
        try:
            from django.conf import settings
            db_alias = 'aurora' if 'aurora' in settings.DATABASES else 'default'
            
            # Find the latest record_date
            latest_record = StockTechnicalData.objects.using(db_alias).order_by('-record_date').first()
            
            if not latest_record:
                return Response({
                    "message": "No data available",
                    "count": 0,
                    "stocks": []
                }, status=200)
            
            latest_date = latest_record.record_date
            
            # Apply swing trading filters:
            # 1. Percentage buy recos > 90 (strong buy recommendation)
            # 2. Trend Filter: Current_Close > EMA_200 (bullish long-term trend)
            # 3. Intermediate Filter: Current_Close > EMA_50 (bullish intermediate trend)
            # 4. Trigger: MACD_Line_1 > MACD_Line_2 (MACD crosses above signal line)
            from django.db.models import F
            
            top_stocks = StockTechnicalData.objects.using(db_alias).filter(
                record_date=latest_date,
                percentage_buy_recos__gt=90,  # Strong buy recommendation
                macd_line_1__gt=F('macd_line_2')  # MACD line above signal line (bullish crossover)
            ).filter(
                close_price__gt=F('ema_200d')  # Price above 200-day EMA (long-term trend)
            ).filter(
                close_price__gt=F('ema_50d')   # Price above 50-day EMA (intermediate trend)
            ).order_by('-percentage_buy_recos')[:10]
            
            # Serialize the data
            stocks_data = []
            for stock in top_stocks:
                stocks_data.append({
                    'name': stock.name,
                    'ticker': stock.ticker,
                    'sub_sector': stock.sub_sector,
                    'close_price': str(stock.close_price) if stock.close_price else None,
                    'daily_return': str(stock.daily_return) if stock.daily_return else None,
                    'weekly_return': str(stock.weekly_return) if stock.weekly_return else None,
                    'percentage_buy_recos': str(stock.percentage_buy_recos) if stock.percentage_buy_recos else None,
                    'price_momentum_rank': stock.price_momentum_rank,
                    'market_cap': str(stock.market_cap) if stock.market_cap else None,
                })
            
            return Response({
                "record_date": str(latest_date),
                "count": len(stocks_data),
                "stocks": stocks_data
            }, status=200)
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Error fetching top stocks: {error_details}")
            return Response({"error": str(e)}, status=500)

