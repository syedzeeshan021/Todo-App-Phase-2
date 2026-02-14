#!/usr/bin/env python3
"""
Test script to check the configuration
"""

from config import settings

print("Configuration test:")
print(f"BETTER_AUTH_SECRET: '{settings.BETTER_AUTH_SECRET}'")
print(f"Type: {type(settings.BETTER_AUTH_SECRET)}")
print(f"Length: {len(settings.BETTER_AUTH_SECRET) if settings.BETTER_AUTH_SECRET else 0}")

# Test if we can access the attribute
try:
    secret = getattr(settings, 'BETTER_AUTH_SECRET')
    print(f"Successfully accessed BETTER_AUTH_SECRET: {secret[:10]}...")
except AttributeError as e:
    print(f"AttributeError: {e}")

try:
    secret = getattr(settings, 'BETTER_AUTH_SECRET')  # With two Ts
    print(f"Successfully accessed BETTER_AUTH_SECRET: {secret[:10]}...")
except AttributeError as e:
    print(f"AttributeError with two Ts: {e}")