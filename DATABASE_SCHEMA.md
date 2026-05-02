"""
Database schema diagram and relationships.
"""

# Portfolio Analyzer - Database Schema

## Entity Relationship Diagram (Text Format)

```
┌─────────────────────┐
│   auth_user         │
│  (CustomUser)       │
├─────────────────────┤
│ id (PK)             │
│ email               │
│ username            │
│ first_name          │
│ last_name           │
│ password            │
│ phone               │
│ bio                 │
│ avatar              │
│ tier                │
│ currency            │
│ timezone            │
│ theme               │
│ email_verified      │
│ created_at          │
│ updated_at          │
└──────────────────┬──┘
                   │ 1
                   │ (OneToOne)
                   │
          ┌────────▼───────────────┐
          │   portfolio_portfolio   │
          ├────────────────────────┤
          │ id (PK)                │
          │ user_id (FK) ─────────┐│
          │ total_value            ││
          │ total_invested         ││
          │ total_gain_loss        ││
          │ cash_balance           ││
          │ created_at             ││
          │ updated_at             ││
          └────────────┬───────────┘│
                       │ 1          │
                       │ (OneToMany)│
                       │            │
          ┌────────────▼──────────────────────────────────┐
          │      portfolio_asset                           │
          ├──────────────────────────────────────────────┤
          │ id (PK)                                      │
          │ portfolio_id (FK)                            │
          │ symbol                                       │
          │ name                                         │
          │ asset_type (stock/crypto/fund/etc)           │
          │ quantity                                     │
          │ current_price                                │
          │ total_value                                  │
          │ average_cost                                 │
          │ created_at                                   │
          │ updated_at                                   │
          └────────────┬──────────────────────────────────┘
                       │ 1
                       │ (OneToMany)
                       ├────────────────────────────┐
                       │                            │
        ┌──────────────▼────────────┐   ┌──────────▼────────────┐
        │ portfolio_transaction      │   │ portfolio_pricehistory│
        ├────────────────────────────┤   ├───────────────────────┤
        │ id (PK)                    │   │ id (PK)               │
        │ asset_id (FK)              │   │ asset_id (FK)         │
        │ transaction_type           │   │ price                 │
        │ quantity                   │   │ date                  │
        │ price_at_transaction       │   │ created_at            │
        │ total_value                │   │ updated_at            │
        │ transaction_date           │   │                       │
        │ notes                      │   │                       │
        │ created_at                 │   │                       │
        │ updated_at                 │   │                       │
        └────────────────────────────┘   └───────────────────────┘

┌─────────────────────────────────────┐
│ analytics_portfoliometrics          │
├─────────────────────────────────────┤
│ id (PK)                             │
│ portfolio_id (FK)                   │
│ total_value                         │
│ total_invested                      │
│ total_return_percent                │
│ cagr                                │
│ volatility                          │
│ sharpe_ratio                        │
│ max_drawdown                        │
│ updated_at                          │
└─────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│ notifications_notification                               │
├──────────────────────────────────────────────────────────┤
│ id (PK)                                                  │
│ user_id (FK)                                             │
│ notification_type                                        │
│ title                                                    │
│ message                                                  │
│ data (JSON)                                              │
│ is_read                                                  │
│ read_at                                                  │
│ created_at                                               │
│ updated_at                                               │
└──────────────────────────────────────────────────────────┘

┌────────────────────────────────┐
│ notifications_pricealert       │
├────────────────────────────────┤
│ id (PK)                        │
│ user_id (FK)                   │
│ asset_symbol                   │
│ alert_type (above/below/%)     │
│ threshold_value                │
│ is_active                      │
│ triggered_count                │
│ last_triggered_at              │
│ created_at                     │
│ updated_at                     │
└────────────────────────────────┘

┌─────────────────────────────────┐
│ chatbot_chatsession             │
├─────────────────────────────────┤
│ id (PK)                         │
│ user_id (FK)                    │
│ title                           │
│ is_active                       │
│ created_at                      │
│ updated_at                      │
└────────┬────────────────────────┘
         │ 1
         │ (OneToMany)
         │
    ┌────▼─────────────────────┐
    │ chatbot_chatlog           │
    ├──────────────────────────┤
    │ id (PK)                  │
    │ session_id (FK)          │
    │ user_id (FK)             │
    │ message_type             │
    │ content                  │
    │ structured_data (JSON)   │
    │ created_at               │
    │ updated_at               │
    └──────────────────────────┘

┌────────────────────────────────┐
│ news_newsarticle               │
├────────────────────────────────┤
│ id (PK)                        │
│ title                          │
│ description                    │
│ content                        │
│ source                         │
│ url                            │
│ image_url                      │
│ relevance_score                │
│ keywords                       │
│ published_at                   │
│ created_at                     │
│ updated_at                     │
└────────────────────────────────┘

┌────────────────────────────────┐
│ reports_report                 │
├────────────────────────────────┤
│ id (PK)                        │
│ user_id (FK)                   │
│ report_type                    │
│ period                         │
│ status                         │
│ file_path                      │
│ generated_at                   │
│ created_at                     │
│ updated_at                     │
└────────────────────────────────┘

┌─────────────────────────────────┐
│ pricing_pricehistory            │
├─────────────────────────────────┤
│ id (PK)                         │
│ symbol                          │
│ price                           │
│ date                            │
│ source                          │
│ created_at                      │
│ updated_at                      │
└─────────────────────────────────┘
```

## Key Relationships

1. **User → Portfolio (1:1)**
   - Each user has exactly one portfolio
   - Cascade delete on user deletion

2. **Portfolio → Asset (1:M)**
   - One portfolio contains many assets
   - Assets deleted when portfolio deleted

3. **Asset → Transaction (1:M)**
   - One asset has many transactions
   - Tracks buy/sell/dividend history

4. **Asset → PriceHistory (1:M)**
   - Historical price data for each asset
   - Used for charting and analysis

5. **User → Notification (1:M)**
   - One user has many notifications
   - Read/unread status tracking

6. **User → ChatSession (1:M)**
   - Multiple chat sessions per user
   - Sessions contain many messages

7. **User → PriceAlert (1:M)**
   - Multiple price alerts per user
   - Alert thresholds and triggers

## Indexes

### Recommended Indexes

```sql
-- Performance indexes
CREATE INDEX idx_portfolio_user ON portfolio_portfolio(user_id);
CREATE INDEX idx_asset_portfolio ON portfolio_asset(portfolio_id);
CREATE INDEX idx_transaction_asset ON portfolio_transaction(asset_id);
CREATE INDEX idx_pricehistory_asset_date ON portfolio_pricehistory(asset_id, date DESC);
CREATE INDEX idx_pricehistory_date ON portfolio_pricehistory(date DESC);
CREATE INDEX idx_notification_user_read ON notifications_notification(user_id, is_read);
CREATE INDEX idx_chatlog_session ON chatbot_chatlog(session_id);
CREATE INDEX idx_pricealert_user ON notifications_pricealert(user_id);
CREATE INDEX idx_newsarticle_date ON news_newsarticle(published_at DESC);
CREATE INDEX idx_user_email ON auth_user(email UNIQUE);
```

## Query Optimization

### Common Queries

**Get user portfolio with all assets:**
```python
Portfolio.objects.select_related('user').prefetch_related(
    'assets',
    'assets__transactions',
    'assets__pricehistory'
).get(user=user)
```

**Get recent price history:**
```python
PriceHistory.objects.filter(
    asset_id=asset_id,
    date__gte=start_date
).order_by('-date')[:365]
```

**Get unread notifications:**
```python
Notification.objects.filter(
    user=user,
    is_read=False
).order_by('-created_at')[:10]
```

## Normalization

All tables are normalized to 3NF:
- No partial dependencies
- No transitive dependencies
- Atomic values in all fields
- Proper foreign key relationships

