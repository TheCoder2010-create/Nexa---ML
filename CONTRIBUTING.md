# Contributing to CEval

Thank you for your interest in contributing to CEval!

## Development Setup

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR_USERNAME/ceval.git`
3. Create a virtual environment: `python -m venv venv`
4. Install dependencies: `pip install -e "backend/[dev]"`

## Code Style

- Follow PEP 8
- Use Black for formatting: `black backend/ceval/`
- Use Ruff for linting: `ruff check backend/ceval/`
- Type hints are required for all functions

## Testing

```bash
cd backend
pytest
```

## Pull Request Process

1. Create a feature branch: `git checkout -b feature/your-feature`
2. Make your changes
3. Add tests for new functionality
4. Ensure all tests pass
5. Update documentation
6. Submit a pull request

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on the code, not the person

## Questions?

Open an issue or reach out to the maintainers.
