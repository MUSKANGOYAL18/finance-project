# Developer Guide

## Setup

```bash
git clone <repo-url> && cd Finance\ Data\ Processing
python -m venv venv
source venv/bin/activate  # macOS/Linux
# or venv\Scripts\activate on Windows

pip install -r requirements.txt
cp .env.example .env
python -m uvicorn main:app --reload
```

## Running the App

```bash
# Dev mode
python -m uvicorn main:app --reload

# Different port
python -m uvicorn main:app --port 8080

# With logging
python -m uvicorn main:app --reload --log-level info
```

## Database

```bash
python db_utils.py info
python db_utils.py schema
python db_utils.py users
python db_utils.py records
python db_utils.py backup
python db_utils.py reset
```

## Testing

```bash
pytest
pytest tests/test_auth.py
pytest -v
pytest --cov=app
```

## Code Quality

```bash
black app/ main.py
flake8 app/ main.py
mypy app/ main.py
```

## API Testing

```bash
curl http://localhost:8000/docs  # swagger UI

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password123"}'
```

## Git Workflow

```bash
git checkout -b feature/something
# make changes
git add .
git commit -m "describe your changes"
git push origin feature/something
# open PR on GitHub
```

## Project Layout

```
app/
├── core/          - config, rbac, exceptions, validators
├── models/        - database models
├── schemas/       - request/response validation
├── services/      - business logic
├── routers/       - api endpoints
└── database.py    - db connection

main.py            - app entry
```

## Adding New Stuff

**Permission**: Update `Permission` enum in rbac.py

**Validation rule**: Add function to validators.py, use `@field_validator` in schema

**Endpoint**: Create route → add schema → add service logic

**Database field**: Add to model → add to schema → update service

## Debugging

Set `DEBUG=True` in .env for more logging.

Add `import ipdb; ipdb.set_trace()` to stop at a breakpoint.

Pretty-print API responses: `curl ... | python -m json.tool`

## Workflow Tips

Always work on a feature branch. Write good commit messages. Test locally.

Messed up? `git reset --hard HEAD~1` undoes the last commit.

## Performance

Check memory: `top -p $(pgrep -f "uvicorn")`

Response time: `time curl http://localhost:8000/api/v1/records`


## Documentation

- Full docs: See README.md
- Validation rules: See VALIDATION_AND_ERROR_HANDLING.md
- Database: See DATA_PERSISTENCE.md
- Deployment: See DEPLOYMENT_GUIDE.md
- API Reference: See DASHBOARD_API_REFERENCE.md

## Support & Troubleshooting

**Issue**: Import errors
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

**Issue**: Port already in use
```bash
# Use different port
python -m uvicorn main:app --port 8001

# Or kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

**Issue**: Database locked (SQLite)
```bash
# Restart app - only one connection at a time for SQLite
# Better solution: Use PostgreSQL for development
```

**Issue**: Tests fail
```bash
# Reset database
python db_utils.py reset

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Run tests with verbose output
pytest -vv
```

---

Happy coding! 🚀

For questions or issues, refer to documentation files or check code comments.
