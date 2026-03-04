# Code Quality Guide

Guide to maintaining high code quality with automated checks.

## Overview

The QA system includes automated code quality checks:

- **Pylint**: Python code linting
- **ESLint**: JavaScript code linting
- **Radon**: Complexity analysis
- **Black**: Code formatting
- **MyPy**: Type checking

## Python Code Quality

### Pylint

Pylint analyzes Python code for errors, style issues, and complexity.

#### Running Pylint

```bash
# Check all Python code
pylint src/

# Check specific file
pylint src/app/main.py

# Generate JSON report
pylint src/ --output-format=json > reports/pylint-report.json
```

#### Configuration

Edit `config/pylint.rc`:

```ini
[MASTER]
jobs=4

[MESSAGES CONTROL]
disable=C0111,  # missing-docstring
        C0103   # invalid-name

[DESIGN]
max-args=7
max-attributes=10
max-complexity=10
```

#### Common Issues

**C0111: Missing docstring**
```python
# Bad
def calculate_total(items):
    return sum(items)

# Good
def calculate_total(items):
    """Calculate total sum of items."""
    return sum(items)
```

**C0103: Invalid name**
```python
# Bad
def MyFunction():
    pass

# Good
def my_function():
    pass
```

**R0913: Too many arguments**
```python
# Bad
def process(a, b, c, d, e, f, g, h):
    pass

# Good
def process(config):
    # Use config object
    pass
```

### Radon - Complexity Analysis

Radon measures cyclomatic complexity.

#### Running Radon

```bash
# Show complexity for all files
radon cc src/ -a

# Show only high complexity (>10)
radon cc src/ -n C

# Generate JSON report
radon cc src/ -j > reports/complexity.json
```

#### Complexity Grades

- **A**: 1-5 (simple)
- **B**: 6-10 (moderate)
- **C**: 11-20 (complex)
- **D**: 21-30 (very complex)
- **E**: 31-40 (extremely complex)
- **F**: 41+ (unmaintainable)

#### Reducing Complexity

**Extract Functions**
```python
# Bad - Complexity: 15
def process_order(order):
    if order.status == 'pending':
        if order.payment_method == 'credit_card':
            if order.amount > 1000:
                # Complex logic
                pass
            elif order.amount > 500:
                # More logic
                pass
        elif order.payment_method == 'paypal':
            # More logic
            pass

# Good - Complexity: 3
def process_order(order):
    if order.status != 'pending':
        return
    
    if order.payment_method == 'credit_card':
        process_credit_card(order)
    elif order.payment_method == 'paypal':
        process_paypal(order)

def process_credit_card(order):
    if order.amount > 1000:
        # Logic
        pass
    elif order.amount > 500:
        # Logic
        pass
```

**Use Guard Clauses**
```python
# Bad
def validate_user(user):
    if user is not None:
        if user.is_active:
            if user.has_permission('admin'):
                return True
    return False

# Good
def validate_user(user):
    if user is None:
        return False
    if not user.is_active:
        return False
    if not user.has_permission('admin'):
        return False
    return True
```

### Black - Code Formatting

Black automatically formats Python code.

#### Running Black

```bash
# Format all files
black src/ tests/

# Check without modifying
black --check src/

# Show diff
black --diff src/
```

#### Configuration

Create `pyproject.toml`:

```toml
[tool.black]
line-length = 100
target-version = ['py38']
include = '\.pyi?$'
```

### MyPy - Type Checking

MyPy checks type hints.

#### Running MyPy

```bash
# Check all files
mypy src/

# Check specific file
mypy src/app/main.py
```

#### Type Hints

```python
from typing import List, Dict, Optional

def process_items(items: List[str]) -> Dict[str, int]:
    """Process items and return counts."""
    return {item: len(item) for item in items}

def get_user(user_id: int) -> Optional[Dict]:
    """Get user by ID."""
    # Returns None if not found
    return None
```

## JavaScript Code Quality

### ESLint

ESLint analyzes JavaScript code.

#### Running ESLint

```bash
# Lint all files
npm run lint

# Fix auto-fixable issues
npm run lint:fix

# Generate reports
npm run lint:json
```

#### Configuration

Edit `config/eslint.config.js`:

```javascript
module.exports = {
  rules: {
    'no-console': 'warn',
    'complexity': ['error', 10],
    'max-depth': ['error', 4],
    'max-lines-per-function': ['warn', 50],
  },
};
```

#### Common Issues

**no-console**
```javascript
// Bad
console.log('Debug message');

// Good
logger.debug('Debug message');
```

**complexity**
```javascript
// Bad - Complexity: 15
function processData(data) {
  if (data.type === 'A') {
    if (data.value > 100) {
      if (data.status === 'active') {
        // Complex logic
      }
    }
  }
}

// Good - Complexity: 3
function processData(data) {
  if (data.type !== 'A') return;
  if (data.value <= 100) return;
  if (data.status !== 'active') return;
  // Simple logic
}
```

**max-depth**
```javascript
// Bad - Depth: 5
function process() {
  if (condition1) {
    if (condition2) {
      if (condition3) {
        if (condition4) {
          if (condition5) {
            // Too deep
          }
        }
      }
    }
  }
}

// Good - Depth: 2
function process() {
  if (!condition1) return;
  if (!condition2) return;
  if (!condition3) return;
  processDeep();
}
```

## Quality Metrics

### Target Metrics

| Metric | Target | Tool |
|--------|--------|------|
| Pylint Score | 8.0+ | Pylint |
| Complexity | <10 | Radon |
| ESLint Errors | 0 | ESLint |
| Type Coverage | 80%+ | MyPy |

### Measuring Quality

```bash
# Run all quality checks
./scripts/run_quality_checks.sh

# View results
cat reports/pylint-report.txt
cat reports/complexity.json
cat reports/eslint-report.json
```

## Best Practices

### 1. Write Self-Documenting Code

```python
# Bad
def calc(x, y, z):
    return (x + y) * z

# Good
def calculate_total_price(base_price, tax, quantity):
    """Calculate total price including tax."""
    subtotal = base_price + tax
    return subtotal * quantity
```

### 2. Keep Functions Small

- Max 50 lines per function
- Single responsibility
- Max 5 parameters

### 3. Use Type Hints

```python
# Good
def process_user(user_id: int) -> Optional[User]:
    """Process user by ID."""
    pass
```

### 4. Follow Naming Conventions

- **Functions**: `snake_case`
- **Classes**: `PascalCase`
- **Constants**: `UPPER_CASE`
- **Private**: `_leading_underscore`

### 5. Avoid Magic Numbers

```python
# Bad
if user.age > 18:
    pass

# Good
ADULT_AGE = 18
if user.age > ADULT_AGE:
    pass
```

### 6. Handle Errors Properly

```python
# Bad
def divide(a, b):
    return a / b

# Good
def divide(a: float, b: float) -> Optional[float]:
    """Safely divide two numbers."""
    if b == 0:
        logger.error("Division by zero")
        return None
    return a / b
```

### 7. Write Testable Code

```python
# Bad - Hard to test
def process_and_save():
    data = fetch_from_api()
    result = process(data)
    save_to_database(result)

# Good - Easy to test
def process_data(data):
    """Process data (pure function)."""
    return transform(data)

def save_result(result):
    """Save result to database."""
    database.save(result)
```

## Pre-commit Hooks

Set up pre-commit hooks to run checks automatically:

### Install pre-commit

```bash
pip install pre-commit
```

### Configure .pre-commit-config.yaml

```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.12.1
    hooks:
      - id: black
  
  - repo: https://github.com/pycqa/pylint
    rev: v3.0.3
    hooks:
      - id: pylint
  
  - repo: https://github.com/pre-commit/mirrors-eslint
    rev: v8.56.0
    hooks:
      - id: eslint
```

### Install hooks

```bash
pre-commit install
```

Now checks run automatically on commit!

## CI/CD Integration

### GitHub Actions

```yaml
name: Code Quality
on: [push, pull_request]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
      - run: pip install pylint radon black
      - run: pylint src/
      - run: radon cc src/ -n C
      - run: black --check src/
```

## Troubleshooting

### Pylint Score Too Low

1. Fix critical errors first
2. Add docstrings
3. Reduce complexity
4. Follow naming conventions
5. Disable specific checks if needed

### High Complexity

1. Extract functions
2. Use guard clauses
3. Simplify conditions
4. Use lookup tables
5. Apply design patterns

### ESLint Errors

1. Run `npm run lint:fix`
2. Review remaining errors
3. Refactor complex code
4. Update configuration if needed

## Resources

- [Pylint Documentation](https://pylint.pycqa.org/)
- [Radon Documentation](https://radon.readthedocs.io/)
- [Black Documentation](https://black.readthedocs.io/)
- [ESLint Documentation](https://eslint.org/)
- [Clean Code Principles](https://www.amazon.com/Clean-Code-Handbook-Software-Craftsmanship/dp/0132350882)
