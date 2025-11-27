# Backend - CEval Platform

Python backend for the CEval continuous evaluation platform.

## Structure

```
backend/
├── ceval/              # Main package
│   ├── api/           # FastAPI application
│   ├── evaluators/    # Metric calculators
│   ├── db/            # Database models
│   ├── drift/         # Drift detection
│   ├── alerts/        # Alert management
│   └── cli/           # CLI tool
├── examples/          # Usage examples
├── tests/             # Test suite
├── pyproject.toml     # Dependencies
└── README.md
```

## Installation

```bash
pip install -e .
```

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black ceval/
ruff check ceval/
```

## Configuration

See `.env.example` for all configuration options.

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
