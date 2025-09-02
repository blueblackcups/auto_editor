# resume_cli.py

import os
import sys
import argparse
from rich import print
from rich.console import Console

from resume import auto_resume

console = Console()

def main():
    parser = argparse.ArgumentParser(
        description="Resume YouTube Highlighter project from where it failed",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python resume_cli.py                    # Auto-resume from failure point
  python resume_cli.py --force            # Force resume (re-run completed stages)
        """
    )
    
    parser.add_argument(
        "--force", "-f",
        action="store_true",
        help="Force resume even if stage appears complete"
    )
    
    args = parser.parse_args()
    
    # Just run the auto-resume function
    auto_resume()
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        console.print("\n⚠️ Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
