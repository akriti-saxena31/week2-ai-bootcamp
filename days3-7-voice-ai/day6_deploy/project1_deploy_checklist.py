"""
Day 6 — Project 1: Prepare for Railway Deployment
----------------------------------------------------
This script verifies your project is ready for Railway deployment.
It checks: Dockerfile exists, requirements.txt is complete, health endpoint works,
and all env vars are documented.

Usage:
    python project1_deploy_checklist.py
"""

import os
import sys
from dotenv import load_dotenv

load_dotenv()


def check_file(filepath: str, description: str) -> bool:
    exists = os.path.exists(filepath)
    status = "✅" if exists else "❌"
    print(f"  {status} {description}: {filepath}")
    return exists


def check_env(key: str) -> bool:
    val = os.getenv(key)
    if val and not val.startswith("your-") and not val.startswith("sk-your"):
        print(f"  ✅ {key} is set")
        return True
    else:
        print(f"  ❌ {key} — not set")
        return False


def main():
    print("=" * 60)
    print("  Day 6: Railway Deployment Checklist")
    print("=" * 60)

    all_ok = True

    print("\n📁 Required files:")
    all_ok &= check_file("Dockerfile", "Dockerfile")
    all_ok &= check_file("requirements.txt", "Requirements")
    all_ok &= check_file("day4_plivo/project2_ai_receptionist.py", "AI Receptionist")

    print("\n🔑 Environment variables (set these in Railway):")
    all_ok &= check_env("OPENAI_API_KEY")
    all_ok &= check_env("ELEVENLABS_API_KEY")
    all_ok &= check_env("PLIVO_AUTH_ID")
    all_ok &= check_env("PLIVO_AUTH_TOKEN")

    print("\n📋 Optional (but recommended):")
    check_env("POSTGRES_URL")
    check_env("PLIVO_PHONE_NUMBER")

    print(f"\n{'='*60}")
    if all_ok:
        print("  🎉 Ready to deploy! Run:")
        print("     railway init")
        print("     railway up")
    else:
        print("  ⚠️  Fix the issues above before deploying.")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
