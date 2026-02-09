from django.db import models
import uuid

class StockTechnicalData(models.Model):
    # Primary key
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Basic stock information
    name = models.CharField(max_length=255)
    ticker = models.CharField(max_length=50)
    sub_sector = models.CharField(max_length=255)
    market_cap = models.DecimalField(max_digits=20, decimal_places=2)
    
    # Analyst recommendations
    percentage_upside = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    percentage_buy_recos = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    no_of_analysts_with_buy_reco = models.IntegerField(null=True, blank=True)
    percentage_hold_recos = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    total_no_of_analysts = models.IntegerField(null=True, blank=True)
    price_momentum_rank = models.IntegerField(null=True, blank=True)
    
    # Volume and holdings changes
    weekly_change_in_volume = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    weekly_change_in_obv = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    fii_holding_change_3m = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    dii_holding_change_3m = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Price and returns
    close_price = models.DecimalField(max_digits=20, decimal_places=2)
    daily_return = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # 1D Return
    weekly_return = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # 1W Return
    monthly_return = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # 1M Return
    
    # Technical indicators - EMAs
    ema_10d = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    ema_50d = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    ema_100d = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    ema_200d = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    
    # Technical indicators - RSI
    rsi_14d = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Technical indicators - MACD
    macd_line_1 = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)  # MACD Line 1 – Trend Indicator
    macd_line_2 = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)  # MACD Line 2 – Signal Line Comp
    
    # Technical indicators - ADX
    adx_rating = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # ADX Rating – Trend Strength
    
    # Record date - when this stock data was recorded
    record_date = models.DateField()
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'api_stocktechnicaldata'
        unique_together = [['record_date', 'ticker']]

    def __str__(self):
        return f"{self.name} ({self.record_date})"

