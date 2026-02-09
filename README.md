# Reward Decision Microservice

A low-latency FastAPI microservice for deterministic reward decisions with idempotency, caching, and config-driven policy evaluation.

## Setup

### Prerequisites

- Python 3.9+
- Redis 6.0+
- pip

### Installation

1. **Clone the repository** (if not already cloned):
   ```bash
   git clone <repository-url>
   cd reward_decision_microservice
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   
   The `.env` file is already present in the project. Review and update the following settings if needed:
   
   - `REDIS_HOST`: Redis server host (default: `localhost`)
   - `REDIS_PORT`: Redis server port (default: `6379`)
   - `SECRET_KEY`: Change this in production
   - `DATABASE_URL`: Database connection (currently using SQLite)

5. **Start Redis**:
   ```bash
   # Using Docker
   docker run -d -p 6379:6379 redis
   
   # Or using Docker Compose
   docker-compose up -d
   ```

6. **Run the application**:
   ```bash
   # Development mode (with auto-reload)
   python runserver.py
   
   # Production mode (with optimized workers)
   python runserver.py --prod
   
   # Custom configuration
   python runserver.py --host 0.0.0.0 --port 8000 --workers 4
   ```

7. **Access the API**:
   - API Docs (Swagger): http://localhost:8000/docs
   - API Base URL: http://localhost:8000/api/v1

## Testing

### Run All Tests

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run with coverage report
pytest tests/ --cov=app --cov-report=html

# Run specific test file
pytest tests/test_reward_logic.py -v
```

### Available Test Suites

- **`test_cac.py`**: Customer Acquisition Cost (CAC) management tests
- **`test_cooldown.py`**: Cooldown mechanism tests
- **`test_cooldown_flow.py`**: Complete cooldown flow integration tests
- **`test_idempotency.py`**: Idempotency layer tests
- **`test_reward_logic.py`**: Core reward calculation logic tests

### Test Configuration

The test suite uses pytest fixtures defined in `tests/conftest.py` which provides:
- Mock Redis client
- Test configuration
- Async test support via `pytest-asyncio`

### Running Tests in Development

```bash
# Watch mode (re-run on file changes)
pytest tests/ -v -f

# Run only failed tests from last run
pytest tests/ --lf

# Stop on first failure
pytest tests/ -x
```

## Assumptions

### Technical Assumptions

1. **Persona Resolution**: The service currently uses a mocked persona resolver. In production, this would integrate with a dedicated user profile service or database to determine user personas (NEW, RETURNING, VIP, CHURNED, POWER).

2. **Redis Availability**: The service is designed to operate with Redis for caching and state management. It includes graceful degradation if Redis is unavailable, though performance will be impacted.

3. **Async Operations**: The codebase has been migrated to async Redis operations using `redis.asyncio` for improved non-blocking I/O and better throughput.

### Business Assumptions

4. **Currency**: All transaction amounts are assumed to be in Indian Rupees (INR).

5. **Timezone**: All timestamps (`ts` field in requests) are expected to be in UTC or ISO 8601 format.

6. **CAC Budgets**: Daily CAC (Customer Acquisition Cost) limits are tracked per user and reset daily. The service automatically falls back to XP rewards when CAC budgets are exhausted.

7. **Cooldown Period**: The default cooldown period is 300 seconds (5 minutes) between rewards for the same user. This can be configured via `app/core/policy.json`.

8. **Reward Types**: The service primarily manages two reward types:
   - **XP (Experience Points)**: Non-monetary rewards
   - **Monetary Rewards**: Cash-back or similar financial incentives (requires CAC budget)

9. **Merchant Validation**: Merchants are assumed to be valid. Additional validation layers may be required based on production requirements.

### Data Assumptions

10. **Idempotency**: Duplicate transaction prevention uses a 24-hour TTL. The same transaction (identified by `txn_id`, `user_id`, and `merchant_id`) cannot receive rewards more than once within this window.

11. **Policy Configuration**: Business rules are externalized in `app/core/policy.json` and can be updated without code deployment. Policy changes take effect immediately upon application restart.

12. **Transaction Types**: The service handles various transaction types (UPI, cards, etc.) as indicated by the `txn_type` field, though current reward logic may not differentiate by type.

### Scalability Assumptions

13. **Single Region**: The current implementation is designed for single-region deployment. Multi-region support would require distributed caching strategies.

14. **Synchronous Processing**: While Redis operations are async, the overall request flow is processed synchronously within each worker. No background job processing is implemented.

15. **Connection Pooling**: Redis connection pooling is configured with 30 connections, suitable for moderate load. Adjust based on production requirements.

### Security Assumptions

16. **Authentication**: The service assumes authentication/authorization is handled by an API gateway or upstream service. No built-in user authentication is implemented.

17. **Input Validation**: All inputs are validated using Pydantic schemas to ensure data integrity and type safety.

18. **Logging**: Sensitive data (user IDs, transaction IDs) may appear in logs. Ensure appropriate log sanitization and access controls in production.