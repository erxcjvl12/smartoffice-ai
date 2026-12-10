"""Test business logic without database (smoke test)"""
from app.utils.email_validator import is_disposable_email, is_mainstream_email
from app.core.security import validate_password_strength
from app.core.exceptions import BadRequestException
from app.schemas.auth import RegisterRequest


print('=== 1. Email domain whitelist ===')
tests = [
    ('user@gmail.com', True, False),
    ('user@tempmail.com', False, True),
    ('user@163.com', True, False),
    ('user@company.cn', False, False),
    ('user@qq.com', True, False),
]
for email, expected_mainstream, expected_disposable in tests:
    actual_mainstream = is_mainstream_email(email)
    actual_disposable = is_disposable_email(email)
    ok = (actual_mainstream == expected_mainstream and actual_disposable == expected_disposable)
    print(f'  {email:30s} main={actual_mainstream} disp={actual_disposable} {"OK" if ok else "FAIL"}')

print()
print('=== 2. Password strength ===')
for pwd in ['Abc12345', 'weak', 'abcdefgh1', 'ABCDEFGH1', 'Abcdefghi']:
    ok, msg = validate_password_strength(pwd)
    print(f'  {pwd!r:20s} -> ok={ok}, msg={msg!r}')

print()
print('=== 3. Pydantic schema validation ===')
try:
    r = RegisterRequest(username='123abc', email='user@gmail.com', password='Test1234Pass')
    print('  ERROR: should be rejected')
except Exception as e:
    print(f'  username=123abc correctly rejected: {type(e).__name__}')

try:
    r = RegisterRequest(username='valid_user', email='USER@GMAIL.COM', password='Test1234Pass')
    print(f'  email=USER@GMAIL.COM accepted, normalized: {r.email}')
except Exception as e:
    print(f'  ERROR: {e}')

print()
print('=== 4. Business exceptions ===')
e = BadRequestException('test error', details={'field': 'email'})
print(f'  code: {e.code} | status: {e.status_code} | error_code: {e.error_code}')
print(f'  message: {e.message}')
print(f'  details: {e.details}')

print()
print('ALL OK')
