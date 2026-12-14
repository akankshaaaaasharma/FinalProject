# Calculations App (FastAPI)

A FastAPI web app where users register, log in, and manage their own calculations (browse, read, edit, add, delete). Built with SQLAlchemy, PostgreSQL, JWT authentication, a Jinja2 front end, and a full test suite run through GitHub Actions and deployed to Docker Hub.

## Docker Hub

Image: https://hub.docker.com/repository/docker/akankshas13/601_finalproject/general

```bash
docker pull akankshas13/601_finalproject
```

## Features

- User registration and login with JWT tokens
- Calculation BREAD: create, list, view, edit, and delete calculations
- Operations: addition, subtraction, multiplication, division, **exponentiation**, and **modulus**
- Per-user data: each user only sees their own calculations
- Dashboard UI with client-side validation and readable error messages

### New in this assignment: exponentiation and modulus

| Operation | Input example | Result | Notes |
|---|---|---|---|
| exponentiation | `2, 3` | `8` | Multiple inputs are applied left to right, so `2, 3, 2` gives `(2^3)^2 = 64` |
| modulus | `10, 3` | `1` | Modulus by zero is rejected |

Validation rules:
- Modulus by zero returns a 422 error from the schema.
- Exponentiation that does not produce a real number (for example `-8, 0.5`) or raises zero to a negative power returns a 400 error.
- At least two numbers are required for any operation.

Where the change lives:
- `app/operations/__init__.py`: `power()` and `modulus()` functions
- `app/models/calculation.py`: `Exponentiation` and `Modulus` classes, added to the `Calculation.create` factory
- `app/schemas/calculation.py`: new `CalculationType` values and modulus-by-zero validation
- `templates/dashboard.html`: new dropdown options and error display fix

## Project structure

```
app/
  auth/          JWT, Redis, auth dependencies
  core/          settings (config.py)
  models/        SQLAlchemy models (user, calculation)
  operations/    arithmetic functions
  schemas/       Pydantic schemas
  main.py        FastAPI app and routes
templates/       Jinja2 HTML pages
static/          static assets
tests/
  unit/